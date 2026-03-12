"""
ML Model Training Script
Train Random Forest model for ETA prediction
Run this once to generate the trained model
"""
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score
import joblib
import json
from pathlib import Path

# Generate synthetic training data (replace with real data)
def generate_training_data(n_samples=1000):
    """Generate synthetic shipment data for training"""
    np.random.seed(42)
    
    data = {
        'distance_km': np.random.uniform(1, 500, n_samples),
        'package_weight': np.random.uniform(0.1, 50, n_samples),
        'package_type': np.random.choice([1, 2, 3], n_samples),  # 1=express, 2=standard, 3=economy
        'traffic_density': np.random.uniform(0, 1, n_samples),
        'weather_score': np.random.uniform(0, 1, n_samples),
        'day_of_week': np.random.randint(0, 7, n_samples),
        'hour_of_day': np.random.randint(0, 24, n_samples),
    }
    
    # Calculate delivery time based on features (simplified physics)
    df = pd.DataFrame(data)
    
    # Base speed: 50 km/h for standard, adjusted by traffic and weather
    base_speed = df['package_type'].map({1: 70, 2: 50, 3: 40})  # express, standard, economy
    speed = base_speed * (1 - df['traffic_density'] * 0.4) * (1 - df['weather_score'] * 0.3)
    
    # Add rush hour slowdown
    rush_hour_mask = (df['hour_of_day'].isin([7, 8, 9, 17, 18, 19]))
    speed[rush_hour_mask] *= 0.7
    
    # Delivery time in hours
    df['delivery_time_hours'] = df['distance_km'] / speed + np.random.normal(0, 0.5, n_samples)
    df['delivery_time_hours'] = df['delivery_time_hours'].clip(0.1, None)  # Minimum 6 minutes
    
    return df

def train_model():
    """Train the ETA prediction model"""
    print("Generating training data...")
    df = generate_training_data(n_samples=5000)
    
    # Features and target
    feature_cols = ['distance_km', 'package_weight', 'package_type', 
                    'traffic_density', 'weather_score', 'day_of_week', 'hour_of_day']
    X = df[feature_cols]
    y = df['delivery_time_hours']
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    
    print(f"Training on {len(X_train)} samples...")
    
    # Train Random Forest model
    model = RandomForestRegressor(
        n_estimators=100,
        max_depth=20,
        min_samples_split=5,
        random_state=42,
        n_jobs=-1
    )
    
    model.fit(X_train, y_train)
    
    # Evaluate
    y_pred = model.predict(X_test)
    rmse = np.sqrt(mean_squared_error(y_test, y_pred))
    r2 = r2_score(y_test, y_pred)
    
    print(f"\nModel Performance:")
    print(f"RMSE: {rmse:.2f} hours")
    print(f"R² Score: {r2:.3f}")
    
    # Save model
    model_dir = Path(__file__).resolve().parent.parent.parent / 'trained_models'
    model_dir.mkdir(exist_ok=True)
    
    model_path = model_dir / 'delivery_predictor.pkl'
    joblib.dump(model, model_path)
    print(f"\nModel saved to: {model_path}")
    
    # Save metrics
    metrics = {
        'rmse': float(rmse),
        'r2_score': float(r2),
        'features': feature_cols,
        'n_samples': len(X_train)
    }
    
    metrics_path = model_dir / 'model_metrics.json'
    with open(metrics_path, 'w') as f:
        json.dump(metrics, f, indent=2)
    
    print(f"Metrics saved to: {metrics_path}")
    print("\n✓ Model training complete!")

if __name__ == "__main__":
    train_model()
