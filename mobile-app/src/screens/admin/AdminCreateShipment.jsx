import React, { useState } from "react";
import { View, Text, TextInput, TouchableOpacity, ScrollView, StyleSheet, Alert, Image } from "react-native";
import * as ImagePicker from 'expo-image-picker';
import { api } from "../../services/api";

export default function AdminCreateShipment({ navigation }) {
    const [productName, setProductName] = useState("");
    const [description, setDescription] = useState("");
    const [weight, setWeight] = useState("");
    const [customerEmail, setCustomerEmail] = useState("");
    const [address, setAddress] = useState("");
    const [productImage, setProductImage] = useState(null);
    const [loading, setLoading] = useState(false);

    const pickImage = async () => {
        let result = await ImagePicker.launchImageLibraryAsync({
            mediaTypes: ImagePicker.MediaTypeOptions.Images, // Correct property for expo-image-picker
            allowsEditing: true,
            aspect: [4, 3],
            quality: 0.5,
            base64: true,
        });

        if (!result.canceled && result.assets && result.assets.length > 0) {
            setProductImage(result.assets[0]);
        }
    };

    const handleCreateShipment = async () => {
        if (!productName || !customerEmail || !address) {
            Alert.alert("Error", "Product Name, Customer Email, and Address are required.");
            return;
        }
        
        const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        if (!emailRegex.test(customerEmail)) {
            Alert.alert("Error", "Please enter a valid email address.");
            return;
        }

        setLoading(true);
        try {
            await api.createAdminShipment({
                product_name: productName,
                product_description: description,
                product_weight: weight,
                customer_email: customerEmail,
                delivery_address: address,
                product_image_base64: productImage ? productImage.base64 : null
            });

            Alert.alert("Success", "Shipment Created Successfully\nQR Code Generated!", [
                {
                    text: "OK",
                    onPress: () => {
                        navigation.goBack(); // Go back to dashboard
                    }
                }
            ]);
        } catch (error) {
            console.error(error);
            Alert.alert("Error", error.response?.data?.detail || "Failed to create shipment.");
        } finally {
            setLoading(false);
        }
    };

    return (
        <ScrollView style={styles.container}>
            <View style={styles.card}>
                <Text style={styles.headerTitle}>Manually Create Shipment</Text>
                
                <View style={styles.inputGroup}>
                    <Text style={styles.label}>Product Name *</Text>
                    <TextInput 
                        style={styles.input} 
                        value={productName} 
                        onChangeText={setProductName}
                        placeholder="e.g. Laptop"
                    />
                </View>

                <View style={styles.inputGroup}>
                    <Text style={styles.label}>Description</Text>
                    <TextInput 
                        style={styles.input} 
                        value={description} 
                        onChangeText={setDescription}
                        placeholder="e.g. Dell Inspiron 15"
                    />
                </View>

                <View style={styles.inputGroup}>
                    <Text style={styles.label}>Weight</Text>
                    <TextInput 
                        style={styles.input} 
                        value={weight} 
                        onChangeText={setWeight}
                        placeholder="e.g. 2kg"
                    />
                </View>

                <View style={styles.inputGroup}>
                    <Text style={styles.label}>Customer Email *</Text>
                    <TextInput 
                        style={styles.input} 
                        value={customerEmail} 
                        onChangeText={setCustomerEmail}
                        placeholder="customer@example.com"
                        keyboardType="email-address"
                        autoCapitalize="none"
                    />
                    <Text style={styles.fieldHint}>⚠️ Customer must have an account in the app first</Text>
                </View>

                <View style={styles.inputGroup}>
                    <Text style={styles.label}>Delivery Address *</Text>
                    <TextInput 
                        style={[styles.input, styles.textArea]} 
                        value={address} 
                        onChangeText={setAddress}
                        placeholder="Full delivery address"
                        multiline
                        numberOfLines={3}
                    />
                </View>

                <View style={styles.imagePickerContainer}>
                    <Text style={styles.label}>Product Image (Optional)</Text>
                    {productImage && (
                        <Image source={{ uri: productImage.uri }} style={styles.imagePreview} />
                    )}
                    <TouchableOpacity style={styles.imageButton} onPress={pickImage}>
                        <Text style={styles.imageButtonText}>
                            {productImage ? "Change Image" : "📸 Select Product Image"}
                        </Text>
                    </TouchableOpacity>
                </View>

                <TouchableOpacity 
                    style={[styles.button, loading && styles.buttonDisabled]} 
                    onPress={handleCreateShipment}
                    disabled={loading}
                >
                    <Text style={styles.buttonText}>
                        {loading ? "Creating..." : "Save Shipment & Generate QR"}
                    </Text>
                </TouchableOpacity>
            </View>
        </ScrollView>
    );
}

const styles = StyleSheet.create({
    container: {
        flex: 1,
        backgroundColor: "#f5f5f5",
        padding: 20
    },
    card: {
        backgroundColor: "white",
        borderRadius: 12,
        padding: 20,
        shadowColor: "#000",
        shadowOffset: { width: 0, height: 2 },
        shadowOpacity: 0.1,
        shadowRadius: 4,
        elevation: 3,
        marginBottom: 40
    },
    headerTitle: {
        fontSize: 22,
        fontWeight: "bold",
        color: "#1565C0",
        marginBottom: 20,
        textAlign: "center"
    },
    inputGroup: {
        marginBottom: 15
    },
    label: {
        fontSize: 14,
        color: "#333",
        fontWeight: "bold",
        marginBottom: 5
    },
    fieldHint: {
        fontSize: 12,
        color: "#F57C00",
        marginTop: 4,
        fontStyle: "italic"
    },
    input: {
        borderWidth: 1,
        borderColor: "#ddd",
        borderRadius: 8,
        padding: 12,
        fontSize: 16,
        backgroundColor: "#fafafa"
    },
    textArea: {
        height: 80,
        textAlignVertical: "top"
    },
    imagePickerContainer: {
        marginBottom: 20,
        alignItems: "center"
    },
    imagePreview: {
        width: 150,
        height: 150,
        borderRadius: 12,
        marginBottom: 10,
        resizeMode: "cover"
    },
    imageButton: {
        backgroundColor: "#E3F2FD",
        padding: 10,
        borderRadius: 8,
        borderWidth: 1,
        borderColor: "#90CAF9",
        width: "100%"
    },
    imageButtonText: {
        color: "#1565C0",
        textAlign: "center",
        fontWeight: "bold"
    },
    button: {
        backgroundColor: "#4CAF50",
        padding: 15,
        borderRadius: 8,
        marginTop: 20
    },
    buttonDisabled: {
        backgroundColor: "#a5d6a7"
    },
    buttonText: {
        color: "white",
        textAlign: "center",
        fontWeight: "bold",
        fontSize: 16
    }
});
