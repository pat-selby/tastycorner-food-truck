// Delivery Dashboard JavaScript
const API_BASE_URL = '/api/route-optimizer';
const BACKEND_DIRECT_URL = 'http://localhost:5000/api/optimize';
const LOCATION_UPDATE_URL = '/api/driver/location';

let map;
let startMarker;
let stopMarkers = [];
let routePolylines = [];
let driverLocationMarker;
let startLocation = null;
let stops = [];
let optimizedRoute = null;
let isTracking = false;
let trackingWatchId = null;
let currentOrderIds = [];

// Initialize map
function initMap() {
    map = L.map('deliveryMap').setView([40.7128, -74.0060], 13);
    
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '© OpenStreetMap contributors',
        maxZoom: 19
    }).addTo(map);
}

// Geocode address
async function geocodeAddress(address) {
    try {
        let response = await fetch(`${API_BASE_URL}/geocode`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ address })
        });
        
        if (!response.ok && response.status === 503) {
            response = await fetch(`${BACKEND_DIRECT_URL}/geocode`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ address })
            });
        }
        
        if (!response.ok) {
            throw new Error('Geocoding failed');
        }
        
        const data = await response.json();
        return data;
    } catch (error) {
        console.error('Geocoding error:', error);
        throw error;
    }
}

// Optimize route
async function optimizeRoute() {
    if (!startLocation || stops.length === 0) {
        alert('Please set a start location and add at least one stop');
        return;
    }
    
    const optimizeBtn = document.getElementById('optimizeRouteBtn');
    optimizeBtn.disabled = true;
    optimizeBtn.innerHTML = '<span class="material-symbols-outlined">hourglass_empty</span> Optimizing...';
    
    try {
        let response = await fetch(API_BASE_URL, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                stops: stops,
                startLocation: startLocation,
                options: { includeInstructions: true }
            })
        });
        
        if (!response.ok && response.status === 503) {
            response = await fetch(BACKEND_DIRECT_URL, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    stops: stops,
                    startLocation: startLocation,
                    options: { includeInstructions: true }
                })
            });
        }
        
        if (!response.ok) {
            const errorData = await response.json().catch(() => ({}));
            throw new Error(errorData.message || 'Failed to optimize route');
        }
        
        const result = await response.json();
        optimizedRoute = result;
        displayOptimizedRoute(result);
        displayRouteStats(result);
        updateNextStopBanner();
        
        document.getElementById('clearRouteBtn').style.display = 'block';
        document.getElementById('optimizeRouteBtn').style.display = 'none';
        document.getElementById('toggleTrackingBtn').style.display = 'block';
        document.getElementById('startDeliveryBtn').style.display = 'none';
        document.getElementById('activeDeliverySection').style.display = 'block';
        
    } catch (error) {
        console.error('Optimization error:', error);
        alert('Failed to optimize route. Make sure the route optimization server is running on port 5000.');
    } finally {
        optimizeBtn.disabled = false;
        optimizeBtn.innerHTML = '<span class="material-symbols-outlined">route</span> Optimize Route';
    }
}

// Display optimized route on map
function displayOptimizedRoute(result) {
    routePolylines.forEach(line => map.removeLayer(line));
    routePolylines = [];
    
    if (!result.route || result.route.length === 0) return;
    
    const route = result.route;
    
    // Draw route lines
    for (let i = 0; i < route.length - 1; i++) {
        const current = route[i];
        const next = route[i + 1];
        
        if (current.lat && current.lng && next.lat && next.lng) {
            const polyline = L.polyline(
                [[current.lat, current.lng], [next.lat, next.lng]],
                { color: '#FF8C00', weight: 4, opacity: 0.7 }
            ).addTo(map);
            routePolylines.push(polyline);
        }
    }
    
    // Fit map to show all markers
    const bounds = [];
    if (startLocation) bounds.push([startLocation.lat, startLocation.lng]);
    stops.forEach(stop => bounds.push([stop.lat, stop.lng]));
    if (bounds.length > 0) {
        map.fitBounds(bounds, { padding: [50, 50] });
    }
}

// Display route statistics
function displayRouteStats(result) {
    const stats = result.statistics || {};
    
    document.getElementById('totalDistance').textContent = `${(stats.totalDistance || 0).toFixed(2)} km`;
    document.getElementById('estimatedTime').textContent = `${(stats.totalTime || 0).toFixed(0)} min`;
    document.getElementById('stopsRemaining').textContent = stops.length;
    document.getElementById('optimizationMethod').textContent = result.method || 'Nearest Neighbor';
}

