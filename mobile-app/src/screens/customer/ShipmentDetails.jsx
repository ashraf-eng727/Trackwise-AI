/**
 * Shipment Details Screen
 * Complete tracking info with live map
 */
import React, { useState, useEffect, useRef } from 'react';
import { View, Text, ScrollView, StyleSheet, TouchableOpacity, Image } from 'react-native';
import LeafletMap from '../../components/LeafletMap';
import { api, API_BASE_URL } from '../../services/api';
import { locationService } from '../../services/location';

export default function ShipmentDetails({ route, navigation }) {
    const { shipmentId } = route.params;
    const [shipment, setShipment] = useState(null);
    const [liveLocation, setLiveLocation] = useState(null);
    const [initialLiveLocation, setInitialLiveLocation] = useState(null);
    const [etaPrediction, setEtaPrediction] = useState(null);
    const [isSimulating, setIsSimulating] = useState(false);
    const mapRef = useRef(null);

    // Inject JS into WebView when live location changes
    useEffect(() => {
        if (liveLocation && mapRef.current) {
            // Animate marker natively in the webview
            mapRef.current.injectJavaScript(
                `if(window.animateMarker) { animateMarker(${liveLocation.latitude}, ${liveLocation.longitude}); } true;`
            );
        }
    }, [liveLocation]);

    useEffect(() => {
        let unsubscribe = null;

        const init = async () => {
            const shipmentData = await fetchShipmentDetails();

            // Only subscribe if tracking is enabled by the delivery person
            if (shipmentData?.tracking_enabled && shipmentData?.delivery_person_id) {
                let isFirst = true;
                unsubscribe = locationService.listenToLocation(
                    shipmentData.delivery_person_id,
                    (loc) => {
                        if (isFirst) {
                            setInitialLiveLocation(loc);
                            isFirst = false;
                        }
                        setLiveLocation(loc);
                    }
                );
            }
        };

        init();

        return () => {
            if (unsubscribe) unsubscribe();
        };
    }, []);

    const simulateMovement = () => {
        if (!shipment?.origin || !shipment?.destination || isSimulating) return;
        setIsSimulating(true);
        
        // Start from origin
        let currentLat = shipment.origin.lat;
        let currentLng = shipment.origin.lng;
        
        // Calculate steps to destination (e.g., 20 steps)
        const steps = 20;
        const latStep = (shipment.destination.lat - currentLat) / steps;
        const lngStep = (shipment.destination.lng - currentLng) / steps;
        
        let currentStep = 0;
        const interval = setInterval(() => {
            currentStep++;
            currentLat += latStep;
            currentLng += lngStep;
            
            // Add slight randomness jitter for realism
            const jitterLat = (Math.random() - 0.5) * 0.0005;
            const jitterLng = (Math.random() - 0.5) * 0.0005;
            
            setLiveLocation({ 
                latitude: currentLat + jitterLat, 
                longitude: currentLng + jitterLng 
            });
            
            if (currentStep >= steps) {
                clearInterval(interval);
                setIsSimulating(false);
            }
        }, 3000); // Step every 3 seconds
    };

    const fetchShipmentDetails = async () => {
        try {
            const response = await api.getShipment(shipmentId);
            setShipment(response.data);

            // Get ETA prediction gracefully
            try {
                const etaResponse = await api.predictETA(shipmentId, null);
                setEtaPrediction(etaResponse.data);
            } catch (etaError) {
                console.log("ETA Prediction not available yet.");
            }

            return response.data;
        } catch (error) {
            console.error('Error:', error);
            return null;
        }
    };

    if (!shipment) {
        return <View style={styles.loading}><Text>Loading...</Text></View>;
    }

    return (
        <ScrollView style={styles.container}>
            <View style={styles.mapContainer}>
                <LeafletMap
                    ref={mapRef}
                    originLat={shipment.origin?.lat}
                    originLng={shipment.origin?.lng}
                    destLat={shipment.destination?.lat}
                    destLng={shipment.destination?.lng}
                    driverLatitude={initialLiveLocation?.latitude}
                    driverLongitude={initialLiveLocation?.longitude}
                />
            </View>

            <View style={styles.details}>
                <Text style={styles.trackingId}>{shipment.shipment_id}</Text>
                <Text style={styles.status}>{shipment.status}</Text>

                <View style={styles.section}>
                    <Text style={styles.sectionTitle}>Destination</Text>
                    <Text>{shipment.destination.address}</Text>
                </View>

                {etaPrediction && (
                    <View style={styles.section}>
                        <Text style={styles.sectionTitle}>Estimated Delivery</Text>
                        <Text style={styles.eta}>{new Date(etaPrediction.predicted_eta).toLocaleString()}</Text>
                        <Text style={styles.confidence}>
                            Confidence: {(etaPrediction.confidence_score * 100).toFixed(0)}%
                        </Text>
                        <Text style={styles.riskScore}>
                            Delay Probability: {(etaPrediction.delay_probability * 100).toFixed(0)}%
                        </Text>
                        <Text style={styles.riskScore}>Risk Score: {etaPrediction.risk_score}/100</Text>
                        <Text style={styles.summary}>{etaPrediction.summary}</Text>
                    </View>
                )}

                <TouchableOpacity 
                    style={[styles.simulateBtn, isSimulating && styles.simulateBtnActive]} 
                    onPress={simulateMovement}
                    disabled={isSimulating}
                >
                    <Text style={styles.simulateBtnText}>
                        {isSimulating ? "🏍️ Simulating Scooter..." : "🎮 Test Scooter Animation"}
                    </Text>
                </TouchableOpacity>

                <View style={styles.section}>
                    <Text style={styles.sectionTitle}>Package Details</Text>
                    {shipment.product_image && (
                        <Image
                            source={{ uri: `${API_BASE_URL.replace('/api/v1', '')}/${shipment.product_image}` }}
                            style={styles.productImage}
                            resizeMode="cover"
                        />
                    )}
                    {shipment.product_name && <Text style={{fontWeight: 'bold', marginBottom: 5}}>Product: {shipment.product_name}</Text>}
                    <Text>Weight: {shipment.package_details?.weight || shipment.product_weight} kg</Text>
                    <Text>Type: {shipment.package_details?.type || shipment.product_description}</Text>
                </View>
            </View>
        </ScrollView>
    );
}

