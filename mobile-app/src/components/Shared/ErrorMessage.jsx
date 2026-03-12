/**
 * ErrorMessage — Reusable error card with optional retry action
 */
import React from 'react';
import { View, Text, TouchableOpacity, StyleSheet } from 'react-native';

export default function ErrorMessage({ message = 'Something went wrong.', onRetry }) {
    return (
        <View style={styles.container}>
            <Text style={styles.icon}>⚠️</Text>
            <Text style={styles.message}>{message}</Text>
            {onRetry && (
                <TouchableOpacity style={styles.retryButton} onPress={onRetry} activeOpacity={0.7}>
                    <Text style={styles.retryText}>Try Again</Text>
                </TouchableOpacity>
            )}
        </View>
    );
}

const styles = StyleSheet.create({
    container: {
        flex: 1,
        justifyContent: 'center',
        alignItems: 'center',
        padding: 32,
        backgroundColor: '#F5F5F5',
    },
    icon: {
        fontSize: 48,
        marginBottom: 16,
    },
    message: {
        fontSize: 15,
        color: '#616161',
        textAlign: 'center',
        lineHeight: 22,
        marginBottom: 20,
    },
    retryButton: {
        backgroundColor: '#1565C0',
        paddingHorizontal: 28,
        paddingVertical: 12,
        borderRadius: 8,
    },
    retryText: {
        color: '#FFFFFF',
        fontSize: 15,
        fontWeight: '600',
    },
});
