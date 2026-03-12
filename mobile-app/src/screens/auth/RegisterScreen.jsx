/**
 * Register Screen
 */
import React, { useState } from 'react';
import { View, Text, TextInput, TouchableOpacity, StyleSheet, Alert, ScrollView } from 'react-native';
import { api } from '../../services/api';

export default function RegisterScreen({ navigation }) {

    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');
    const [name, setName] = useState('');
    const [phone, setPhone] = useState('');
    const [role, setRole] = useState('customer');
    const [loading, setLoading] = useState(false);

    const handleRegister = async () => {

        if (!email || !password || !name || !phone) {
            Alert.alert('Error', 'Please fill in all fields');
            return;
        }

        setLoading(true);

        try {

            await api.register({
                email: email,
                password: password,
                name: name,
                phone: phone,
                role: role
            });

            Alert.alert(
                'Success',
                'Account created successfully. Please login.'
            );

            navigation.navigate('Login');

        } catch (error) {

            console.log(error);

            Alert.alert(
                'Registration Failed',
                error.response?.data?.detail || error.message
            );

        } finally {
            setLoading(false);
        }
    };

    return (

        <ScrollView style={styles.container}>

            <View style={styles.content}>

                <Text style={styles.title}>Create Account</Text>

                <TextInput
                    style={styles.input}
                    placeholder="Full Name"
                    value={name}
                    onChangeText={setName}
                />

                <TextInput
                    style={styles.input}
                    placeholder="Email"
                    value={email}
                    onChangeText={setEmail}
                    keyboardType="email-address"
                    autoCapitalize="none"
                />

                <TextInput
                    style={styles.input}
                    placeholder="Phone"
                    value={phone}
                    onChangeText={setPhone}
                    keyboardType="phone-pad"
                />

                <TextInput
                    style={styles.input}
                    placeholder="Password"
                    value={password}
                    onChangeText={setPassword}
                    secureTextEntry
                />

                <View style={styles.roleContainer}>

                    <TouchableOpacity
                        style={[styles.roleButton, role === 'customer' && styles.roleButtonActive]}
                        onPress={() => setRole('customer')}
                    >
                        <Text style={role === 'customer' ? styles.roleTextActive : styles.roleText}>
                            Customer
                        </Text>
                    </TouchableOpacity>

                    <TouchableOpacity
                        style={[styles.roleButton, role === 'delivery_person' && styles.roleButtonActive]}
                        onPress={() => setRole('delivery_person')}
                    >
                        <Text style={role === 'delivery_person' ? styles.roleTextActive : styles.roleText}>
                            Delivery Person
                        </Text>
                    </TouchableOpacity>

                </View>

                <TouchableOpacity
                    style={styles.button}
                    onPress={handleRegister}
                    disabled={loading}
                >

                    <Text style={styles.buttonText}>
                        {loading ? 'Creating Account...' : 'Register'}
                    </Text>

                </TouchableOpacity>

            </View>

        </ScrollView>

    );
}

const styles = StyleSheet.create({

    container: {
        flex: 1,
        backgroundColor: '#f5f5f5'
    },

    content: {
        padding: 20
    },

    title: {
        fontSize: 28,
        fontWeight: 'bold',
        marginBottom: 30,
        textAlign: 'center',
        color: '#333'
    },

    input: {
        backgroundColor: 'white',
        padding: 15,
        borderRadius: 8,
        marginBottom: 15,
        fontSize: 16,
        borderWidth: 1,
        borderColor: '#ddd'
    },

    roleContainer: {
        flexDirection: 'row',
        marginBottom: 20,
        gap: 10
    },

    roleButton: {
        flex: 1,
        padding: 15,
        borderRadius: 8,
        borderWidth: 2,
        borderColor: '#ddd',
        backgroundColor: 'white'
    },

    roleButtonActive: {
        borderColor: '#2196F3',
        backgroundColor: '#E3F2FD'
    },

    roleText: {
        textAlign: 'center',
        fontSize: 16,
        color: '#666'
    },

    roleTextActive: {
        textAlign: 'center',
        fontSize: 16,
        color: '#2196F3',
        fontWeight: 'bold'
    },

    button: {
        backgroundColor: '#2196F3',
        padding: 15,
        borderRadius: 8,
        marginTop: 10
    },

    buttonText: {
        color: 'white',
        textAlign: 'center',
        fontSize: 18,
        fontWeight: 'bold'
    }

});