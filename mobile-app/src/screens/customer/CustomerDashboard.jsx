/**
 * Customer Dashboard
 * View all shipments and track them
 */
import React, { useState, useEffect } from 'react';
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

export default function CustomerDashboard({ navigation }) {
    const [shipments, setShipments] = useState([]);
    const [loading, setLoading] = useState(true);
    const [refreshing, setRefreshing] = useState(false);
    const [error, setError] = useState(null);
    const { user, logout } = useAuth();

    const fetchShipments = async (isRefresh = false) => {
        if (isRefresh) setRefreshing(true);
        setError(null);
        try {
            const response = await api.getCustomerShipments(user.uid);
            setShipments(response.data);
        } catch (err) {
            setError('Could not load shipments. Check your connection and try again.');
        } finally {
            setLoading(false);
            setRefreshing(false);
        }
    };

    useEffect(() => {
        fetchShipments();
    }, []);

    const getStatusStyle = (status) => {
        const colors = {
            order_received: { color: '#FF9800' },
            picked_up: { color: '#2196F3' },
            in_transit: { color: '#2196F3' },
            out_for_delivery: { color: '#4CAF50' },
            delivered: { color: '#4CAF50' },
            delayed: { color: '#F44336' },
        };
        return colors[status] || { color: '#666' };
    };

    const getProgress = (status) => {
        if (!status) return 0;
        const norm = status.toLowerCase();
        if (norm === "created" || norm === "order_received" || norm === "at_hub") return 20;
        if (norm === "assigned") return 40;
        if (norm === "picked_up" || norm === "in_transit") return 60;
        if (norm === "out_for_delivery") return 70;
        if (norm === "delivered") return 100;
        return 0; // Default
    };

    const renderShipment = ({ item }) => (
        <TouchableOpacity
            style={styles.shipmentCard}
            onPress={() => navigation.navigate('ShipmentDetails', { shipmentId: item.shipment_id })}
            activeOpacity={0.75}
        >
            <View style={styles.shipmentHeader}>
                <Text style={styles.trackingId}>{item.shipment_id}</Text>
                <Text style={[styles.status, getStatusStyle(item.status)]}>
                    {item.status?.replace(/_/g, ' ')}
                </Text>
            </View>
            <Text style={styles.destination}>📍 To: {item.destination?.address || 'Unknown Destination'}</Text>
            <View style={styles.progressBar}>
                <View style={[styles.progressFill, { width: `${getProgress(item.status)}%` }]} />
            </View>
            <Text style={styles.progressText}>Progress: {getProgress(item.status)}%</Text>
        </TouchableOpacity>
    );

    if (loading) return <LoadingSpinner message="Loading your shipments..." />;
    if (error) return <ErrorMessage message={error} onRetry={() => fetchShipments()} />;

    return (
        <View style={styles.container}>
            {/* Header */}
            <View style={styles.header}>
                <View>
                    <Text style={styles.welcomeText}>Welcome back 👋</Text>
                    <Text style={styles.subText}>{user?.email}</Text>
                </View>
                <TouchableOpacity onPress={logout} style={styles.logoutBtn}>
                    <Text style={styles.logoutText}>Logout</Text>
                </TouchableOpacity>
            </View>

            {/* Action Buttons */}
            <View style={styles.actionRow}>
                <TouchableOpacity
                    style={styles.actionButton}
                    onPress={() => navigation.navigate('TrackShipment')}
                    activeOpacity={0.8}
                >
                    <Text style={styles.actionIcon}>🔍</Text>
                    <Text style={styles.actionText}>Track by ID</Text>
                </TouchableOpacity>

                <TouchableOpacity
                    style={[styles.actionButton, styles.chatButton]}
                    onPress={() => navigation.navigate('ChatSessions')}
                    activeOpacity={0.8}
                >
                    <Text style={styles.actionIcon}>🤖</Text>
                    <Text style={styles.actionText}>Chat Assistant</Text>
                </TouchableOpacity>
            </View>

            <Text style={styles.sectionTitle}>My Shipments</Text>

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
                ListEmptyComponent={
                    <View style={styles.emptyContainer}>
                        <Text style={styles.emptyIcon}>📦</Text>
                        <Text style={styles.emptyText}>No shipments yet</Text>
                    </View>
                }
                contentContainerStyle={shipments.length === 0 ? { flex: 1 } : null}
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
    welcomeText: {
        fontSize: 18,
        fontWeight: 'bold',
        color: '#212121',
    },
    subText: {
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
    actionRow: {
        flexDirection: 'row',
        margin: 16,
        gap: 12,
    },
    actionButton: {
        flex: 1,
        backgroundColor: '#1565C0',
        padding: 16,
        borderRadius: 12,
        alignItems: 'center',
        elevation: 3,
        shadowColor: '#1565C0',
        shadowOpacity: 0.3,
        shadowRadius: 6,
        shadowOffset: { width: 0, height: 3 },
    },
    chatButton: {
        backgroundColor: '#00897B',
        shadowColor: '#00897B',
    },
    actionIcon: {
        fontSize: 24,
        marginBottom: 6,
    },
    actionText: {
        color: '#FFFFFF',
        fontSize: 13,
        fontWeight: '700',
    },
    sectionTitle: {
        fontSize: 17,
        fontWeight: 'bold',
        color: '#212121',
        marginHorizontal: 16,
        marginBottom: 8,
    },
    shipmentCard: {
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
    shipmentHeader: {
        flexDirection: 'row',
        justifyContent: 'space-between',
        marginBottom: 6,
    },
    trackingId: {
        fontSize: 15,
        fontWeight: 'bold',
        color: '#212121',
    },
    status: {
        fontSize: 13,
        fontWeight: '600',
        textTransform: 'capitalize',
    },
    destination: {
        fontSize: 13,
        color: '#616161',
        marginBottom: 10,
    },
    progressBar: {
        height: 6,
        backgroundColor: '#E0E0E0',
        borderRadius: 3,
        overflow: 'hidden',
        marginBottom: 4,
    },
    progressFill: {
        height: '100%',
        backgroundColor: '#1565C0',
        borderRadius: 3,
    },
    progressText: {
        fontSize: 12,
        color: '#1565C0',
        fontWeight: '600',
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
