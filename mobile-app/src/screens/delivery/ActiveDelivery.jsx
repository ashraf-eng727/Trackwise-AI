/**
 * Active Delivery Screen
 * Shows route and enables location tracking
 */
import React, { useState, useEffect } from 'react';
import { View, Text, TouchableOpacity, StyleSheet, Alert, Image } from 'react-native';
import LeafletMap from '../../components/LeafletMap';
import { locationService } from '../../services/location';
import { api, API_BASE_URL } from '../../services/api';
import { useAuth } from '../../context/AuthContext';
import LoadingSpinner from '../../components/Shared/LoadingSpinner';

export default function ActiveDelivery({ route, navigation }) {
    const { shipmentId } = route.params;
    const [shipment, setShipment] = useState(null);
    const [tracking, setTracking] = useState(false);
    const [locationSubscription, setLocationSubscription] = useState(null);
    const { user } = useAuth();

    useEffect(() => {
        fetchShipment();
        return () => {
            if (locationSubscription) {
                locationSubscription.remove();
            }
        };
    }, []);

    const fetchShipment = async () => {
        try {
            const response = await api.getShipment(shipmentId);
            setShipment(response.data);
        } catch (error) {
            console.error('Error:', error);
        }
    };

    const startDelivery = async () => {
        Alert.alert(
            'Start Delivery',
            'Allow the customer to track your live location?',
            [
                { text: 'NO', style: 'cancel', onPress: () => beginGPSTracking(false) },
                { text: 'YES — Start Tracking', onPress: () => beginGPSTracking(true) }
            ]
        );
    };

    const stopTracking = () => {
        if (locationSubscription) locationSubscription.remove();
        setTracking(false);
    };

    const beginGPSTracking = async (allowCustomerTracking) => {
        try {
            // Single call: sets out_for_delivery + tracking_enabled = true
            if (allowCustomerTracking) {
                await api.startDelivery(shipmentId);
            }
            const perms = await locationService.requestPermissions();
            if (perms.foreground) {
                const subscription = await locationService.startTracking(
                    user.uid,
                    shipmentId,
                    () => { /* location updated in background */ }
                );
                setLocationSubscription(subscription);
                setTracking(true);
                fetchShipment(); // Refresh status badge in UI
            }
        } catch (error) {
            console.error('Start delivery error:', error);
            Alert.alert('Error', 'Failed to start delivery.');
        }
    };

    const updateStatus = async (newStatus) => {
        try {
            await api.updateStatus(shipmentId, newStatus);
            Alert.alert('Success', 'Status updated');
            fetchShipment();
        } catch (error) {
            Alert.alert('Error', 'Failed to update status');
        }
    };

    const completeDelivery = async () => {
        try {
            await api.completeShipment(shipmentId);
            Alert.alert("Success", "Delivery Completed");
            // Stop tracking since it's delivered
            if (locationSubscription) locationSubscription.remove();
            // navigate back or refresh
            navigation.goBack();
        } catch(err){
            console.error(err);
            Alert.alert("Error", "Failed to complete delivery");
        }
    };

    if (!shipment) {
        return <LoadingSpinner message="Loading delivery..." />;
    }


    return (
        <View style={styles.container}>
            <View style={styles.mapContainer}>
                <LeafletMap 
                    originLat={shipment.origin?.lat}
                    originLng={shipment.origin?.lng}
                    destLat={shipment.destination?.lat}
                    destLng={shipment.destination?.lng}
                />
            </View>

            <View style={styles.controls}>
                <Text style={styles.trackingId}>{shipment.shipment_id}</Text>
                {shipment.product_name && <Text style={styles.productName}>Product: {shipment.product_name}</Text>}
                <Text style={styles.address}>{shipment.destination.address}</Text>

                {shipment.product_image && (
                    <Image
                        source={{ uri: `${API_BASE_URL.replace('/api/v1', '')}/${shipment.product_image}` }}
                        style={styles.productImage}
                        resizeMode="cover"
                    />
                )}

                <TouchableOpacity
                    style={[styles.button, tracking && styles.buttonActive]}
                    onPress={tracking ? stopTracking : startDelivery}
                >
                    <Text style={styles.buttonText}>
                        {tracking ? '⏸ Stop Tracking' : '▶ Start Delivery'}
                    </Text>
                </TouchableOpacity>

                <View style={styles.statusButtons}>
                    <TouchableOpacity
                        style={styles.statusButton}
                        onPress={() => updateStatus('picked_up')}
                    >
                        <Text style={styles.statusButtonText}>Picked Up</Text>
                    </TouchableOpacity>

                    <TouchableOpacity
                        style={styles.statusButton}
                        onPress={() => updateStatus('out_for_delivery')}
                    >
                        <Text style={styles.statusButtonText}>Out For Delivery</Text>
                    </TouchableOpacity>

                    <TouchableOpacity
                        style={[styles.statusButton, styles.deliveredButton]}
                        onPress={completeDelivery}
                    >
                        <Text style={styles.statusButtonText}>Delivered</Text>
                    </TouchableOpacity>
                </View>
            </View>
        </View>
    );
}

const styles = StyleSheet.create({
    container: {
        flex: 1,
    },
    loading: {
        flex: 1,
        justifyContent: 'center',
        alignItems: 'center',
    },
    mapContainer: {
        flex: 1,
    },
    controls: {
        padding: 20,
        backgroundColor: 'white',
    },
    trackingId: {
        fontSize: 20,
        fontWeight: 'bold',
        marginBottom: 5,
    },
    productName: {
        fontWeight: 'bold',
        marginBottom: 5,
        color: '#444',
    },
    address: {
        marginBottom: 10,
    },
    productImage: {
        width: '100%',
        height: 120,
        borderRadius: 8,
        marginBottom: 10,
    },
    button: {
        backgroundColor: '#4CAF50',
        padding: 15,
        borderRadius: 8,
        marginTop: 15,
    },
    buttonActive: {
        backgroundColor: '#F44336',
    },
    buttonText: {
        color: 'white',
        textAlign: 'center',
        fontSize: 16,
        fontWeight: 'bold',
    },
    statusButtons: {
        flexDirection: 'row',
        marginTop: 15,
        gap: 10,
    },
    statusButton: {
        flex: 1,
        backgroundColor: '#2196F3',
        padding: 10,
        borderRadius: 8,
    },
    deliveredButton: {
        backgroundColor: '#4CAF50',
    },
    statusButtonText: {
        color: 'white',
        textAlign: 'center',
        fontSize: 12,
    },
});
