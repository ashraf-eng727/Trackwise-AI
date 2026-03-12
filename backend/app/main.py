"""
FastAPI Main Application
AI-Powered Real-Time Shipment Tracking Platform Backend
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.core.config import settings
from app.core.firebase import firebase_service
from app.services.prediction_service import eta_predictor
from app.api.v1.api import api_router
import logging
import os

# Configure logging
logging.basicConfig(
    level=settings.log_level,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Shipment Tracking API",
    description="AI-powered real-time shipment tracking with ML-based ETA prediction",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins if not settings.is_production else ["https://yourdomain.com"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Startup event
@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    logger.info("Starting application...")
    
    try:
        # Firebase is already initialized via singleton
        logger.info("Firebase initialized✓")
        
        # Load ML model
        eta_predictor.load_model()
        logger.info("ML model loaded")
        
        logger.info("Application startup complete!")
        
    except Exception as e:
        logger.error(f"Startup failed: {str(e)}")
        raise


# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("Shutting down application...")


# Health check
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "environment": settings.environment,
        "firebase": "connected",
        "ml_model": "loaded" if eta_predictor.model_loaded else "not_loaded"
    }


# Include API router
app.include_router(api_router, prefix="/api/v1")

# Serve QR code images as static files
# Access at: http://<server>/qrcodes/<shipment_id>.png
QR_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "qrcodes")
os.makedirs(QR_DIR, exist_ok=True)
app.mount("/qrcodes", StaticFiles(directory=QR_DIR), name="qrcodes")

# Serve product images as static files
# Access at: http://<server>/product_images/<shipment_id>_product.jpg
PRODUCT_IMG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "product_images")
os.makedirs(PRODUCT_IMG_DIR, exist_ok=True)
app.mount("/product_images", StaticFiles(directory=PRODUCT_IMG_DIR), name="product_images")

# Root endpoint
@app.get("/")
async def root():
    """API root"""
    return {
        "message": "Welcome to Shipment Tracking API",
        "version": "1.0.0",
        "docs": "/docs"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.is_development
    )
