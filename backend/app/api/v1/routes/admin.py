"""
Admin API Routes
Endpoint for order creation and hub management
"""
from fastapi import APIRouter, Depends, HTTPException, status
from typing import Dict, Any
import uuid
from datetime import datetime

from fastapi.responses import FileResponse
import os
from app.core.firebase import firebase_service
from app.core.security import get_current_admin
from app.models.schemas import ShipmentCreateModel, MessageResponse, UserCreateModel, AdminCreateShipmentModel
from app.models.enums import ShipmentStatus
from google.cloud import firestore
from app.utils.qr_generator import generate_qr_code, generate_qr_pdf
from app.utils.image_saver import save_base64_image

router = APIRouter()

@router.post("/create-admin")
async def create_admin(
    data: UserCreateModel,
    current_admin: dict = Depends(get_current_admin)
):
    """Secure endpoint for admins to create new admin users"""
    try:
        # Create user in Firebase Auth
        firebase_user = firebase_service.create_user(
            email=data.email,
            password=data.password
        )
        
        # Get UID (handles both real and mock auth instances)
        uid = getattr(firebase_user, 'uid', None) or firebase_user.get('uid')
        
        user_data = {
            "uid": uid,
            "email": data.email,
            "name": data.name,
            "phone": getattr(data, 'phone', "0000000000"),
            "role": "admin",
            "created_at": datetime.utcnow()
        }
        
        # Store in Firestore
        db = firebase_service.get_firestore()
        db.collection("users").document(uid).set(user_data)
        
        return {
            "message": "Admin created successfully",
            "uid": uid
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create admin: {str(e)}")


@router.post("/create-shipment")
async def create_shipment(
    data: AdminCreateShipmentModel,
    current_admin: dict = Depends(get_current_admin)
) -> Dict[str, Any]:
    """Admin creates a new shipment order linked to a customer account"""
    try:
        db = firebase_service.get_firestore()
        
        # ---------- Step 1: Lookup customer by email ----------
        users_query = db.collection("users").where("email", "==", data.customer_email).stream()
        user_doc = next(users_query, None)
        
        if user_doc is None:
            raise HTTPException(
                status_code=404,
                detail=f"No account found with email '{data.customer_email}'. Ask the customer to sign up first."
            )
        
        customer_id = user_doc.id
        customer_data = user_doc.to_dict()
        
        # ---------- Step 2: Generate shipment ID and QR ----------
        import random
        shipment_id = f"TRK{random.randint(100000, 999999)}"
        qr_path = generate_qr_code(shipment_id)
        
        # ---------- Step 3: Save product image if provided ----------
        product_image_url = None
        if data.product_image_base64:
            image_filename = f"{shipment_id}_product.jpg"
            product_image_url = save_base64_image(data.product_image_base64, image_filename)
            
        # ---------- Step 4: Generate coordinates ----------
        origin_data = {
            "name": "Chennai Logistics Hub",
            "lat": 13.0827 + random.uniform(-0.02, 0.02),
            "lng": 80.2707 + random.uniform(-0.02, 0.02)
        }
        dest_data = {
            "name": data.delivery_address,
            "lat": 11.6643 + random.uniform(-0.05, 0.05),
            "lng": 78.1460 + random.uniform(-0.05, 0.05)
        }
            
        # ---------- Step 5: Store shipment in Firestore ----------
        shipment_data = {
            "shipment_id": shipment_id,
            "customer_id": customer_id,
            "customer_email": data.customer_email,
            "customer_name": customer_data.get("name", ""),
            "product_name": data.product_name,
            "product_description": data.product_description,
            "product_weight": data.product_weight,
            "delivery_address": data.delivery_address,
            "origin": origin_data,
            "destination": dest_data,
            "product_image": product_image_url,
            "qr_code": qr_path,
            "status": ShipmentStatus.CREATED.value,
            "tracking_enabled": False,
            "delivery_person_id": None,
            "timestamps": {
                "created": datetime.utcnow().isoformat(),
                "picked_up": None,
                "delivered": None
            },
            "created_at": datetime.utcnow().isoformat()
        }
        
        db.collection("shipments").document(shipment_id).set(shipment_data)
        
        return {
            **shipment_data,
            "message": f"Shipment {shipment_id} created and assigned to {data.customer_email}"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create shipment: {str(e)}")



@router.put("/{shipment_id}/hub-arrival", response_model=MessageResponse)
async def hub_arrival(
    shipment_id: str,
    current_admin: dict = Depends(get_current_admin)
):
    """Admin confirms package arrived at hub"""
    try:
        db = firebase_service.get_firestore()
        doc_ref = db.collection("shipments").document(shipment_id)
        
        doc = doc_ref.get()
        if not doc.exists:
            raise HTTPException(status_code=404, detail="Shipment not found")
            
        doc_ref.update({
            "status": ShipmentStatus.AT_HUB.value,
            "updated_at": datetime.utcnow().isoformat()
        })
        
        return MessageResponse(message=f"Shipment {shipment_id} marked as AT HUB")
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update status: {str(e)}")


@router.get("/shipments")
async def get_all_shipments(
    current_admin: dict = Depends(get_current_admin)
):
    """Admin gets all shipments in the system (Newest first)"""
    try:
        db = firebase_service.get_firestore()
        docs = db.collection("shipments").stream()
        
        shipments = []
        for doc in docs:
            shiped_data = doc.to_dict()
            shipments.append(shiped_data)
            
        # Sort in Python to handle missing fields and Mock SDK limitations smoothly
        # Convert to string to safely compare datetime objects and ISO strings alike
        shipments.sort(key=lambda x: str(x.get("created_at", "")), reverse=True)
            
        return shipments
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve shipments: {str(e)}")

@router.get("/shipment/{shipment_id}/qr-pdf")
async def get_shipment_qr_pdf(
    shipment_id: str,
    auth_token: str = None
):
    """Admin downloads the printable QR code PDF for a shipment (supports query auth for browser downloads)"""
    try:
        # Verify admin identity manually from query param
        if not auth_token:
            raise HTTPException(status_code=401, detail="Authentication token required")
            
        decoded_token = firebase_service.verify_token(auth_token)
        if not decoded_token:
            raise HTTPException(status_code=401, detail="Invalid token")
            
        db = firebase_service.get_firestore()
        user_doc = db.collection('users').document(decoded_token['uid']).get()
        if not user_doc.exists or user_doc.to_dict().get('role') != 'admin':
            raise HTTPException(status_code=403, detail="Admin access required")
            
        doc_ref = db.collection("shipments").document(shipment_id)
        doc = doc_ref.get()
        
        if not doc.exists:
            raise HTTPException(status_code=404, detail="Shipment not found")
            
        shipment_data = doc.to_dict()
        qr_png_path = shipment_data.get("qr_code")
        
        if not qr_png_path:
            # Fallback: if somehow a shipment has no QR code, generate one now
            new_qr_filename = f"qr_{shipment_id}.png"
            new_qr_path = os.path.join("uploads", "qrcodes", new_qr_filename)
            os.makedirs(os.path.dirname(new_qr_path), exist_ok=True)
            
            # Use raw QR logic to make the png first
            qr_base64 = generate_qr_code(shipment_id)
            save_base64_image(qr_base64, new_qr_path)
            
            qr_png_path = new_qr_path
            
            # Save the new QR path back to Firestore
            doc_ref.update({"qr_code": qr_png_path})
            
        # Generate the PDF
        pdf_path = generate_qr_pdf(shipment_id, qr_png_path)
        
        if not pdf_path or not os.path.exists(pdf_path):
             raise HTTPException(status_code=500, detail="Failed to generate PDF")
             
        return FileResponse(
            path=pdf_path,
            media_type="application/pdf",
            filename=f"QR_{shipment_id}.pdf"
        )
        
    except HTTPException:
        raise
    except Exception as e:
         raise HTTPException(status_code=500, detail=f"Failed to retrieve QR PDF: {str(e)}")
