/**
 * ChatSessionList
 * ChatGPT-style list of conversations with create / rename / delete support
 */
import React, { useState, useCallback } from 'react';
import {
    View, Text, FlatList, TouchableOpacity, StyleSheet,
    SafeAreaView, Alert, ActivityIndicator, TextInput,
} from 'react-native';
import { useFocusEffect } from '@react-navigation/native';
import { useAuth } from '../../context/AuthContext';
import { api } from '../../services/api';

export default function ChatSessionList({ navigation }) {
    const { user } = useAuth();
    const [sessions, setSessions] = useState([]);
    const [loading, setLoading] = useState(true);
    const [renaming, setRenaming] = useState(null);   // session_id being renamed
    const [newTitle, setNewTitle] = useState('');

    // Reload sessions every time screen comes into focus
    useFocusEffect(
        useCallback(() => {
            loadSessions();
        }, [])
    );

    const loadSessions = async () => {
        try {
            setLoading(true);
            const res = await api.listChatSessions();
            setSessions(res.data || []);
        } catch (e) {
            console.error('Failed to load sessions:', e);
        } finally {
            setLoading(false);
        }
    };

    const createNewChat = async () => {
        try {
            const res = await api.createChatSession('New Chat');
            navigation.navigate('Chatbot', { sessionId: res.data.session_id, title: 'New Chat' });
        } catch (e) {
            Alert.alert('Error', 'Failed to create chat session.');
        }
    };

    const openSession = (session) => {
        navigation.navigate('Chatbot', { sessionId: session.session_id, title: session.title });
    };

    const confirmDelete = (session) => {
        Alert.alert('Delete Chat', `Delete "${session.title}"?`, [
            { text: 'Cancel', style: 'cancel' },
            {
                text: 'Delete', style: 'destructive', onPress: async () => {
                    try {
                        await api.deleteChatSession(session.session_id);
                        setSessions(prev => prev.filter(s => s.session_id !== session.session_id));
                    } catch {
                        Alert.alert('Error', 'Failed to delete session.');
                    }
                }
            },
        ]);
    };

    const startRename = (session) => {
        setRenaming(session.session_id);
        setNewTitle(session.title);
    };

    const submitRename = async () => {
        if (!newTitle.trim()) return;
        try {
            await api.renameChatSession(renaming, newTitle.trim());
            setSessions(prev =>
                prev.map(s => s.session_id === renaming ? { ...s, title: newTitle.trim() } : s)
            );
        } catch {
            Alert.alert('Error', 'Failed to rename session.');
        } finally {
            setRenaming(null);
            setNewTitle('');
        }
    };

    const renderSession = ({ item }) => (
        <TouchableOpacity
            style={styles.sessionItem}
            onPress={() => openSession(item)}
            onLongPress={() =>
                Alert.alert(item.title, 'Choose action', [
                    { text: 'Open', onPress: () => openSession(item) },
                    { text: 'Rename', onPress: () => startRename(item) },
                    { text: 'Delete', style: 'destructive', onPress: () => confirmDelete(item) },
                    { text: 'Cancel', style: 'cancel' },
                ])
            }
        >
            <View style={styles.sessionIcon}>
                <Text style={styles.sessionIconText}>💬</Text>
            </View>
            <View style={styles.sessionInfo}>
                {renaming === item.session_id ? (
                    <TextInput
                        style={styles.renameInput}
                        value={newTitle}
                        onChangeText={setNewTitle}
                        onSubmitEditing={submitRename}
                        onBlur={submitRename}
                        autoFocus
                    />
                ) : (
                    <>
                        <Text style={styles.sessionTitle} numberOfLines={1}>{item.title}</Text>
                        <Text style={styles.sessionDate}>
                            {item.updated_at ? new Date(item.updated_at).toLocaleDateString() : ''}
                        </Text>
                    </>
                )}
            </View>
            <Text style={styles.chevron}>›</Text>
        </TouchableOpacity>
    );

    return (
        <SafeAreaView style={styles.safe}>
            {/* Header */}
            <View style={styles.header}>
                <Text style={styles.headerTitle}>🤖 AI Assistant</Text>
                <TouchableOpacity style={styles.newBtn} onPress={createNewChat}>
                    <Text style={styles.newBtnText}>+ New Chat</Text>
                </TouchableOpacity>
            </View>

            {loading ? (
                <ActivityIndicator style={{ marginTop: 40 }} size="large" color="#1565C0" />
            ) : sessions.length === 0 ? (
                <View style={styles.empty}>
                    <Text style={styles.emptyIcon}>💬</Text>
                    <Text style={styles.emptyTitle}>No conversations yet</Text>
                    <Text style={styles.emptyHint}>Tap "+ New Chat" to ask about your shipments</Text>
                    <TouchableOpacity style={styles.startBtn} onPress={createNewChat}>
                        <Text style={styles.startBtnText}>Start a Conversation</Text>
                    </TouchableOpacity>
                </View>
            ) : (
                <FlatList
                    data={sessions}
                    keyExtractor={item => item.session_id}
                    renderItem={renderSession}
                    contentContainerStyle={{ paddingBottom: 20 }}
                />
            )}
        </SafeAreaView>
    );
}

