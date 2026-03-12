import React, { useState, useEffect, useCallback } from 'react';
import { View, Text, FlatList, StyleSheet, TouchableOpacity, RefreshControl, ActivityIndicator, Alert } from 'react-native';
import { useAuth } from '../../context/AuthContext';
import { api } from '../../services/api';

export default function AdminDashboard({ navigation }) {
    const { user, logout } = useAuth();
    const [shipments, setShipments] = useState([]);
    const [loading, setLoading] = useState(true);
    const [refreshing, setRefreshing] = useState(false);

    const loadShipments = useCallback(async () => {
        try {
            const response = await api.getAllShipments();
            setShipments(response.data);
        } catch (error) {
            console.error('Failed to load shipments:', error);
            Alert.alert('Error', 'Could not load shipments to admin dashboard.');
        } finally {
            setLoading(false);
            setRefreshing(false);
        }
    }, []);

    useEffect(() => {
        loadShipments();
    }, [loadShipments]);

    const handleRefresh = () => {
        setRefreshing(true);
        loadShipments();
    };

    const handleConfirmHubArrival = async (shipmentId) => {
        try {
            await api.confirmHubArrival(shipmentId);
            Alert.alert('Success', `Confirmed ${shipmentId} arrived at hub.`);
            loadShipments(); // refresh the list
        } catch (error) {
            console.error('Failed to confirm hub arrival:', error);
            Alert.alert('Error', 'Failed to confirm hub arrival.');
        }
    };

    const renderShipmentItem = ({ item }) => (
        <TouchableOpacity 
            style={styles.shipmentCard}
            onPress={() => navigation.navigate('AdminShipmentDetails', { shipmentId: item.shipment_id })}
            activeOpacity={0.8}
        >
            <View style={styles.cardHeader}>
                <Text style={styles.trackingId}>{item.shipment_id}</Text>
                <View style={[styles.statusBadge, { backgroundColor: getStatusColor(item.status) }]}>
                    <Text style={styles.statusText}>{item.status.replace(/_/g, ' ').toUpperCase()}</Text>
                </View>
            </View>

            <View style={styles.routeContainer}>
                <Text style={styles.routeText}>{item.origin?.name || 'Origin'}</Text>
                <Text style={styles.arrowText}>→</Text>
                <Text style={styles.routeText}>{item.destination?.name || 'Destination'}</Text>
            </View>

            <View style={styles.adminActions}>
                {item.status === 'created' && (
                    <TouchableOpacity 
                        style={styles.actionButton}
                        onPress={() => handleConfirmHubArrival(item.shipment_id)}
                    >
                        <Text style={styles.actionButtonText}>Confirm Hub Arrival</Text>
                    </TouchableOpacity>
                )}
            </View>
        </TouchableOpacity>
    );

    const getStatusColor = (status) => {
        const colors = {
            'created': '#9e9e9e',
            'at_hub': '#ff9800',
            'assigned': '#2196f3',
            'picked_up': '#3f51b5',
            'out_for_delivery': '#00bcd4',
            'delivered': '#4caf50',
            'delayed': '#f44336'
        };
        return colors[status] || '#757575';
    };

    const getStats = () => {
        const atHub = shipments.filter(s => s.status === 'at_hub').length;
        const active = shipments.filter(s => s.status === 'out_for_delivery').length;
        const complete = shipments.filter(s => s.status === 'delivered').length;
        return { atHub, active, complete, total: shipments.length };
    };

    const stats = getStats();

    return (
        <View style={styles.container}>
            <View style={styles.header}>
                <View>
                    <Text style={styles.greeting}>Admin Dashboard</Text>
                    <Text style={styles.subtitle}>{user?.email}</Text>
                </View>
                <View style={styles.headerActions}>
                    <TouchableOpacity 
                        style={styles.createButton} 
                        onPress={() => navigation.navigate('AdminCreateShipment')}
                    >
                        <Text style={styles.createButtonText}>+ New Order</Text>
                    </TouchableOpacity>
                    <TouchableOpacity style={styles.logoutButton} onPress={logout}>
                        <Text style={styles.logoutText}>Logout</Text>
                    </TouchableOpacity>
                </View>
            </View>

            <View style={styles.statsContainer}>
                <View style={styles.statBox}>
                    <Text style={styles.statNumber}>{stats.total}</Text>
                    <Text style={styles.statLabel}>Total</Text>
                </View>
                <View style={styles.statBox}>
                    <Text style={styles.statNumber}>{stats.atHub}</Text>
                    <Text style={styles.statLabel}>At Hub</Text>
                </View>
                <View style={styles.statBox}>
                    <Text style={styles.statNumber}>{stats.active}</Text>
                    <Text style={styles.statLabel}>Active</Text>
                </View>
                <View style={styles.statBox}>
                    <Text style={styles.statNumber}>{stats.complete}</Text>
                    <Text style={styles.statLabel}>Delv'd</Text>
                </View>
            </View>

            <View style={styles.listContainer}>
                <Text style={styles.sectionTitle}>System Shipments</Text>
                {loading ? (
                    <ActivityIndicator size="large" color="#1565C0" style={styles.loader} />
                ) : shipments.length === 0 ? (
                    <View style={styles.emptyState}>
                        <Text style={styles.emptyStateText}>No shipments found in the system</Text>
                    </View>
                ) : (
                    <FlatList
                        data={shipments}
                        keyExtractor={(item) => item.shipment_id}
                        renderItem={renderShipmentItem}
                        refreshControl={
                            <RefreshControl refreshing={refreshing} onRefresh={handleRefresh} />
                        }
                        contentContainerStyle={styles.listContent}
                    />
                )}
            </View>
        </View>
    );
}

