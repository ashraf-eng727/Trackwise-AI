import React, { forwardRef } from "react";
import { WebView } from "react-native-webview";

const LeafletMap = forwardRef(({ originLat, originLng, destLat, destLng, driverLatitude, driverLongitude }, ref) => {
    
    // Build markers dynamically based on what coordinates are provided
    let markersScript = `
        var driverMarker = null;
        var scooterIcon = L.icon({
            iconUrl: 'https://cdn-icons-png.flaticon.com/512/2972/2972185.png',
            iconSize: [40, 40],
            iconAnchor: [20, 20]
        });
    `;
    
    if (originLat && originLng) {
        markersScript += `
            L.marker([${originLat}, ${originLng}], {
                icon: L.icon({
                    iconUrl: 'https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-2x-green.png',
                    shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/0.7.7/images/marker-shadow.png',
                    iconSize: [25, 41],
                    iconAnchor: [12, 41],
                    popupAnchor: [1, -34],
                    shadowSize: [41, 41]
                })
            }).addTo(map).bindPopup("Warehouse / Hub").openPopup();
        `;
    }
    
    if (destLat && destLng) {
        markersScript += `
            L.marker([${destLat}, ${destLng}], {
                icon: L.icon({
                    iconUrl: 'https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-2x-red.png',
                    shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/0.7.7/images/marker-shadow.png',
                    iconSize: [25, 41],
                    iconAnchor: [12, 41],
                    popupAnchor: [1, -34],
                    shadowSize: [41, 41]
                })
            }).addTo(map).bindPopup("Customer Destination");
        `;
    }

    if (driverLatitude && driverLongitude) {
         markersScript += `
            driverMarker = L.marker([${driverLatitude}, ${driverLongitude}], {
                icon: scooterIcon,
                rotationAngle: 0,
                rotationOrigin: 'center center'
            }).addTo(map).bindPopup("Driver GPS");
        `;
    }

    // Add Leaflet routing machine if we have origin and dest
    if (originLat && originLng && destLat && destLng) {
        markersScript += `
            L.Routing.control({
                waypoints: [
                    L.latLng(${originLat}, ${originLng}),
                    L.latLng(${destLat}, ${destLng})
                ],
                routeWhileDragging: false,
                addWaypoints: false,
                showAlternatives: false,
                fitSelectedRoutes: true,
                show: false,
                createMarker: function() { return null; } // We draw our own origin/dest markers above
            }).addTo(map);
        `;
    }

    markersScript += `
        // Calculate bearing direction angle in degrees
        function getBearing(startLat, startLng, destLat, destLng) {
            const startLatRad = startLat * Math.PI / 180;
            const startLngRad = startLng * Math.PI / 180;
            const destLatRad = destLat * Math.PI / 180;
            const destLngRad = destLng * Math.PI / 180;

            const y = Math.sin(destLngRad - startLngRad) * Math.cos(destLatRad);
            const x = Math.cos(startLatRad) * Math.sin(destLatRad) -
                    Math.sin(startLatRad) * Math.cos(destLatRad) * Math.cos(destLngRad - startLngRad);
            let brng = Math.atan2(y, x);
            brng = brng * 180 / Math.PI;
            return (brng + 360) % 360;
        }

        window.animateScooter = function(newLat, newLng) {
            if (!driverMarker) {
                driverMarker = L.marker([newLat, newLng], {
                    icon: scooterIcon,
                    rotationAngle: 0,
                    rotationOrigin: 'center center'
                }).addTo(map).bindPopup("Driver GPS");
                map.panTo([newLat, newLng], { animate: true });
                return;
            }

            const start = driverMarker.getLatLng();
            const angle = getBearing(start.lat, start.lng, newLat, newLng);
            
            // Only rotate if driver actually moved
            if (start.lat !== newLat || start.lng !== newLng) {
                driverMarker.setRotationAngle(angle);
            }

            const frames = 40;
            let i = 0;

            const latStep = (newLat - start.lat) / frames;
            const lngStep = (newLng - start.lng) / frames;

            const animation = setInterval(() => {
                i++;
                const lat = start.lat + latStep * i;
                const lng = start.lng + lngStep * i;
                driverMarker.setLatLng([lat, lng]);
                map.panTo([lat, lng], { animate: false }); // Pan map with scooter

                if (i >= frames) {
                    clearInterval(animation);
                }
            }, 50);
        }
        
        // Mapping animateMarker to animateScooter to safely bridge references
        window.animateMarker = window.animateScooter;
    `;
    
    // Determine center
    const centerLat = driverLatitude || originLat || destLat || 0;
    const centerLng = driverLongitude || originLng || destLng || 0;

    const html = `
    <!DOCTYPE html>
    <html>
    <head>
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
    <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"/>
    <link rel="stylesheet" href="https://unpkg.com/leaflet-routing-machine@latest/dist/leaflet-routing-machine.css" />
    <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
    <script src="https://unpkg.com/leaflet-rotatedmarker@0.2.0/leaflet.rotatedMarker.js"></script>
    <script src="https://unpkg.com/leaflet-routing-machine@latest/dist/leaflet-routing-machine.js"></script>

    <style>
    body { margin:0; padding:0; }
    #map { height:100vh; width:100vw; }
    /* Hide routing text instructions container */
    .leaflet-routing-container { display: none !important; }
    </style>
    </head>

    <body>
    <div id="map"></div>

    <script>
    var map = L.map('map').setView([${centerLat}, ${centerLng}], 13);

    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '&copy; OpenStreetMap'
    }).addTo(map);

    ${markersScript}

    </script>
    </body>
    </html>
    `;

    return (
      <WebView
        ref={ref}
        originWhitelist={['*']}
        source={{ html }}
        style={{ flex: 1 }}
        scrollEnabled={false}
      />
    );
});

export default LeafletMap;