// Update next stop banner
function updateNextStopBanner() {
    if (!optimizedRoute || !optimizedRoute.route || optimizedRoute.route.length === 0) {
        return;
    }
    
    const nextStop = optimizedRoute.route.find(stop => stop.type !== 'start');
    if (nextStop) {
        document.getElementById('nextStopBanner').style.display = 'block';
        document.getElementById('nextStopAddress').textContent = nextStop.name || nextStop.address || 'Next stop';
        
        if (nextStop.distanceFromPrevious) {
            document.getElementById('nextStopDistance').textContent = `${nextStop.distanceFromPrevious.toFixed(2)} km away`;
        }
    }
}

// Add stop
async function addStop(address, name, priority, urgent) {
    try {
        const geocodeResult = await geocodeAddress(address);
        
        if (!geocodeResult.lat || !geocodeResult.lng) {
            alert('Could not find location for that address');
            return;
        }
        
        const stop = {
            id: Date.now().toString(),
            name: name || address,
            address: address,
            lat: geocodeResult.lat,
            lng: geocodeResult.lng,
            priority: parseInt(priority) || 3,
            urgent: urgent || false
        };
        
        stops.push(stop);
        updateStopsList();
        addStopMarker(stop);
        
        return stop;
    } catch (error) {
        console.error('Add stop error:', error);
        alert('Failed to add stop');
    }
}

// Add stop marker to map
function addStopMarker(stop) {
    const marker = L.marker([stop.lat, stop.lng], {
        icon: L.divIcon({
            className: 'custom-marker',
            html: `<div style="background: ${stop.urgent ? '#ea4335' : '#1e3a8a'}; color: white; width: 30px; height: 30px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-weight: bold; box-shadow: 0 2px 8px rgba(0,0,0,0.3);">${stops.length}</div>`,
            iconSize: [30, 30],
            iconAnchor: [15, 15]
        })
    }).addTo(map);
    
    marker.bindPopup(`<strong>${stop.name}</strong><br>${stop.address}`);
    stopMarkers.push(marker);
}

// Update stops list in sidebar
function updateStopsList() {
    const stopsList = document.getElementById('stopsList');
    const count = document.getElementById('stopsCount');
    
    count.textContent = stops.length;
    
    stopsList.innerHTML = stops.map((stop, index) => `
        <div class="stop-item ${stop.urgent ? 'urgent' : ''}">
            <div class="stop-item-header">
                <span class="stop-item-title">Stop #${index + 1}: ${stop.name}</span>
                <div class="stop-item-actions">
                    <button class="btn btn-sm btn-secondary remove-stop-btn" data-stop-id="${stop.id}">
                        <span class="material-symbols-outlined">delete</span>
                    </button>
                </div>
            </div>
            <div class="stop-item-body">
                <div>${stop.address}</div>
                <div>Priority: ${stop.priority === 1 ? 'High' : stop.priority === 2 ? 'Medium' : 'Low'}</div>
                ${stop.urgent ? '<div style="color: #ea4335; font-weight: 600;">⚠️ Urgent</div>' : ''}
            </div>
        </div>
    `).join('');
    
    // Add event listeners for remove buttons
    document.querySelectorAll('.remove-stop-btn').forEach(btn => {
        btn.addEventListener('click', function() {
            const stopId = this.getAttribute('data-stop-id');
            removeStop(stopId);
        });
    });
}

// Remove stop
function removeStop(stopId) {
    const index = stops.findIndex(s => s.id === stopId);
    if (index !== -1) {
        stops.splice(index, 1);
        if (stopMarkers[index]) {
            map.removeLayer(stopMarkers[index]);
            stopMarkers.splice(index, 1);
        }
        updateStopsList();
    }
}

// Set start location
async function setStartLocation(address) {
    try {
        const geocodeResult = await geocodeAddress(address);
        
        if (!geocodeResult.lat || !geocodeResult.lng) {
            alert('Could not find location for that address');
            return;
        }
        
        startLocation = {
            lat: geocodeResult.lat,
            lng: geocodeResult.lng,
            name: geocodeResult.address || address
        };
        
        if (startMarker) {
            map.removeLayer(startMarker);
        }
        
        startMarker = L.marker([startLocation.lat, startLocation.lng], {
            icon: L.divIcon({
                className: 'custom-marker',
                html: '<div style="background: #FF8C00; color: white; width: 40px; height: 40px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 24px; box-shadow: 0 2px 8px rgba(0,0,0,0.3);">🚚</div>',
                iconSize: [40, 40],
                iconAnchor: [20, 20]
            })
        }).addTo(map);
        
        startMarker.bindPopup(`<strong>Start Location</strong><br>${startLocation.name}`);
        
        document.getElementById('startLocationInfo').textContent = startLocation.name;
        
        if (stops.length > 0) {
            document.getElementById('optimizeRouteBtn').style.display = 'block';
        }
    } catch (error) {
        console.error('Set start location error:', error);
        alert('Failed to set start location');
    }
}

