/**
 * Authentication Context
 * Manages user authentication state across the app
 */
import React, { createContext, useState, useContext, useEffect } from 'react';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { auth } from '../services/firebase';
import {
    signInWithEmailAndPassword,
    createUserWithEmailAndPassword,
    signOut,
    onAuthStateChanged
} from 'firebase/auth';
import { api } from '../services/api';

const AuthContext = createContext();

export const useAuth = () => useContext(AuthContext);

export default function AuthProvider({ children }) {
    const [user, setUser] = useState(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        const unsubscribe = onAuthStateChanged(auth, async (firebaseUser) => {
            if (firebaseUser) {
                const token = await firebaseUser.getIdToken();
                await AsyncStorage.setItem('authToken', token);
                global.authToken = token; // Fallback for background tasks

                try {
                    // Fetch profile from backend to get `role` and other metadata
                    const profileRes = await api.getProfile();
                    setUser({ ...firebaseUser, ...profileRes.data });
                } catch (error) {
                    console.error('Failed to fetch user profile from backend', error);
                    setUser(firebaseUser); // Fallback to raw firebase if backend fails
                }
            } else {
                await AsyncStorage.removeItem('authToken');
                global.authToken = null;
                setUser(null);
            }
            setLoading(false);
        });

        return unsubscribe;
    }, []);

    const login = async (email, password) => {
        const userCredential = await signInWithEmailAndPassword(auth, email, password);
        const token = await userCredential.user.getIdToken();
        await AsyncStorage.setItem('authToken', token);
        global.authToken = token;

        try {
            const profileRes = await api.getProfile();
            setUser({ ...userCredential.user, ...profileRes.data });
        } catch (error) {
            setUser(userCredential.user);
        }

        return userCredential.user;
    };

    const register = async (email, password) => {
        const userCredential = await createUserWithEmailAndPassword(auth, email, password);
        const token = await userCredential.user.getIdToken();
        await AsyncStorage.setItem('authToken', token);
        global.authToken = token;
        return userCredential.user;
    };

    const logout = async () => {
        await signOut(auth);
        await AsyncStorage.removeItem('authToken');
        global.authToken = null;
    };

    const value = {
        user,
        loading,
        login,
        register,
        logout,
    };

    return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}