const styles = StyleSheet.create({
    container: {
        flex: 1,
        backgroundColor: '#f5f5f5',
    },
    loading: {
        flex: 1,
        justifyContent: 'center',
        alignItems: 'center',
    },
    mapContainer: {
        width: '100%',
        height: 300,
    },
    details: {
        padding: 20,
    },
    trackingId: {
        fontSize: 24,
        fontWeight: 'bold',
        marginBottom: 5,
    },
    status: {
        fontSize: 16,
        color: '#2196F3',
        textTransform: 'capitalize',
        marginBottom: 20,
    },
    section: {
        backgroundColor: 'white',
        padding: 15,
        borderRadius: 8,
        marginBottom: 15,
    },
    sectionTitle: {
        fontSize: 16,
        fontWeight: 'bold',
        marginBottom: 10,
    },
    eta: {
        fontSize: 18,
        color: '#4CAF50',
        fontWeight: 'bold',
    },
    confidence: {
        fontSize: 14,
        color: '#666',
        marginTop: 5,
    },
    riskScore: {
        fontSize: 14,
        color: '#FF9800',
        marginTop: 5,
    },
    summary: {
        fontSize: 14,
        marginTop: 10,
        fontStyle: 'italic',
    },
    qrSection: {
        backgroundColor: 'white',
        padding: 20,
        borderRadius: 8,
        marginBottom: 15,
        alignItems: 'center',
    },
    qrImage: {
        width: 200,
        height: 200,
        marginVertical: 12,
    },
    qrHint: {
        fontSize: 12,
        color: '#888',
        textAlign: 'center',
        marginBottom: 4,
    },
    qrId: {
        fontSize: 13,
        fontWeight: 'bold',
        color: '#555',
        letterSpacing: 1,
    },
    simulateBtn: {
        backgroundColor: '#2196F3',
        padding: 12,
        borderRadius: 8,
        alignItems: 'center',
        marginHorizontal: 15,
        marginBottom: 15,
    },
    simulateBtnActive: {
        backgroundColor: '#9E9E9E',
    },
    simulateBtnText: {
        color: 'white',
        fontWeight: 'bold',
        fontSize: 16,
    },
});