// Use current location
function useCurrentLocation() {
    if (navigator.geolocation) {
        navigator.geolocation.getCurrentPosition(
            async (position) => {
                const lat = position.coords.latitude;
                const lng = position.coords.longitude;
                
                try {
                    const response = await fetch(`${API_BASE_URL}/geocode/reverse`, {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ lat, lng })
                    });
                    
                    if (!response.ok && response.status === 503) {
                        response = await fetch(`${BACKEND_DIRECT_URL}/geocode/reverse`, {
                            method: 'POST',
                            headers: { 'Content-Type': 'application/json' },
                            body: JSON.stringify({ lat, lng })
                        });
                    }
                    
                    if (response.ok) {
                        const data = await response.json();
                        await setStartLocation(data.address || `${lat}, ${lng}`);
                    } else {
                        await setStartLocation(`${lat}, ${lng}`);
                    }
                } catch (error) {
                    await setStartLocation(`${lat}, ${lng}`);
                }
            },
            (error) => {
                alert('Could not get your location. Please enter an address manually.');
            }
        );
    } else {
        alert('Geolocation is not supported by your browser.');
    }
}

// Start location tracking
function startLocationTracking() {
    if (!navigator.geolocation) {
        alert('Geolocation is not supported by your browser.');
        return;
    }
    
    isTracking = true;
    document.getElementById('toggleTrackingBtn').innerHTML = '<span class="material-symbols-outlined">location_off</span> Stop Tracking';
    document.getElementById('navigationInstructions').style.display = 'block';
    
    trackingWatchId = navigator.geolocation.watchPosition(
        (position) => {
            const lat = position.coords.latitude;
            const lng = position.coords.longitude;
            
            // Update driver location marker
            if (driverLocationMarker) {
                driverLocationMarker.setLatLng([lat, lng]);
            } else {
                driverLocationMarker = L.marker([lat, lng], {
                    icon: L.divIcon({
                        className: 'custom-marker',
                        html: '<div style="background: #4285f4; color: white; width: 40px; height: 40px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 20px; box-shadow: 0 2px 8px rgba(0,0,0,0.3); animation: pulse 2s infinite;">📍</div>',
                        iconSize: [40, 40],
                        iconAnchor: [20, 20]
                    })
                }).addTo(map);
            }
            
            // Update location for all active orders
            currentOrderIds.forEach(orderId => {
                updateDriverLocationForOrder(orderId, lat, lng);
            });
            
            // Update navigation instructions
            updateNavigationInstructions(lat, lng);
        },
        (error) => {
            console.error('Geolocation error:', error);
        },
        {
            enableHighAccuracy: true,
            timeout: 5000,
            maximumAge: 0
        }
    );
}

// Stop location tracking
function stopLocationTracking() {
    isTracking = false;
    if (trackingWatchId) {
        navigator.geolocation.clearWatch(trackingWatchId);
        trackingWatchId = null;
    }
    document.getElementById('toggleTrackingBtn').innerHTML = '<span class="material-symbols-outlined">location_on</span> Start Tracking';
    document.getElementById('navigationInstructions').style.display = 'none';
}

// Update driver location for an order
async function updateDriverLocationForOrder(orderId, lat, lng) {
    try {
        await fetch(LOCATION_UPDATE_URL, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                order_id: orderId,
                lat: lat,
                lng: lng
            })
        });
    } catch (error) {
        console.error('Failed to update driver location:', error);
    }
}

// Update navigation instructions
function updateNavigationInstructions(lat, lng) {
    if (!optimizedRoute || !optimizedRoute.route) return;
    
    // Find next stop
    const nextStop = optimizedRoute.route.find(stop => stop.type !== 'start');
    if (!nextStop) return;
    
    // Calculate distance to next stop
    const distance = calculateDistance(lat, lng, nextStop.lat, nextStop.lng);
    
    document.getElementById('navDistance').textContent = `${distance.toFixed(2)} km`;
    document.getElementById('navInstruction').textContent = `Head to ${nextStop.name || 'next stop'}`;
}

