/**
 * Track Shipment Screen
 * Enter tracking ID to track shipment
 */
import React, { useState } from 'react';
import { View, Text, TextInput, TouchableOpacity, StyleSheet, Alert } from 'react-native';
import { api } from '../../services/api';

export default function TrackShipment({ navigation }) {
    const [trackingId, setTrackingId] = useState('');
    const [loading, setLoading] = useState(false);

    const handleTrack = async () => {
        if (!trackingId) {
            Alert.alert('Error', 'Please enter tracking ID');
            return;
        }

        setLoading(true);
        try {
            const response = await api.trackShipment(trackingId);
            navigation.navigate('ShipmentDetails', {
                shipmentId: trackingId,
                shipmentData: response.data
            });
        } catch (error) {
            Alert.alert('Error', 'Shipment not found');
        } finally {
            setLoading(false);
        }
    };

    return (
        <View style={styles.container}>
            <Text style={styles.title}>Track Your Shipment</Text>
            <Text style={styles.subtitle}>Enter your tracking ID to get real-time updates</Text>

            <TextInput
                style={styles.input}
                placeholder="TRK123456"
                value={trackingId}
                onChangeText={setTrackingId}
                autoCapitalize="characters"
            />

            <TouchableOpacity
                style={styles.button}
                onPress={handleTrack}
                disabled={loading}
            >
                <Text style={styles.buttonText}>{loading ? 'Tracking...' : 'Track Shipment'}</Text>
            </TouchableOpacity>
        </View>
    );
}

const styles = StyleSheet.create({
    container: {
        flex: 1,
        padding: 20,
        backgroundColor: '#f5f5f5',
    },
    title: {
        fontSize: 24,
        fontWeight: 'bold',
        marginBottom: 10,
    },
    subtitle: {
        fontSize: 14,
        color: '#666',
        marginBottom: 30,
    },
    input: {
        backgroundColor: 'white',
        padding: 15,
        borderRadius: 8,
        fontSize: 16,
        borderWidth: 1,
        borderColor: '#ddd',
        marginBottom: 20,
    },
    button: {
        backgroundColor: '#2196F3',
        padding: 15,
        borderRadius: 8,
    },
    buttonText: {
        color: 'white',
        textAlign: 'center',
        fontSize: 18,
        fontWeight: 'bold',
    },
});
