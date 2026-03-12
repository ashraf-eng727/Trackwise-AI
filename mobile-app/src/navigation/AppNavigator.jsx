/**
 * App Navigation
 * Stack navigator with authentication flow
 */
import React from 'react';
import { createStackNavigator } from '@react-navigation/stack';
import { useAuth } from '../context/AuthContext';

// Auth Screens
import LoginScreen from '../screens/auth/LoginScreen';
import RegisterScreen from '../screens/auth/RegisterScreen';

// Customer Screens
import CustomerDashboard from '../screens/customer/CustomerDashboard';
import TrackShipment from '../screens/customer/TrackShipment';
import ShipmentDetails from '../screens/customer/ShipmentDetails';
import ChatbotScreen from '../screens/customer/ChatbotScreen';
import ChatSessionList from '../screens/customer/ChatSessionList';

// Delivery Person Screens
import DeliveryDashboard from '../screens/delivery/DeliveryDashboard';
import ScanQRScreen from '../screens/delivery/ScanQRScreen';
import ActiveDelivery from '../screens/delivery/ActiveDelivery';

// Admin Screens
import AdminDashboard from '../screens/admin/AdminDashboard';
import AdminCreateShipment from '../screens/admin/AdminCreateShipment';
import AdminShipmentDetails from '../screens/admin/AdminShipmentDetails';

const Stack = createStackNavigator();

export default function AppNavigator() {
    const { user, loading } = useAuth();

    if (loading) {
        return null; // Or loading screen
    }

    return (
        <Stack.Navigator>
            {!user ? (
                // Auth Stack
                <>
                    <Stack.Screen
                        name="Login"
                        component={LoginScreen}
                        options={{ headerShown: false }}
                    />
                    <Stack.Screen
                        name="Register"
                        component={RegisterScreen}
                        options={{ title: 'Create Account' }}
                    />
                </>
            ) : user.role === 'admin' ? (
                // Admin Stack
                <>
                    <Stack.Screen
                        name="AdminDashboard"
                        component={AdminDashboard}
                        options={{ headerShown: false }} // Header defined in component
                    />
                    <Stack.Screen
                        name="AdminCreateShipment"
                        component={AdminCreateShipment}
                        options={{ title: 'Create Shipment' }}
                    />
                    <Stack.Screen
                        name="AdminShipmentDetails"
                        component={AdminShipmentDetails}
                        options={{ title: 'Shipment Details' }}
                    />
                </>
            ) : user.role === 'delivery_person' ? (
                // Delivery Person Stack
                <>
                    <Stack.Screen
                        name="DeliveryDashboard"
                        component={DeliveryDashboard}
                        options={{ title: 'Active Deliveries' }}
                    />
                    <Stack.Screen
                        name="ScanQR"
                        component={ScanQRScreen}
                        options={{ title: 'Scan QR Code' }}
                    />
                    <Stack.Screen
                        name="ActiveDelivery"
                        component={ActiveDelivery}
                        options={{ title: 'Delivery in Progress' }}
                    />
                </>
            ) : (
                // Customer Stack (Default)
                <>
                    <Stack.Screen
                        name="Dashboard"
                        component={CustomerDashboard}
                        options={{ title: 'My Shipments' }}
                    />
                    <Stack.Screen
                        name="TrackShipment"
                        component={TrackShipment}
                        options={{ title: 'Track Shipment' }}
                    />
                    <Stack.Screen
                        name="ShipmentDetails"
                        component={ShipmentDetails}
                        options={{ title: 'Shipment Details' }}
                    />
                    <Stack.Screen
                        name="ChatSessions"
                        component={ChatSessionList}
                        options={{ headerShown: false }}
                    />
                    <Stack.Screen
                        name="Chatbot"
                        component={ChatbotScreen}
                        options={({ route }) => ({
                            title: route.params?.title || 'Chat Assistant',
                            headerStyle: { backgroundColor: '#1565C0' },
                            headerTintColor: '#FFFFFF',
                        })}
                    />
                </>
            )}
        </Stack.Navigator>
    );
}
