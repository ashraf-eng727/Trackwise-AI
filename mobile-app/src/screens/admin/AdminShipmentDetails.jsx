/**
 * Admin Shipment Details Screen
 * Shows full shipment details and allows downloading the printable QR Code PDF
 */
import React, { useState, useEffect } from 'react';
import { View, Text, ScrollView, StyleSheet, TouchableOpacity, Alert, Linking, Image } from 'react-native';
import { api, API_BASE_URL } from '../../services/api';

export default function AdminShipmentDetails({ route, navigation }) {
    const { shipmentId } = route.params;
    const [shipment, setShipment] = useState(null);

    useEffect(() => {
        loadShipment();
    }, []);

    const loadShipment = async () => {
        try {
            const response = await api.getShipment(shipmentId);
            setShipment(response.data);
        } catch (error) {
            console.error('Failed to load shipment:', error);
            Alert.alert('Error', 'Could not load shipment details.');
        }
    };

    const handleDownloadPDF = async () => {
        if (!shipment?.qr_code) {
            Alert.alert("Error", "This shipment has no generated QR code.");
            return;
        }
        
        // Open the backend PDF endpoint in the device browser to handle the download native-style
        const token = api.getToken ? await api.getToken() : '';
        const pdfUrl = `${API_BASE_URL}/admin/shipment/${shipment.shipment_id}/qr-pdf?auth_token=${token}`;
        
        try {
            const supported = await Linking.canOpenURL(pdfUrl);
            if (supported) {
                await Linking.openURL(pdfUrl);
            } else {
                Alert.alert("Notice", `Please open this URL in a browser to download the PDF: ${pdfUrl}`);
            }
        } catch (err) {
            Alert.alert("Error", "An error occurred while trying to open the PDF link.");
        }
    };

    if (!shipment) {
        return <View style={styles.loading}><Text>Loading...</Text></View>;
    }

    return (
        <ScrollView style={styles.container}>
            <View style={styles.header}>
                <Text style={styles.trackingId}>{shipment.shipment_id}</Text>
                <Text style={styles.status}>{shipment.status.replace(/_/g, ' ').toUpperCase()}</Text>
            </View>

            <View style={styles.card}>
                <Text style={styles.sectionTitle}>Customer Information</Text>
                <Text>Email: {shipment.customer_email}</Text>
                <Text>ID: {shipment.customer_id}</Text>
                <Text>Destination: {shipment.destination?.name || shipment.destination?.address}</Text>
            </View>

            <View style={styles.card}>
                <Text style={styles.sectionTitle}>Printable Label (Internal)</Text>
                <Text style={styles.hint}>
                    This QR code is used by Delivery Partners to claim shipments and start deliveries. Customers cannot see this.
                </Text>
                
                {shipment.qr_code ? (
                    <Image
                        source={{ uri: `${API_BASE_URL.replace('/api/v1', '')}/${shipment.qr_code}` }}
                        style={styles.qrPreview}
                        resizeMode="contain"
                    />
                ) : (
                    <View style={styles.emptyQrContainer}>
                        <Text style={styles.emptyQrText}>No preview unavailable</Text>
                    </View>
                )}

                <TouchableOpacity style={styles.downloadButton} onPress={handleDownloadPDF}>
                    <Text style={styles.downloadButtonText}>📄 Download QR PDF</Text>
                </TouchableOpacity>
            </View>
        </ScrollView>
    );
}

const styles = StyleSheet.create({
    container: {
        flex: 1,
        backgroundColor: '#f5f5f5',
        padding: 16,
    },
    loading: {
        flex: 1,
        justifyContent: 'center',
        alignItems: 'center',
    },
    header: {
        marginBottom: 20,
    },
    trackingId: {
        fontSize: 24,
        fontWeight: 'bold',
        color: '#1565C0',
    },
    status: {
        fontSize: 16,
        color: '#FF9800',
        fontWeight: 'bold',
        marginTop: 5,
    },
    card: {
        backgroundColor: 'white',
        borderRadius: 12,
        padding: 16,
        marginBottom: 16,
        shadowColor: '#000',
        shadowOffset: { width: 0, height: 2 },
        shadowOpacity: 0.1,
        shadowRadius: 4,
        elevation: 2,
    },
    sectionTitle: {
        fontSize: 18,
        fontWeight: 'bold',
        marginBottom: 10,
        color: '#333',
    },
    hint: {
        fontSize: 13,
        color: '#666',
        marginBottom: 15,
        fontStyle: 'italic',
    },
    qrPreview: {
        width: 150,
        height: 150,
        alignSelf: 'center',
        marginBottom: 15,
    },
    downloadButton: {
        backgroundColor: '#4CAF50',
        padding: 15,
        borderRadius: 8,
        alignItems: 'center',
    },
    downloadButtonText: {
        color: 'white',
        fontWeight: 'bold',
        fontSize: 16,
    },
    emptyQrContainer: {
        width: 150,
        height: 150,
        backgroundColor: '#eee',
        justifyContent: 'center',
        alignItems: 'center',
        alignSelf: 'center',
        marginBottom: 15,
        borderRadius: 8,
        borderWidth: 1,
        borderColor: '#ccc',
        borderStyle: 'dashed'
    },
    emptyQrText: {
        color: '#999',
        fontSize: 12,
        textAlign: 'center'
    }
});
