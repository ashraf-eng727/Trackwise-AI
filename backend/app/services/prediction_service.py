"""
ETA Prediction Service
Machine Learning-based delivery time prediction
Uses Random Forest or Gradient Boosting for ETA calculation
"""
from datetime import datetime, timedelta
from typing import Dict, Optional
# import joblib  # Temporarily disabled until sklearn installed
from pathlib import Path
import logging
from app.core.config import settings

logger = logging.getLogger(__name__)


class ETAPredictorService:
    """ML-based ETA prediction service"""
    
    def __init__(self):
        self.model = None
        self.model_loaded = False
    
    def load_model(self):
        """Load trained ML model"""
        try:
            # Skip if joblib not available
            import joblib
            model_path = settings.get_ml_model_path()
            if model_path.exists():
                self.model = joblib.load(model_path)
                self.model_loaded = True
                logger.info("ML model loaded successfully")
            else:
                logger.warning(f"ML model not found at: {model_path}. Using fallback prediction.")
        except ImportError:
            logger.warning("joblib/sklearn not installed. Using fallback prediction.")
        except Exception as e:
            logger.error(f"Failed to load ML model: {str(e)}")
    
    async def predict_eta(
        self,
        distance_km: float,
        traffic_density: float,
        weather_score: float,
        package_weight: float,
        package_type: str,
        current_hour: int,
        current_day: int
    ) -> Dict:
        """
        Predict delivery ETA using ML model
        
        Returns:
            Dictionary with predicted_eta, confidence, delay_probability, risk_score
        """
        try:
            # If model not loaded, use fallback calculation
            if not self.model_loaded:
                return self._fallback_prediction(distance_km, traffic_density)
            
            # Prepare features
            features = [
                distance_km,
                package_weight,
                1 if package_type == 'express' else (2 if package_type == 'standard' else 3),
                traffic_density,
                weather_score,
                current_day,
                current_hour
            ]
            
            # Predict delivery time in hours
            predicted_hours = self.model.predict([features])[0]
            
            # Calculate ETA
            predicted_eta = datetime.utcnow() + timedelta(hours=predicted_hours)
            
            # Calculate delay probability (based on traffic and weather)
            delay_probability = min(0.9, (traffic_density * 0.5 + weather_score * 0.3))
            
            # Calculate risk score (0-100)
            risk_score = int(delay_probability * 100)
            
            # Confidence score (inverse of variance)
            confidence = max(0.5, 1.0 - (traffic_density * weather_score * 0.3))
            
            # Confidence interval (±2 hours as RMSE estimate)
            confidence_interval = {
                "lower": predicted_eta - timedelta(hours=2),
                "upper": predicted_eta + timedelta(hours=2)
            }
            
            # Generate summary
            summary = self._generate_summary(
                predicted_hours,
                distance_km,
                delay_probability,
                risk_score
            )
            
            return {
                "predicted_eta": predicted_eta,
                "confidence_score": round(confidence, 2),
                "delay_probability": round(delay_probability, 2),
                "risk_score": risk_score,
                "summary": summary,
                "confidence_interval": confidence_interval
            }
            
        except Exception as e:
            logger.error(f"Prediction failed: {str(e)}")
            return self._fallback_prediction(distance_km, traffic_density)
    
    def _fallback_prediction(self, distance_km: float, traffic_density: float) -> Dict:
        """Fallback prediction when ML model unavailable"""
        # Simple calculation: distance / average_speed
        average_speed = 50  # km/h
        hours = (distance_km / average_speed) * (1 + traffic_density * 0.5)
        
        predicted_eta = datetime.utcnow() + timedelta(hours=hours)
        
        return {
            "predicted_eta": predicted_eta,
            "confidence_score": 0.7,
            "delay_probability": traffic_density * 0.5,
            "risk_score": int(traffic_density * 50),
            "summary": f"Estimated delivery in {hours:.1f} hours based on {distance_km:.0f} km distance.",
            "confidence_interval": {
                "lower": predicted_eta - timedelta(hours=1),
                "upper": predicted_eta + timedelta(hours=1)
            }
        }
    
    def _generate_summary(
        self,
        hours: float,
        distance_km: float,
        delay_probability: float,
        risk_score: int
    ) -> str:
        """Generate natural language summary"""
        risk_level = "low" if risk_score < 30 else ("medium" if risk_score < 60 else "high")
        
        summary = (
            f"Estimated delivery in {hours:.1f} hours based on {distance_km:.0f} km remaining distance. "
            f"{risk_level.capitalize()} risk score of {risk_score}. "
        )
        
        if delay_probability > 0.5:
            summary += f"High delay probability ({delay_probability*100:.0f}%) due to traffic conditions."
        else:
            summary += "Favorable conditions for on-time delivery."
        
        return summary


# Global ETA predictor instance
eta_predictor = ETAPredictorService()
