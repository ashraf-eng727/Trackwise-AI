/**
 * ChatbotScreen
 * Session-based AI chat with full persistent message history (ChatGPT-style)
 */
import React, { useState, useRef, useEffect, useLayoutEffect } from 'react';
import {
    View, FlatList, StyleSheet, Text, SafeAreaView,
    ActivityIndicator, TouchableOpacity, Alert,
} from 'react-native';
import { useAuth } from '../../context/AuthContext';
import { api } from '../../services/api';
import ChatBubble from '../../components/Chatbot/ChatBubble';
import ChatInput from '../../components/Chatbot/ChatInput';

function formatTime(dateStr) {
    const d = dateStr ? new Date(dateStr) : new Date();
    return d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
}

export default function ChatbotScreen({ route, navigation }) {
    const { user } = useAuth();
    const sessionId = route?.params?.sessionId;
    const sessionTitle = route?.params?.title || 'Assistant';

    const [messages, setMessages] = useState([]);
    const [typing, setTyping] = useState(false);
    const [loadingHistory, setLoadingHistory] = useState(true);
    const listRef = useRef(null);

    // Show title + delete button in header
    useLayoutEffect(() => {
        navigation.setOptions({
            title: sessionTitle,
            headerRight: () => (
                <TouchableOpacity onPress={confirmDelete} style={{ marginRight: 12 }}>
                    <Text style={{ color: '#fff', fontSize: 22 }}>🗑</Text>
                </TouchableOpacity>
            ),
        });
    }, [navigation, sessionTitle]);

    useEffect(() => {
        loadHistory();
    }, [sessionId]);

    const confirmDelete = () => {
        Alert.alert('Delete Chat', 'Delete this entire conversation?', [
            { text: 'Cancel', style: 'cancel' },
            {
                text: 'Delete', style: 'destructive', onPress: async () => {
                    try {
                        await api.deleteChatSession(sessionId);
                        navigation.goBack();
                    } catch {
                        Alert.alert('Error', 'Failed to delete chat.');
                    }
                },
            },
        ]);
    };

    const loadHistory = async () => {
        if (!sessionId) { setLoadingHistory(false); return; }
        try {
            setLoadingHistory(true);
            const res = await api.getChatSession(sessionId);
            const rawMsgs = res.data?.messages || [];
            const formatted = rawMsgs.map((m, i) => ({
                id: m.timestamp || String(i),
                sender: m.role === 'user' ? 'user' : 'bot',
                text: m.message,
                time: formatTime(m.timestamp),
            }));
            if (formatted.length === 0) {
                formatted.unshift({
                    id: 'welcome',
                    sender: 'bot',
                    text: "👋 Hi! I'm your shipment assistant. Ask me to track a package, check your ETA, or get a status update. Just include your tracking ID (e.g. TRK123456).",
                    time: formatTime(null),
                });
            }
            setMessages(formatted);
        } catch (e) {
            console.error('Failed to load chat history:', e);
        } finally {
            setLoadingHistory(false);
        }
    };

    const scrollToBottom = () => {
        setTimeout(() => listRef.current?.scrollToEnd({ animated: true }), 100);
    };

    useEffect(() => { scrollToBottom(); }, [messages]);

    const handleSend = async (text) => {
        const userMsg = {
            id: Date.now().toString(),
            sender: 'user',
            text,
            time: formatTime(null),
        };
        setMessages(prev => [...prev, userMsg]);
        setTyping(true);

        try {
            const res = await api.sendChatMessage(sessionId, text);
            const botMsg = {
                id: (Date.now() + 1).toString(),
                sender: 'bot',
                text: res.data.ai_response,
                time: formatTime(null),
            };
            setMessages(prev => [...prev, botMsg]);
        } catch {
            setMessages(prev => [...prev, {
                id: (Date.now() + 1).toString(),
                sender: 'bot',
                text: "⚠️ Sorry, I couldn't connect. Please try again.",
                time: formatTime(null),
            }]);
        } finally {
            setTyping(false);
        }
    };

    return (
        <SafeAreaView style={styles.safeArea}>
            <View style={styles.container}>
                {loadingHistory ? (
                    <ActivityIndicator style={{ flex: 1 }} size="large" color="#1565C0" />
                ) : (
                    <FlatList
                        ref={listRef}
                        data={messages}
                        keyExtractor={item => item.id}
                        renderItem={({ item }) => <ChatBubble message={item} />}
                        contentContainerStyle={styles.messageList}
                        onContentSizeChange={scrollToBottom}
                    />
                )}

                {typing && (
                    <View style={styles.typingRow}>
                        <ActivityIndicator size="small" color="#1565C0" />
                        <Text style={styles.typingText}>Assistant is thinking...</Text>
                    </View>
                )}

                <ChatInput onSend={handleSend} disabled={typing || loadingHistory} />
            </View>
        </SafeAreaView>
    );
}

const styles = StyleSheet.create({
    safeArea: { flex: 1, backgroundColor: '#1565C0' },
    container: { flex: 1, backgroundColor: '#F5F5F5' },
    messageList: { paddingVertical: 12, flexGrow: 1 },
    typingRow: {
        flexDirection: 'row', alignItems: 'center',
        paddingHorizontal: 16, paddingBottom: 6, gap: 8,
    },
    typingText: { fontSize: 13, color: '#757575', fontStyle: 'italic' },
});
