# AI-Powered Real-Time Shipment Tracking Platform

## 🎯 Quick Start Guide

### Prerequisites Completed ✓
- Firebase project created
- Google Maps API keys obtained
- Development tools installed
- All credentials filled in CREDENTIALS_TEMPLATE.md

---

## 🚀 Step 1: Configure Backend

### 1.1 Add Firebase Credentials
```bash
cd backend
# Place your firebase-admin-sdk.json in the credentials folder
cp /path/to/firebase-admin-sdk.json credentials/
```

### 1.2 Create .env File
```bash
# Copy the template
cp .env.example .env

# Edit .env and add your actual credentials:
# - FIREBASE_ADMIN_SDK_PATH
# - FIREBASE_PROJECT_ID  
# - FIREBASE_DATABASE_URL
# - GOOGLE_MAPS_API_KEY (backend key)
# - WEATHER_API_KEY
# - SECRET_KEY (generate with: openssl rand -hex 32)
```

### 1.3 Install Dependencies
```bash
pip install -r requirements.txt
```

### 1.4 Train ML Model
```bash
# This creates the trained ETA prediction model
python app/ml/models/train_eta_model.py
```

### 1.5 Deploy Firebase Rules
```bash
cd ../firebase

# Deploy Firestore rules
firebase deploy --only firestore:rules

# Deploy Realtime Database rules
firebase deploy --only database
```

### 1.6 Start Backend Server
```bash
cd ../backend
uvicorn app.main:app --reload

# Server will run at http://localhost:8000
# API docs at http://localhost:8000/docs
```

---

## 📱 Step 2: Configure Mobile App

### 2.1 Update Firebase Config
Edit `mobile-app/src/services/firebase.js`:
```javascript
const firebaseConfig = {
  apiKey: "YOUR_API_KEY",
  authDomain: "YOUR_PROJECT_ID.firebaseapp.com",
  databaseURL: "https://YOUR_PROJECT_ID-default-rtdb.firebaseio.com",
  projectId: "YOUR_PROJECT_ID",
  storageBucket: "YOUR_PROJECT_ID.appspot.com",
  messagingSenderId: "YOUR_MESSAGING_SENDER_ID",
  appId: "YOUR_APP_ID"
};
```

### 2.2 Add Google Maps API Key  
Edit `mobile-app/app.json`:
```json
{
  "android": {
    "config": {
      "googleMaps": {
        "apiKey": "YOUR_ANDROID_GOOGLE_MAPS_API_KEY"
      }
    }
  }
}
```

### 2.3 Add google-services.json
```bash
# Place your google-services.json in the android/app folder
cp /path/to/google-services.json android/app/
```

### 2.4 Install Dependencies
```bash
cd mobile-app
npm install
```

### 2.5 Start Expo
```bash
npx expo start

# Then press 'a' to start Android emulator
# OR scan QR code with Expo Go app on physical device
```

---

## ✅ Verification

### Backend Health Check
```bash
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "healthy",
  "environment": "development",
  "firebase": "connected",
  "ml_model": "loaded"
}
```

### Test API Endpoints
Visit: http://localhost:8000/docs
- Interactive Swagger UI with all endpoints
- Test registration, login, shipments, predictions

### Mobile App Testing
1. Register as **Customer** or **Delivery Person**
2. **Customer**: Track shipments, view ETA predictions
3. **Delivery Person**: Scan QR codes, update delivery status, enable GPS tracking

---

## 📊 Features to Test

### Customer Flow
- ✅ Login/Register
- ✅ View shipment list
- ✅ Track shipment by ID
- ✅ View live location on map
- ✅ See ML-powered ETA prediction
- ✅ View risk score and delay probability

### Delivery Person Flow
- ✅ Login/Register
- ✅ View active deliveries
- ✅ Scan QR code to validate shipment
- ✅ Start GPS tracking
- ✅ Update shipment status
- ✅ View route on map

---

## 🔧 Troubleshooting

### Backend Issues

**Firebase Connection Error:**
```bash
# Verify credentials path in .env
# Check firebase-admin-sdk.json exists
ls credentials/firebase-admin-sdk.json
```

**ML Model Not Loading:**
```bash
# Retrain the model
python app/ml/models/train_eta_model.py

# Verify model file exists
ls trained_models/delivery_predictor.pkl
```

### Mobile App Issues

**Expo Not Starting:**
```bash
# Clear cache
npx expo start -c
```

**Maps Not Showing:**
- Verify Google Maps API key in app.json
- Check API is enabled in Google Cloud Console

**Location Not Updating:**
- Grant location permissions in device settings
- Check Firebase Realtime Database rules

---

## 📁 Project Structure

```
shipment-tracker-platform/
├── backend/                 # Python FastAPI backend
│   ├── app/
│   │   ├── api/v1/routes/  # API endpoints
│   │   ├── core/           # Config, Firebase, Security
│   │   ├── models/         # Pydantic schemas
│   │   ├── services/       # Business logic
│   │   ├── ml/             # ML models & training
│   │   └── main.py         # FastAPI app
│   ├── credentials/        # Firebase admin SDK
│   ├── trained_models/     # ML model files
│   └── requirements.txt
│
├── mobile-app/             # React Native Expo app
│   ├── src/
│   │   ├── screens/        # UI screens
│   │   ├── components/     # Reusable components
│   │   ├── services/       # API, Firebase, Location
│   │   ├── navigation/     # App navigation
│   │   └── context/        # Auth context
│   ├── App.js
│   ├── app.json           # Expo config
│   └── package.json
│
└── firebase/              # Firebase config files
    ├── firestore.rules
    └── database.rules
```

---

## 🎓 Next Steps

1. **Add More Test Data**: Create sample shipments in Firestore
2. **Test Real Scenarios**: Try actual GPS tracking with physical device
3. **Customize ML Model**: Replace synthetic data with real historical data
4. **Enhance NLP**: Add more intents to chatbot service
5. **Deploy to Production**: Use Firebase Hosting + Cloud Run

---

## 📞 Support

Refer to main documentation:
- [README.md](../README.md) - Complete project overview
- [SETUP_GUIDE.md](../SETUP_GUIDE.md) - Detailed setup instructions
- [ARCHITECTURE.md](../ARCHITECTURE.md) - System architecture

---

**Status**: ✅ Ready to run!  
**Last Updated**: 2026-02-14
