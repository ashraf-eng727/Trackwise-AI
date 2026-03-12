/**
 * ChatInput Component
 * Text input bar with send button for the chatbot screen
 */
import React, { useState } from 'react';
import {
    View,
    TextInput,
    TouchableOpacity,
    Text,
    StyleSheet,
    KeyboardAvoidingView,
    Platform,
} from 'react-native';

export default function ChatInput({ onSend, disabled }) {
    const [text, setText] = useState('');

    const handleSend = () => {
        const trimmed = text.trim();
        if (!trimmed || disabled) return;
        onSend(trimmed);
        setText('');
    };

    return (
        <KeyboardAvoidingView
            behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
        >
            <View style={styles.container}>
                <TextInput
                    style={styles.input}
                    value={text}
                    onChangeText={setText}
                    placeholder="Ask about your shipment..."
                    placeholderTextColor="#9E9E9E"
                    multiline
                    maxLength={500}
                    returnKeyType="default"
                    editable={!disabled}
                />
                <TouchableOpacity
                    style={[styles.sendButton, (!text.trim() || disabled) && styles.sendButtonDisabled]}
                    onPress={handleSend}
                    disabled={!text.trim() || disabled}
                    activeOpacity={0.7}
                >
                    <Text style={styles.sendIcon}>➤</Text>
                </TouchableOpacity>
            </View>
        </KeyboardAvoidingView>
    );
}

const styles = StyleSheet.create({
    container: {
        flexDirection: 'row',
        alignItems: 'flex-end',
        paddingHorizontal: 12,
        paddingVertical: 10,
        backgroundColor: '#FFFFFF',
        borderTopWidth: 1,
        borderTopColor: '#E0E0E0',
    },
    input: {
        flex: 1,
        backgroundColor: '#F5F5F5',
        borderRadius: 22,
        paddingHorizontal: 16,
        paddingVertical: 10,
        fontSize: 15,
        color: '#212121',
        maxHeight: 120,
        marginRight: 8,
    },
    sendButton: {
        width: 44,
        height: 44,
        borderRadius: 22,
        backgroundColor: '#1565C0',
        justifyContent: 'center',
        alignItems: 'center',
    },
    sendButtonDisabled: {
        backgroundColor: '#BDBDBD',
    },
    sendIcon: {
        color: '#FFFFFF',
        fontSize: 18,
        marginLeft: 2,
    },
});
