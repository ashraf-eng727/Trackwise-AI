/**
 * Delivery Person Dashboard
 */
import React, { useState, useEffect, useCallback } from 'react';
import {
    View,
    Text,
    FlatList,
    TouchableOpacity,
    StyleSheet,
    RefreshControl,
} from 'react-native';
import { useAuth } from '../../context/AuthContext';
import { api } from '../../services/api';
import LoadingSpinner from '../../components/Shared/LoadingSpinner';
import ErrorMessage from '../../components/Shared/ErrorMessage';

const STATUS_COLORS = {
    order_received: '#FF9800',
    picked_up: '#2196F3',
    out_for_delivery: '#9C27B0',
    delivered: '#4CAF50',
    delayed: '#F44336',
};

export default function DeliveryDashboard({ navigation }) {
    const [shipments, setShipments] = useState([]);
    const [loading, setLoading] = useState(true);
    const [refreshing, setRefreshing] = useState(false);
    const [error, setError] = useState(null);
    const { user, logout } = useAuth();

    const fetchShipments = useCallback(async (isRefresh = false) => {
        if (isRefresh) setRefreshing(true);
        setError(null);
        try {
            const response = await api.getDeliveryPersonShipments(user.uid);
            setShipments(response.data);
        } catch (err) {
            setError('Could not load deliveries. Check your connection and try again.');
        } finally {
            setLoading(false);
            setRefreshing(false);
        }
    }, [user]);

    useEffect(() => {
        fetchShipments();
    }, [fetchShipments]);

    const renderShipment = ({ item }) => (
        <TouchableOpacity
            style={styles.card}
            onPress={() => navigation.navigate('ActiveDelivery', { shipmentId: item.shipment_id })}
            activeOpacity={0.75}
        >
            <View style={styles.cardHeader}>
                <Text style={styles.trackingId}>{item.shipment_id}</Text>
                <View style={[styles.statusBadge, { backgroundColor: STATUS_COLORS[item.status] || '#757575' }]}>
                    <Text style={styles.statusBadgeText}>{item.status?.replace(/_/g, ' ')}</Text>
                </View>
            </View>
            <Text style={styles.addressText}>📍 {item.destination?.address}</Text>
        </TouchableOpacity>
    );

    if (loading) return <LoadingSpinner message="Loading deliveries..." />;
    if (error) return <ErrorMessage message={error} onRetry={() => fetchShipments()} />;

    return (
        <View style={styles.container}>
            {/* Header */}
            <View style={styles.header}>
                <View>
                    <Text style={styles.title}>Active Deliveries</Text>
                    <Text style={styles.subTitle}>
                        {shipments.length} shipment{shipments.length !== 1 ? 's' : ''} assigned
                    </Text>
                </View>
                <TouchableOpacity onPress={logout} style={styles.logoutBtn}>
                    <Text style={styles.logoutText}>Logout</Text>
                </TouchableOpacity>
            </View>

            {/* Scan button */}
            <TouchableOpacity
                style={styles.scanButton}
                onPress={() => navigation.navigate('ScanQR')}
                activeOpacity={0.8}
            >
                <Text style={styles.scanIcon}>📷</Text>
                <Text style={styles.scanButtonText}>Scan QR Code</Text>
            </TouchableOpacity>

            <FlatList
                data={shipments}
                renderItem={renderShipment}
                keyExtractor={(item) => item.shipment_id}
                refreshControl={
                    <RefreshControl
                        refreshing={refreshing}
                        onRefresh={() => fetchShipments(true)}
                        colors={['#1565C0']}
                    />
                }
                contentContainerStyle={shipments.length === 0 ? { flex: 1 } : { paddingBottom: 20 }}
                ListEmptyComponent={
                    <View style={styles.emptyContainer}>
                        <Text style={styles.emptyIcon}>🚚</Text>
                        <Text style={styles.emptyText}>No active deliveries</Text>
                    </View>
                }
            />
        </View>
    );
}

const styles = StyleSheet.create({
    container: {
        flex: 1,
        backgroundColor: '#F5F5F5',
    },
    header: {
        flexDirection: 'row',
        justifyContent: 'space-between',
        alignItems: 'center',
        padding: 20,
        backgroundColor: '#FFFFFF',
        elevation: 2,
        shadowColor: '#000',
        shadowOpacity: 0.06,
        shadowRadius: 4,
        shadowOffset: { width: 0, height: 2 },
    },
    title: {
        fontSize: 20,
        fontWeight: 'bold',
        color: '#212121',
    },
    subTitle: {
        fontSize: 13,
        color: '#757575',
        marginTop: 2,
    },
    logoutBtn: {
        paddingHorizontal: 12,
        paddingVertical: 6,
        borderRadius: 6,
        borderWidth: 1,
        borderColor: '#F44336',
    },
    logoutText: {
        color: '#F44336',
        fontSize: 14,
        fontWeight: '600',
    },
    scanButton: {
        flexDirection: 'row',
        alignItems: 'center',
        backgroundColor: '#1565C0',
        paddingVertical: 14,
        paddingHorizontal: 20,
        margin: 16,
        borderRadius: 12,
        gap: 10,
        elevation: 3,
        shadowColor: '#1565C0',
        shadowOpacity: 0.3,
        shadowRadius: 6,
        shadowOffset: { width: 0, height: 3 },
    },
    scanIcon: {
        fontSize: 20,
    },
    scanButtonText: {
        color: '#FFFFFF',
        fontSize: 16,
        fontWeight: '700',
    },
    card: {
        backgroundColor: '#FFFFFF',
        padding: 16,
        marginHorizontal: 16,
        marginBottom: 10,
        borderRadius: 12,
        elevation: 2,
        shadowColor: '#000',
        shadowOpacity: 0.06,
        shadowRadius: 4,
        shadowOffset: { width: 0, height: 2 },
    },
    cardHeader: {
        flexDirection: 'row',
        justifyContent: 'space-between',
        alignItems: 'center',
        marginBottom: 8,
    },
    trackingId: {
        fontSize: 15,
        fontWeight: 'bold',
        color: '#212121',
    },
    statusBadge: {
        paddingHorizontal: 10,
        paddingVertical: 3,
        borderRadius: 12,
    },
    statusBadgeText: {
        color: '#FFFFFF',
        fontSize: 11,
        fontWeight: '600',
        textTransform: 'capitalize',
    },
    addressText: {
        fontSize: 13,
        color: '#616161',
    },
    emptyContainer: {
        flex: 1,
        justifyContent: 'center',
        alignItems: 'center',
    },
    emptyIcon: {
        fontSize: 48,
        marginBottom: 12,
    },
    emptyText: {
        fontSize: 16,
        color: '#9E9E9E',
    },
});
