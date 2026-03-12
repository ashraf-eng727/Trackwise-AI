/**
 * Location Service
 * GPS tracking and background location updates
 */
import * as Location from 'expo-location';
import { database } from './firebase';
import { ref, set, onValue } from 'firebase/database';
import { api } from './api';

export const locationService = {
    // Request location permissions
    async requestPermissions() {
        const { status } = await Location.requestForegroundPermissionsAsync();
        if (status !== 'granted') {
            throw new Error('Location permission denied');
        }

        const bgStatus = await Location.requestBackgroundPermissionsAsync();
        return { foreground: status === 'granted', background: bgStatus.status === 'granted' };
    },

    // Get current location
    async getCurrentLocation() {
        const location = await Location.getCurrentPositionAsync({
            accuracy: Location.Accuracy.High,
        });

        return {
            latitude: location.coords.latitude,
            longitude: location.coords.longitude,
            heading: location.coords.heading,
            speed: location.coords.speed,
            timestamp: new Date(location.timestamp).toISOString(),
        };
    },

    // Start tracking (for delivery persons)
    startTracking(deliveryPersonId, shipmentId, onLocationUpdate) {
        return Location.watchPositionAsync(
            {
                accuracy: Location.Accuracy.High,
                timeInterval: 5000, // Update every 5 seconds
                distanceInterval: 5, // Match user request
            },
            async (location) => {
                const locationData = {
                    latitude: location.coords.latitude,
                    longitude: location.coords.longitude,
                    heading: location.coords.heading,
                    speed: location.coords.speed,
                    timestamp: new Date(location.timestamp).toISOString(),
                };

                // Route through our backend API as requested
                try {
                    await api.updateLocation(locationData, shipmentId);
                } catch (err) {
                    console.error('Failed to update location to API', err);
                }

                if (onLocationUpdate) {
                    onLocationUpdate(locationData);
                }
            }
        );
    },

    // Listen to delivery person location
    listenToLocation(deliveryPersonId, callback) {
        const locRef = ref(database, `live_locations/${deliveryPersonId}`);
        return onValue(locRef, (snapshot) => {
            const data = snapshot.val();
            if (data && callback) {
                callback(data);
            }
        });
    },
};