// Calculate distance between two points
function calculateDistance(lat1, lon1, lat2, lon2) {
    const R = 6371; // Earth's radius in km
    const dLat = (lat2 - lat1) * Math.PI / 180;
    const dLon = (lon2 - lon1) * Math.PI / 180;
    const a = 
        Math.sin(dLat / 2) * Math.sin(dLat / 2) +
        Math.cos(lat1 * Math.PI / 180) * Math.cos(lat2 * Math.PI / 180) *
        Math.sin(dLon / 2) * Math.sin(dLon / 2);
    const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
    return R * c;
}

// Mark delivery as completed
async function markDeliveryCompleted(orderId) {
    try {
        const response = await fetch(`/api/driver/mark-delivered/${orderId}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' }
        });
        
        if (response.ok) {
            // Remove stop from route
            const stopIndex = stops.findIndex(s => s.orderId === orderId);
            if (stopIndex !== -1) {
                stops.splice(stopIndex, 1);
                if (stopMarkers[stopIndex]) {
                    map.removeLayer(stopMarkers[stopIndex]);
                    stopMarkers.splice(stopIndex, 1);
                }
                updateStopsList();
                
                // Remove from current order IDs
                const orderIndex = currentOrderIds.indexOf(orderId);
                if (orderIndex !== -1) {
                    currentOrderIds.splice(orderIndex, 1);
                }
                
                if (optimizedRoute) {
                    displayRouteStats(optimizedRoute);
                }
                
                // Update next stop banner
                updateNextStopBanner();
            }
            
            alert('Delivery marked as completed!');
        } else {
            throw new Error('Failed to update order status');
        }
    } catch (error) {
        console.error('Failed to mark delivery as completed:', error);
        alert('Failed to update delivery status');
    }
}

// Event Listeners
document.addEventListener('DOMContentLoaded', function() {
    initMap();
    
    // Start location
    document.getElementById('startAddress').addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            setStartLocation(this.value);
        }
    });
    
    document.getElementById('useCurrentLocationBtn').addEventListener('click', useCurrentLocation);
    
    // Optimize button
    document.getElementById('optimizeRouteBtn').addEventListener('click', optimizeRoute);
    
    // Toggle tracking
    document.getElementById('toggleTrackingBtn').addEventListener('click', function() {
        if (isTracking) {
            stopLocationTracking();
        } else {
            startLocationTracking();
        }
    });
    
    // Load orders as stops
    document.querySelectorAll('.add-order-btn').forEach(btn => {
        btn.addEventListener('click', async function() {
            if (this.disabled) return;
            
            const orderId = this.getAttribute('data-order-id');
            const address = this.getAttribute('data-address');
            const customerName = this.getAttribute('data-name');
            
            if (!address) {
                alert('No address available for this order');
                return;
            }
            
            const stop = await addStop(address, `Order #${orderId} - ${customerName}`, 2, false);
            if (stop) {
                stop.orderId = orderId;
                currentOrderIds.push(orderId);
            }
            
            // Disable button after adding
            this.disabled = true;
            this.textContent = 'Added';
            this.classList.remove('btn-primary');
            this.classList.add('btn-secondary');
            
            if (startLocation && stops.length > 0) {
                document.getElementById('optimizeRouteBtn').style.display = 'block';
            }
        });
    });
    
    // Mark delivered button
    document.getElementById('markDeliveredBtn').addEventListener('click', function() {
        if (currentOrderIds.length > 0) {
            markDeliveryCompleted(currentOrderIds[0]);
        }
    });
    
    // Clear route
    document.getElementById('clearRouteBtn').addEventListener('click', function() {
        routePolylines.forEach(line => map.removeLayer(line));
        routePolylines = [];
        optimizedRoute = null;
        this.style.display = 'none';
        document.getElementById('optimizeRouteBtn').style.display = 'none';
        document.getElementById('toggleTrackingBtn').style.display = 'none';
        document.getElementById('nextStopBanner').style.display = 'none';
        document.getElementById('navigationInstructions').style.display = 'none';
        document.getElementById('activeDeliverySection').style.display = 'none';
        
        if (isTracking) {
            stopLocationTracking();
        }
    });
});

// Add pulse animation
const style = document.createElement('style');
style.textContent = `
    @keyframes pulse {
        0%, 100% { transform: scale(1); opacity: 1; }
        50% { transform: scale(1.1); opacity: 0.8; }
    }
`;
document.head.appendChild(style);

