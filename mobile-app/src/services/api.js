/**
 * API Client
 * Centralized HTTP client for backend communication
 */
import axios from 'axios';
import AsyncStorage from '@react-native-async-storage/async-storage';
export const API_BASE_URL = 'http://10.40.87.96:8000/api/v1';



const apiClient = axios.create({
    baseURL: API_BASE_URL,
    headers: {
        'Content-Type': 'application/json',
    },
    timeout: 10000,
});

// Request interceptor to add auth token
apiClient.interceptors.request.use(
    async (config) => {
        // Try AsyncStorage first, fallback to global for background tasks
        let token = await AsyncStorage.getItem('authToken');
        if (!token && global.authToken) {
            token = global.authToken;
        }
        
        console.log("INTERCEPTOR TOKEN:", token ? token.substring(0, 15) + '...' : null);

        if (token) {
            config.headers = {
                ...config.headers,
                Authorization: `Bearer ${token}`,
                'ngrok-skip-browser-warning': 'true'
            };
        } else {
            config.headers = {
                ...config.headers,
                'ngrok-skip-browser-warning': 'true'
            };
        }

        return config;
    },
    (error) => Promise.reject(error)
);

// Response interceptor for error handling
apiClient.interceptors.response.use(
    (response) => response,
    (error) => {
        if (error.response?.status === 401) {
            // Handle unauthorized
            AsyncStorage.removeItem('authToken');
        }
        return Promise.reject(error);
    }
);

// API methods
export const api = {
    // Utilities
    getToken: async () => {
        let token = await AsyncStorage.getItem('authToken');
        if (!token && global.authToken) {
            token = global.authToken;
        }
        return token;
    },

    // Auth
    register: (data) => apiClient.post('/auth/register', data),
    login: (data) => apiClient.post('/auth/login', data),
    getProfile: () => apiClient.get('/auth/profile'),

    // Admin
    getAllShipments: () => apiClient.get('/admin/shipments'),
    confirmHubArrival: (shipmentId) => apiClient.put(`/admin/${shipmentId}/hub-arrival`),
    createAdminShipment: (data) => apiClient.post('/admin/create-shipment', data),

    // Shipments
    createShipment: (data) => apiClient.post('/shipments/', data),
    getShipment: (id) => apiClient.get(`/shipments/${id}`),
    updateStatus: (id, status) => apiClient.put(`/shipments/${id}/status`, { status }),
    trackShipment: (trackingId) => apiClient.post('/shipments/track', { tracking_id: trackingId }),
    getCustomerShipments: (customerId) => apiClient.get(`/shipments/customer/${customerId}`),
    getDeliveryPersonShipments: (dpId) => apiClient.get(`/shipments/delivery-person/${dpId}`),
    validateQR: (qrCode) => apiClient.post('/shipments/qr/validate', { qr_code: qrCode }),
    assignDelivery: (shipmentId) => apiClient.post('/shipments/assign-delivery', { shipment_id: shipmentId }),
    startDelivery: (shipmentId) => apiClient.put(`/shipments/${shipmentId}/start`),
    completeDelivery: (shipmentId) => apiClient.post('/shipments/complete', { shipment_id: shipmentId }),
    completeShipment: (id) => apiClient.put(`/shipments/${id}/complete`),
    updateTrackingPermission: (shipmentId, enabled) => apiClient.put(`/shipments/${shipmentId}/tracking-permission`, { tracking_enabled: enabled }),

    // Locations
    updateLocation: (location, shipmentId) => apiClient.post('/locations/update', { ...location, shipment_id: shipmentId }),
    getLiveLocation: (dpId) => apiClient.get(`/locations/live/${dpId}`),

    // Predictions
    predictETA: (shipmentId, currentLocation) =>
        apiClient.post('/predict/eta', { shipment_id: shipmentId, current_location: currentLocation }),

    // Chatbot (legacy single-query)
    chatQuery: (query, userId, trackingId = null) =>
        apiClient.post('/chatbot/query', { query, user_id: userId, tracking_id: trackingId }),

    // Chat Sessions (ChatGPT-style)
    createChatSession: (title = 'New Chat') => apiClient.post('/chat/session', { title }),
    listChatSessions: () => apiClient.get('/chat/sessions'),
    getChatSession: (sessionId) => apiClient.get(`/chat/session/${sessionId}`),
    sendChatMessage: (sessionId, message) => apiClient.post('/chat/message', { session_id: sessionId, message }),
    renameChatSession: (sessionId, title) => apiClient.put(`/chat/session/${sessionId}`, { title }),
    deleteChatSession: (sessionId) => apiClient.delete(`/chat/session/${sessionId}`),

    // Notifications
    getNotifications: (userId) => apiClient.get(`/notifications/${userId}`),
    registerFCMToken: (fcmToken) => apiClient.post('/notifications/register-token', { fcm_token: fcmToken }),
    sendNotification: (userId, title, body, data = {}) =>
        apiClient.post('/notifications/send', { user_id: userId, title, body, data }),
};

export default apiClient;
