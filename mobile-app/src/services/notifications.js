/**
 * Push Notifications Service (Mobile)
 * Registers for Expo push notifications and stores the token on the backend.
 *
 * NOTE: Push tokens require an EAS project UUID (run `eas init` to get one).
 * In Expo Go without EAS the token fetch is skipped gracefully.
 */
import * as Notifications from 'expo-notifications';
import { Platform } from 'react-native';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { api } from './api';

// EAS project UUID — replace with the value from your eas.json after running `eas init`
const EAS_PROJECT_ID = "f4e2156d-654d-476e-baca-8f3acd62a326";

// Configure how notifications behave while the app is foregrounded
Notifications.setNotificationHandler({
    handleNotification: async () => ({
        shouldShowAlert: true,
        shouldPlaySound: true,
        shouldSetBadge: true,
    }),
});

/**
 * Request notification permissions and obtain the Expo push token.
 * Returns null silently when running in Expo Go without an EAS project.
 */
export async function registerForPushNotifications() {
    try {
        // Android requires a notification channel
        if (Platform.OS === 'android') {
            await Notifications.setNotificationChannelAsync('default', {
                name: 'Shipment Updates',
                importance: Notifications.AndroidImportance.MAX,
                vibrationPattern: [0, 250, 250, 250],
                lightColor: '#1565C0',
            });
        }

        // Request permissions
        const { status: existingStatus } = await Notifications.getPermissionsAsync();
        let finalStatus = existingStatus;

        if (existingStatus !== 'granted') {
            const { status } = await Notifications.requestPermissionsAsync();
            finalStatus = status;
        }

        if (finalStatus !== 'granted') {
            console.warn('Push notification permission denied');
            return null;
        }

        // Push tokens require an EAS UUID — skip gracefully if not configured
        if (!EAS_PROJECT_ID) {
            console.warn('Push notifications disabled: set EAS_PROJECT_ID in notifications.js after running `eas init`.');
            return null;
        }

        const tokenData = await Notifications.getExpoPushTokenAsync({
            projectId: EAS_PROJECT_ID,
        });
        const token = tokenData.data;

        // Cache locally
        await AsyncStorage.setItem('expoPushToken', token);

        // Register with backend (fire-and-forget)
        // [TEMPORARY FIX] Disable backend push token sync for now
        // try {
        //     await api.registerFCMToken(token);
        //     console.log('FCM token registered with backend:', token);
        // } catch (err) {
        //     console.warn('Could not register push token with backend:', err.message);
        // }

        return token;
    } catch (error) {
        console.error('registerForPushNotifications error:', error);
        return null;
    }
}

/**
 * Listen for notifications received while the app is foregrounded.
 * @returns {Subscription} Call .remove() to clean up
 */
export function addNotificationReceivedListener(handler) {
    return Notifications.addNotificationReceivedListener(handler);
}

/**
 * Listen for when the user taps a notification.
 * @returns {Subscription} Call .remove() to clean up
 */
export function addNotificationResponseListener(handler) {
    return Notifications.addNotificationResponseReceivedListener(handler);
}
