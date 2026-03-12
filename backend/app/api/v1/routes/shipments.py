"""
Shipment API Routes
CRUD operations, tracking, status updates
"""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import JSONResponse
from pydantic import ValidationError
from typing import Dict, Any, List, Optional
from app.models.schemas import (
    ShipmentCreateModel,
    ShipmentResponseModel,
    ShipmentUpdateStatusModel,
    TrackingRequestModel,
    TrackingResponseModel,
    QRCodeValidationModel,
    QRCodeResponseModel,
    AssignDeliveryRequestModel,
    TrackingPermissionUpdateModel,
    MessageResponse
)
from app.services.shipment_service import shipment_service
from app.core.security import get_current_user, get_current_delivery_person, get_current_customer

router = APIRouter(prefix="/shipments", tags=["Shipments"])


def _serialize(obj):
    """Recursively convert Firestore Timestamps and datetimes to ISO strings so JSONResponse works."""
    from datetime import datetime
    try:
        # google.cloud.firestore_v1.base_document.DatetimeWithNanoseconds
        # and standard datetime both have isoformat()
        if hasattr(obj, 'isoformat'):
            return obj.isoformat()
    except Exception:
        pass
    if isinstance(obj, dict):
        return {k: _serialize(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_serialize(i) for i in obj]
    return obj


@router.post("", response_model=ShipmentResponseModel, status_code=status.HTTP_201_CREATED)
async def create_shipment(
    shipment_data: ShipmentCreateModel,
    current_user: dict = Depends(get_current_user)
):
    """
    Create new shipment.
    The customer_id is automatically set to the logged-in user's UID.
    Any authenticated user (customer or delivery person) can place an order.
    """
    # Force customer_id to the logged-in user's UID so shipments always
    # appear in that user's dashboard — prevents cross-user data leaks.
    shipment_data.customer_id = current_user['uid']
    shipment = await shipment_service.create_shipment(shipment_data, None)
    return ShipmentResponseModel(**shipment)


@router.get("/{shipment_id}", response_model=ShipmentResponseModel)
async def get_shipment(
    shipment_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Get shipment details"""
    shipment = await shipment_service.get_shipment(shipment_id)
    
    if not shipment:
        raise HTTPException(status_code=404, detail="Shipment not found")
    
    # Verify access: allow if current user is admin, customer, or assigned delivery person
    if current_user.get('role') != 'admin':
        if current_user['uid'] not in [shipment.get('customer_id'), shipment.get('delivery_person_id')]:
            raise HTTPException(status_code= 403, detail="Access denied")
    
    return ShipmentResponseModel(**shipment)


@router.put("/{shipment_id}/status", response_model=MessageResponse)
async def update_status(
    shipment_id: str,
    status_update: ShipmentUpdateStatusModel,
    current_user: dict = Depends(get_current_delivery_person)
):
    """Update shipment status (Delivery Person only)"""
    success = await shipment_service.update_shipment_status(shipment_id, status_update.status)
    
    if not success:
        raise HTTPException(status_code=500, detail="Failed to update status")
    
    return MessageResponse(message="Status updated successfully")


@router.put("/{shipment_id}/tracking-permission", response_model=MessageResponse)
async def update_tracking_permission(
    shipment_id: str,
    permission_update: TrackingPermissionUpdateModel,
    current_user: dict = Depends(get_current_delivery_person)
):
    """Toggle real-time tracking permissions (Delivery Person only)"""
    success = await shipment_service.update_tracking_permission(
        shipment_id, 
        current_user['uid'], 
        permission_update.tracking_enabled
    )
    
    if not success:
        raise HTTPException(status_code=500, detail="Failed to update tracking permission")
        
    status_msg = "enabled" if permission_update.tracking_enabled else "disabled"
    return MessageResponse(message=f"Location tracking {status_msg}")


@router.post("/assign-delivery", response_model=MessageResponse)
async def assign_delivery(
    request: AssignDeliveryRequestModel,
    current_user: dict = Depends(get_current_delivery_person)
):
    """Assign shipment to delivery person after scanning QR"""
    success = await shipment_service.assign_delivery(request.shipment_id, current_user['uid'])
    
    if not success:
        raise HTTPException(status_code=400, detail="Failed to assign shipment. It may not exist or is already assigned.")
        
    return MessageResponse(message="Shipment successfully assigned")


@router.post("/complete", response_model=MessageResponse)
async def complete_delivery_qr(
    request: AssignDeliveryRequestModel, # Repurposing same schema for shipment_id payload
    current_user: dict = Depends(get_current_delivery_person)
):
    """Mark shipment as completed via QR scan verification"""
    success = await shipment_service.complete_delivery(request.shipment_id, current_user['uid'])
    
    if not success:
        raise HTTPException(status_code=400, detail="Failed to complete shipment.")
        
    return MessageResponse(message="Shipment successfully marked as completed!")


@router.put("/{shipment_id}/complete", response_model=MessageResponse)
async def complete_delivery_button(
    shipment_id: str,
    current_user: dict = Depends(get_current_delivery_person)
):
    """Mark shipment as completed via direct UI Button instead of QR scanner"""
    success = await shipment_service.complete_delivery(shipment_id, current_user['uid'])
    
    if not success:
        raise HTTPException(status_code=400, detail="Failed to complete shipment. Check assignment.")
        
    return MessageResponse(message="Delivery completed")



@router.put("/{shipment_id}/start", response_model=MessageResponse)
async def start_delivery(
    shipment_id: str,
    current_user: dict = Depends(get_current_delivery_person)
):
    """
    Driver presses 'Start Delivery'.
    Sets status → out_for_delivery, tracking_enabled → True.
    Notifies the customer automatically.
    """
    success = await shipment_service.start_delivery(shipment_id, current_user['uid'])

    if not success:
        raise HTTPException(status_code=400, detail="Failed to start delivery. Shipment may not be assigned to you.")

    return MessageResponse(message="Delivery started. GPS tracking is now enabled.")


@router.post("/track", response_model=TrackingResponseModel)
async def track_shipment(tracking_request: TrackingRequestModel):
    """Track shipment by tracking ID (Public endpoint)"""
    shipment = await shipment_service.get_shipment(tracking_request.tracking_id)
    
    if not shipment:
        raise HTTPException(status_code=404, detail="Shipment not found")
    
    return TrackingResponseModel(
        shipment=ShipmentResponseModel(**shipment),
        live_location=None,  # Will be populated by frontend via Realtime DB listener
        eta_prediction=None,
        notifications=shipment.get('notifications', [])
    )


@router.get("/customer/{customer_id}")
async def get_customer_shipments(
    customer_id: str,
    current_user: dict = Depends(get_current_customer)
):
    """Get all shipments for a customer"""
    shipments = await shipment_service.get_customer_shipments(customer_id)
    return JSONResponse(content=[_serialize(s) for s in shipments])


@router.get("/delivery-person/{dp_id}")
async def get_delivery_person_shipments(
    dp_id: str,
    current_user: dict = Depends(get_current_delivery_person)
):
    """Get all shipments for a delivery person"""
    if current_user['uid'] != dp_id:
        raise HTTPException(status_code=403, detail="Access denied")
    
    shipments = await shipment_service.get_delivery_person_shipments(dp_id)
    return JSONResponse(content=[_serialize(s) for s in shipments])


@router.post("/qr/validate", response_model=QRCodeResponseModel)
async def validate_qr_code(
    qr_data: QRCodeValidationModel,
    current_user: dict = Depends(get_current_delivery_person)
):
    """Validate scanned QR code"""
    shipment_id = await shipment_service.validate_qr_code(qr_data.qr_code)
    
    if shipment_id:
        return QRCodeResponseModel(
            valid=True,
            shipment_id=shipment_id,
            message="Valid QR code"
        )
    else:
        return QRCodeResponseModel(
            valid=False,
            shipment_id=None,
            message="Invalid QR code"
        )
