/**
 * QR Code Scanner Screen
 */
import React, { useState, useEffect } from 'react';
import { View, Text, Button, StyleSheet, Alert } from 'react-native';
import { CameraView, Camera } from 'expo-camera';
import { api } from '../../services/api';

export default function ScanQRScreen({ route, navigation }) {
    const [hasPermission, setHasPermission] = useState(null);
    const [scanned, setScanned] = useState(false);

    // Check if mode is 'complete' instead of 'assign'
    const mode = route.params?.mode || 'assign';
    const expectedShipmentId = route.params?.expectedShipmentId;

    useEffect(() => {
        (async () => {
            const { status } = await Camera.requestCameraPermissionsAsync();
            setHasPermission(status === 'granted');
        })();
    }, []);

    const handleBarCodeScanned = async ({ type, data }) => {
        setScanned(true);

        try {
            const shipmentId = data; // The QR code contains just "TRKxxxxxx"

            if (mode === 'complete') {
                if (expectedShipmentId && expectedShipmentId !== shipmentId) {
                    Alert.alert('Error', 'Scanned QR code does not match the active shipment!');
                    setScanned(false);
                    return;
                }
                try {
                    await api.completeDelivery(shipmentId);
                    Alert.alert('Success', 'Delivery successfully marked as completed!', [
                        {
                            text: 'OK',
                            onPress: () => {
                                navigation.reset({
                                    index: 0,
                                    routes: [{ name: 'DeliveryDashboard' }],
                                });
                            },
                        },
                    ]);
                } catch (error) {
                    Alert.alert('Error', error.response?.data?.detail || 'Failed to complete delivery.');
                    setScanned(false);
                }
            } else {
                // Default mode: Assign delivery
                try {
                    await api.assignDelivery(shipmentId);
                    Alert.alert('Success', 'Delivery successfully assigned to you.', [
                        {
                            text: 'OK',
                            onPress: () => {
                                navigation.navigate('ActiveDelivery', { shipmentId: shipmentId });
                            },
                        },
                    ]);
                } catch (assignError) {
                    Alert.alert('Error', assignError.response?.data?.detail || 'Failed to assign shipment.');
                    setScanned(false);
                }
            }
        } catch (error) {
            Alert.alert('Error', 'Failed to process QR code');
            setScanned(false);
        }
    };

    if (hasPermission === null) {
        return <Text>Requesting camera permission...</Text>;
    }
    if (hasPermission === false) {
        return <Text>No access to camera</Text>;
    }

    return (
        <View style={styles.container}>
            <CameraView
                onBarcodeScanned={scanned ? undefined : handleBarCodeScanned}
                barcodeScannerSettings={{ barcodeTypes: ['qr'] }}
                style={StyleSheet.absoluteFillObject}
            />
            {scanned && <Button title="Tap to Scan Again" onPress={() => setScanned(false)} />}
        </View>
    );
}

const styles = StyleSheet.create({
    container: {
        flex: 1,
        justifyContent: 'center',
    },
});
