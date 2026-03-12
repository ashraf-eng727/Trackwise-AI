/**
 * Main App Entry Point
 * Initializes navigation, auth, and push notification registration
 */
import React, { useEffect, useRef } from 'react';
import { NavigationContainer } from '@react-navigation/native';
import AppNavigator from './src/navigation/AppNavigator';
import AuthProvider from './src/context/AuthContext';
import {
    registerForPushNotifications,
    addNotificationResponseListener,
} from './src/services/notifications';

export default function App() {
    const notificationListener = useRef();

    useEffect(() => {
        // Register device for push notifications on app start
        registerForPushNotifications();

        // Handle notification taps (app in background/quit)
        notificationListener.current = addNotificationResponseListener((response) => {
            const data = response.notification.request.content.data;
            console.log('Notification tapped:', data);
            // Navigation to shipment details can be added here once navigation ref is set up
        });

        return () => {
            if (notificationListener.current) {
                notificationListener.current.remove();
            }
        };
    }, []);

    return (
        <AuthProvider>
            <NavigationContainer>
                <AppNavigator />
            </NavigationContainer>
        </AuthProvider>
    );
}
