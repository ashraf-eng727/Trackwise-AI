"""
Prediction API Routes
ETA prediction and delay estimation
"""
from fastapi import APIRouter, Depends, HTTPException
from datetime import datetime
from app.models.schemas import ETAPredictionRequestModel, ETAPredictionModel
from app.services.prediction_service import eta_predictor
from app.services.shipment_service import shipment_service
from app.core.security import get_current_user
import math

router = APIRouter(prefix="/predict", tags=["Predictions"])


def calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate distance between two points using Haversine formula"""
    R = 6371  # Earth's radius in km
    
    lat1_rad, lat2_rad = math.radians(lat1), math.radians(lat2)
    delta_lat = math.radians(lat2 - lat1)
    delta_lon = math.radians(lon2 - lon1)
    
    a = math.sin(delta_lat / 2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lon / 2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    
    return R * c


@router.post("/eta", response_model=ETAPredictionModel)
async def predict_eta(
    request: ETAPredictionRequestModel,
    current_user: dict = Depends(get_current_user)
):
    """
    Predict delivery ETA using ML model
    Considers distance, traffic, weather, and historical data
    """
    # Get shipment details
    shipment = await shipment_service.get_shipment(request.shipment_id)
    
    if not shipment:
        raise HTTPException(status_code=404, detail="Shipment not found")
    
    # Calculate remaining distance
    dest = shipment['destination']
    
    if request.current_location:
        current_lat = request.current_location.latitude
        current_lon = request.current_location.longitude
    else:
        # Use origin if no current location
        current_lat = shipment['origin']['lat']
        current_lon = shipment['origin']['lng']
    
    distance_km = calculate_distance(
        current_lat, current_lon,
        dest['lat'], dest['lng']
    )
    
    # Get current time info
    now = datetime.utcnow()
    current_hour = now.hour
    current_day = now.weekday()
    
    # Estimate traffic density (rush hour logic)
    traffic_density = 0.7 if current_hour in [7, 8, 9, 17, 18, 19] else 0.3
    
    # Weather score (placeholder - would integrate with weather API)
    weather_score = 0.2
    
    # Package details (handle missing fields if created via Admin UI)
    package = shipment.get('package_details', {})
    package_weight = float(package.get('weight', shipment.get('product_weight', 5.0)))
    package_type = package.get('type', 'standard')
    
    # Predict ETA
    prediction = await eta_predictor.predict_eta(
        distance_km=distance_km,
        traffic_density=traffic_density,
        weather_score=weather_score,
        package_weight=package_weight,
        package_type=package_type,
        current_hour=current_hour,
        current_day=current_day
    )
    
    return ETAPredictionModel(**prediction)


@router.get("/delays/{shipment_id}")
async def get_delay_prediction(
    shipment_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Get delay predictions for a shipment"""
    shipment = await shipment_service.get_shipment(shipment_id)
    
    if not shipment:
        raise HTTPException(status_code=404, detail="Shipment not found")
    
    # Return delay analysis
    return {
        "shipment_id": shipment_id,
        "delay_probability": 0.25,
        "potential_causes": ["Traffic congestion", "High delivery volume"],
        "estimated_delay_minutes": 30
    }