const styles = StyleSheet.create({
    container: {
        flex: 1,
        backgroundColor: '#f5f5f5',
    },
    header: {
        backgroundColor: '#1565C0',
        padding: 20,
        paddingTop: 50,
        flexDirection: 'row',
        justifyContent: 'space-between',
        alignItems: 'center',
    },
    greeting: {
        fontSize: 24,
        fontWeight: 'bold',
        color: 'white',
    },
    subtitle: {
        fontSize: 14,
        color: '#E3F2FD',
        marginTop: 4,
    },
    headerActions: {
        flexDirection: 'row',
        alignItems: 'center',
    },
    createButton: {
        backgroundColor: '#4CAF50',
        paddingHorizontal: 12,
        paddingVertical: 8,
        borderRadius: 8,
        marginRight: 10,
    },
    createButtonText: {
        color: 'white',
        fontWeight: 'bold',
        fontSize: 12,
    },
    logoutButton: {
        padding: 8,
        backgroundColor: 'rgba(255,255,255,0.2)',
        borderRadius: 8,
    },
    logoutText: {
        color: 'white',
        fontWeight: 'bold',
    },
    statsContainer: {
        flexDirection: 'row',
        padding: 15,
        justifyContent: 'space-between',
    },
    statBox: {
        backgroundColor: 'white',
        flex: 1,
        margin: 5,
        padding: 15,
        borderRadius: 12,
        alignItems: 'center',
        shadowColor: '#000',
        shadowOffset: { width: 0, height: 2 },
        shadowOpacity: 0.1,
        shadowRadius: 4,
        elevation: 2,
    },
    statNumber: {
        fontSize: 24,
        fontWeight: 'bold',
        color: '#1565C0',
    },
    statLabel: {
        fontSize: 12,
        color: '#757575',
        marginTop: 4,
    },
    listContainer: {
        flex: 1,
        padding: 15,
        paddingTop: 5,
    },
    sectionTitle: {
        fontSize: 18,
        fontWeight: 'bold',
        color: '#333',
        marginBottom: 15,
    },
    listContent: {
        paddingBottom: 20,
    },
    shipmentCard: {
        backgroundColor: 'white',
        borderRadius: 12,
        padding: 15,
        marginBottom: 15,
        shadowColor: '#000',
        shadowOffset: { width: 0, height: 2 },
        shadowOpacity: 0.1,
        shadowRadius: 4,
        elevation: 2,
    },
    cardHeader: {
        flexDirection: 'row',
        justifyContent: 'space-between',
        alignItems: 'center',
        marginBottom: 12,
    },
    trackingId: {
        fontSize: 16,
        fontWeight: 'bold',
        color: '#333',
    },
    statusBadge: {
        paddingHorizontal: 10,
        paddingVertical: 4,
        borderRadius: 12,
    },
    statusText: {
        color: 'white',
        fontSize: 10,
        fontWeight: 'bold',
    },
    routeContainer: {
        flexDirection: 'row',
        alignItems: 'center',
        marginBottom: 15,
        backgroundColor: '#f5f5f5',
        padding: 10,
        borderRadius: 8,
    },
    routeText: {
        flex: 1,
        fontSize: 14,
        color: '#555',
    },
    arrowText: {
        marginHorizontal: 10,
        color: '#9e9e9e',
        fontSize: 18,
    },
    adminActions: {
        borderTopWidth: 1,
        borderTopColor: '#f0f0f0',
        paddingTop: 10,
        flexDirection: 'row',
        justifyContent: 'flex-end',
    },
    actionButton: {
        backgroundColor: '#4caf50',
        paddingHorizontal: 15,
        paddingVertical: 8,
        borderRadius: 8,
    },
    actionButtonText: {
        color: 'white',
        fontWeight: 'bold',
        fontSize: 12,
    },
    loader: {
        marginTop: 40,
    },
    emptyState: {
        alignItems: 'center',
        justifyContent: 'center',
        padding: 40,
        backgroundColor: 'white',
        borderRadius: 12,
    },
    emptyStateText: {
        fontSize: 16,
        color: '#757575',
    },
});
