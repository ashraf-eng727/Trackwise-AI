/**
 * LoadingSpinner — Full-screen centered activity indicator
 */
import React from 'react';
import { View, ActivityIndicator, Text, StyleSheet } from 'react-native';

export default function LoadingSpinner({ message = 'Loading...' }) {
    return (
        <View style={styles.container}>
            <ActivityIndicator size="large" color="#1565C0" />
            {message ? <Text style={styles.text}>{message}</Text> : null}
        </View>
    );
}

const styles = StyleSheet.create({
    container: {
        flex: 1,
        justifyContent: 'center',
        alignItems: 'center',
        backgroundColor: '#F5F5F5',
        gap: 14,
    },
    text: {
        fontSize: 15,
        color: '#757575',
        marginTop: 12,
    },
});