const styles = StyleSheet.create({
    safe: { flex: 1, backgroundColor: '#F5F5F5' },
    header: {
        backgroundColor: '#1565C0',
        flexDirection: 'row',
        alignItems: 'center',
        justifyContent: 'space-between',
        paddingHorizontal: 16,
        paddingVertical: 14,
    },
    headerTitle: { color: '#fff', fontSize: 18, fontWeight: '700' },
    newBtn: {
        backgroundColor: 'rgba(255,255,255,0.2)',
        paddingHorizontal: 14,
        paddingVertical: 6,
        borderRadius: 20,
        borderWidth: 1,
        borderColor: 'rgba(255,255,255,0.5)',
    },
    newBtnText: { color: '#fff', fontWeight: '600', fontSize: 14 },

    sessionItem: {
        flexDirection: 'row',
        alignItems: 'center',
        backgroundColor: '#FFFFFF',
        marginHorizontal: 12,
        marginTop: 10,
        borderRadius: 12,
        padding: 14,
        elevation: 1,
        shadowColor: '#000',
        shadowOpacity: 0.05,
        shadowRadius: 4,
        shadowOffset: { width: 0, height: 1 },
    },
    sessionIcon: {
        width: 40, height: 40, borderRadius: 20,
        backgroundColor: '#E3F2FD',
        justifyContent: 'center', alignItems: 'center',
        marginRight: 12,
    },
    sessionIconText: { fontSize: 20 },
    sessionInfo: { flex: 1 },
    sessionTitle: { fontSize: 15, fontWeight: '600', color: '#212121' },
    sessionDate: { fontSize: 12, color: '#9E9E9E', marginTop: 2 },
    chevron: { fontSize: 22, color: '#BDBDBD' },
    renameInput: {
        borderBottomWidth: 1,
        borderColor: '#1565C0',
        fontSize: 15,
        color: '#212121',
        paddingVertical: 2,
    },

    empty: { flex: 1, justifyContent: 'center', alignItems: 'center', padding: 40 },
    emptyIcon: { fontSize: 60, marginBottom: 16 },
    emptyTitle: { fontSize: 20, fontWeight: '700', color: '#212121', marginBottom: 8 },
    emptyHint: { fontSize: 14, color: '#757575', textAlign: 'center', marginBottom: 24 },
    startBtn: {
        backgroundColor: '#1565C0',
        paddingHorizontal: 30, paddingVertical: 12,
        borderRadius: 24,
    },
    startBtnText: { color: '#fff', fontWeight: '700', fontSize: 15 },
});
