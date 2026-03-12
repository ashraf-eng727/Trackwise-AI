"""
Location Tracking API Routes
Real-time GPS location updates
"""
from fastapi import APIRouter, Depends, HTTPException
from app.models.schemas import LiveLocationModel, MessageResponse
from app.services.location_service import location_service
from app.core.security import get_current_delivery_person, get_current_user

router = APIRouter(prefix="/locations", tags=["Locations"])


@router.post("/update", response_model=MessageResponse)
async def update_location(
    location: LiveLocationModel,
    shipment_id: str = None,
    current_user: dict = Depends(get_current_delivery_person)
):
    """
    Update delivery person's live GPS location
    Stores in Firebase Realtime Database for real-time updates
    """
    success = await location_service.update_location(
        delivery_person_id=current_user['uid'],
        location=location,
        shipment_id=shipment_id
    )
    
    if not success:
        raise HTTPException(status_code=500, detail="Failed to update location")
    
    return MessageResponse(message="Location updated successfully")


@router.get("/live/{delivery_person_id}")
async def get_live_location(
    delivery_person_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Get current live location of delivery person"""
    location = await location_service.get_live_location(delivery_person_id)
    
    if not location:
        raise HTTPException(status_code=404, detail="Location not found")
    
    return location


@router.delete("/{delivery_person_id}", response_model=MessageResponse)
async def clear_location(
    delivery_person_id: str,
    current_user: dict = Depends(get_current_delivery_person)
):
    """Clear delivery person's location (when going offline)"""
    if current_user['uid'] != delivery_person_id:
        raise HTTPException(status_code=403, detail="Access denied")
    
    success = await location_service.clear_location(delivery_person_id)
    
    if not success:
        raise HTTPException(status_code=500, detail="Failed to clear location")
    
    return MessageResponse(message="Location cleared successfully")
