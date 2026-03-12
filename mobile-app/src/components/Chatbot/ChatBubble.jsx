/**
 * ChatBubble Component
 * Renders individual chat messages styled by sender
 */
import React from 'react';
import { View, Text, StyleSheet } from 'react-native';

export default function ChatBubble({ message }) {
    const isUser = message.sender === 'user';

    return (
        <View style={[styles.wrapper, isUser ? styles.wrapperUser : styles.wrapperBot]}>
            {!isUser && (
                <View style={styles.avatar}>
                    <Text style={styles.avatarText}>🤖</Text>
                </View>
            )}
            <View style={[styles.bubble, isUser ? styles.bubbleUser : styles.bubbleBot]}>
                <Text style={[styles.text, isUser ? styles.textUser : styles.textBot]}>
                    {message.text}
                </Text>
                <Text style={[styles.time, isUser ? styles.timeUser : styles.timeBot]}>
                    {message.time}
                </Text>
            </View>
        </View>
    );
}

const styles = StyleSheet.create({
    wrapper: {
        flexDirection: 'row',
        marginVertical: 5,
        marginHorizontal: 12,
        alignItems: 'flex-end',
    },
    wrapperUser: {
        justifyContent: 'flex-end',
    },
    wrapperBot: {
        justifyContent: 'flex-start',
    },
    avatar: {
        width: 34,
        height: 34,
        borderRadius: 17,
        backgroundColor: '#E8F5E9',
        justifyContent: 'center',
        alignItems: 'center',
        marginRight: 8,
    },
    avatarText: {
        fontSize: 18,
    },
    bubble: {
        maxWidth: '75%',
        borderRadius: 18,
        paddingHorizontal: 14,
        paddingVertical: 10,
        elevation: 1,
        shadowColor: '#000',
        shadowOpacity: 0.06,
        shadowRadius: 4,
        shadowOffset: { width: 0, height: 2 },
    },
    bubbleUser: {
        backgroundColor: '#1565C0',
        borderBottomRightRadius: 4,
    },
    bubbleBot: {
        backgroundColor: '#FFFFFF',
        borderBottomLeftRadius: 4,
        borderWidth: 1,
        borderColor: '#E0E0E0',
    },
    text: {
        fontSize: 15,
        lineHeight: 21,
    },
    textUser: {
        color: '#FFFFFF',
    },
    textBot: {
        color: '#212121',
    },
    time: {
        fontSize: 11,
        marginTop: 4,
    },
    timeUser: {
        color: 'rgba(255,255,255,0.65)',
        textAlign: 'right',
    },
    timeBot: {
        color: '#9E9E9E',
    },
});
