"""
Demo Data Seeder
Creates 15 synthetic shipments in Firestore tied to a REAL Firebase user UID.

Usage:
    python create_demo_shipments.py <firebase_uid>

Example:
    python create_demo_shipments.py plZqSRFYXNMLiykNA9X0yUq64C53

How to get your UID:
    Firebase Console → Authentication → Users → copy the UID column
"""

import sys
import os
import random
from datetime import datetime

# Add backend to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.core.firebase import firebase_service
from app.utils.qr_generator import generate_qr_code

# ---------------------------------------------------------------------------
# Demo data pools
# ---------------------------------------------------------------------------
ORIGINS = [
    {"name": "Chennai Central Warehouse", "lat": 13.0827, "lng": 80.2707, "address": "Chennai Central Warehouse, Chennai"},
    {"name": "Bangalore Hub", "lat": 12.9716, "lng": 77.5946, "address": "Bangalore Hub, Bangalore"},
    {"name": "Hyderabad Dispatch Center", "lat": 17.3850, "lng": 78.4867, "address": "Hyderabad Dispatch Center, Hyderabad"},
]

DESTINATIONS = [
    {"name": "Anna Nagar", "lat": 13.0500, "lng": 80.2121, "address": "Anna Nagar, Chennai"},
    {"name": "T. Nagar", "lat": 13.0604, "lng": 80.2496, "address": "T. Nagar, Chennai"},
    {"name": "Koramangala", "lat": 12.9352, "lng": 77.6245, "address": "Koramangala, Bangalore"},
    {"name": "Indiranagar", "lat": 12.9781, "lng": 77.6408, "address": "Indiranagar, Bangalore"},
    {"name": "Banjara Hills", "lat": 17.4399, "lng": 78.4983, "address": "Banjara Hills, Hyderabad"},
]

PACKAGE_TYPES = ["express", "standard", "economy"]


def generate_shipment_id():
    """Generate TRK + 6 numeric digits. Matches chatbot regex: TRK\d{6}"""
    return f"TRK{random.randint(100000, 999999)}"


def create_demo_shipments(customer_uid: str, count: int = 15):
    db = firebase_service.get_firestore()
    created = []

    print(f"\n🚀 Creating {count} demo shipments for customer: {customer_uid}\n")

    for i in range(count):
        shipment_id = generate_shipment_id()
        origin = random.choice(ORIGINS)
        destination = random.choice(DESTINATIONS)
        package_type = random.choice(PACKAGE_TYPES)
        now = datetime.utcnow().isoformat()

        # Generate actual QR code PNG file
        qr_path = generate_qr_code(shipment_id)  # saves to backend/qrcodes/TRK######.png

        shipment_data = {
            "shipment_id": shipment_id,
            "customer_id": customer_uid,
            "delivery_person_id": None,
            "status": "created",
            "tracking_enabled": False,
            "qr_code": qr_path,                  # ← 'qrcodes/TRK######.png'
            "origin": origin,
            "destination": destination,
            "package_details": {
                "type": package_type,
                "weight": round(random.uniform(0.5, 20.0), 2),
                "dimensions": {
                    "length": round(random.uniform(10, 60), 1),
                    "width": round(random.uniform(10, 40), 1),
                    "height": round(random.uniform(5, 30), 1)
                },
                "description": f"Demo package #{i+1} ({package_type})"
            },
            "eta": None,
            "timestamps": {"created": now, "picked_up": None, "delivered": None},
            "created_at": now,
            "updated_at": now,
            "progress": 0,
            "notifications": []
        }

        db.collection("shipments").document(shipment_id).set(shipment_data)
        created.append(shipment_id)
        qr_status = "🖼️ QR saved" if qr_path else "⚠️ QR failed"
        print(f"  ✅ [{i+1:02d}] {shipment_id} | {origin['address']} → {destination['address']} | {qr_status}")

    print(f"\n✅ Done! {count} shipments created for UID: {customer_uid}\n")
    print("These will now appear in that user's Customer Dashboard!")
    return created


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("\n❌ ERROR: Please provide your Firebase UID as an argument.")
        print("\nUsage:")
        print("  python create_demo_shipments.py <your_firebase_uid>")
        print("\nHow to get your UID:")
        print("  1. Go to Firebase Console → Authentication → Users")
        print("  2. Copy the UID of your registered user")
        print("\nExample:")
        print("  python create_demo_shipments.py plZqSRFYXNMLiykNA9X0yUq64C53")
        sys.exit(1)

    uid = sys.argv[1]
    count = int(sys.argv[2]) if len(sys.argv) > 2 else 15
    create_demo_shipments(uid, count)
