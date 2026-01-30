/**
 * TownCart API Helper Functions
 * Handles all API communication with the backend.
 */

const API_BASE_URL = '/api';

/**
 * Get the stored JWT token
 */
export function getToken() {
    return localStorage.getItem('towncart_token');
}

/**
 * Set the JWT token
 */
export function setToken(token) {
    localStorage.setItem('towncart_token', token);
}

/**
 * Remove the JWT token (logout)
 */
export function removeToken() {
    localStorage.removeItem('towncart_token');
    localStorage.removeItem('towncart_user');
}

/**
 * Get the current user from localStorage
 */
export function getCurrentUser() {
    const userStr = localStorage.getItem('towncart_user');
    return userStr ? JSON.parse(userStr) : null;
}

/**
 * Set the current user in localStorage
 */
export function setCurrentUser(user) {
    localStorage.setItem('towncart_user', JSON.stringify(user));
}

/**
 * Check if user is authenticated
 */
export function isAuthenticated() {
    return !!getToken();
}

/**
 * Make an API request
 */
async function apiRequest(endpoint, options = {}) {
    const url = `${API_BASE_URL}${endpoint}`;
    
    const headers = {
        ...options.headers
    };
    
    // Add auth token if available
    const token = getToken();
    if (token) {
        headers['Authorization'] = `Bearer ${token}`;
    }
    
    // Add content-type for JSON requests (not for FormData)
    if (!(options.body instanceof FormData)) {
        headers['Content-Type'] = 'application/json';
    }
    
    let response;
    try {
        response = await fetch(url, {
            ...options,
            headers
        });
    } catch (error) {
        // Network error or CORS issue
        throw new Error(`Network error: Unable to connect to the server. Please make sure the backend is running on http://localhost:5000`);
    }
    
    // Check if response is JSON
    const contentType = response.headers.get('content-type');
    if (!contentType || !contentType.includes('application/json')) {
        const text = await response.text();
        throw new Error(`Server returned non-JSON response. Status: ${response.status}. Please check if the backend API is running correctly.`);
    }
    
    const data = await response.json();
    
    if (!response.ok) {
        throw new Error(data.error || `API request failed with status ${response.status}`);
    }
    
    return data;
}

// ============ Auth API ============

export async function register(name, email, password, role) {
    const data = await apiRequest('/auth/register', {
        method: 'POST',
        body: JSON.stringify({ name, email, password, role })
    });
    
    setToken(data.access_token);
    setCurrentUser(data.user);
    
    return data;
}

export async function login(email, password) {
    const data = await apiRequest('/auth/login', {
        method: 'POST',
        body: JSON.stringify({ email, password })
    });
    
    setToken(data.access_token);
    setCurrentUser(data.user);
    
    return data;
}

export async function getMe() {
    return apiRequest('/auth/me');
}

export function logout() {
    removeToken();
    window.location.href = '/pages/login.html';
}

// ============ Shops API ============

export async function getDomains() {
    return apiRequest('/shops/domains');
}

export async function getShopsByDomain(domain) {
    return apiRequest(`/shops/domain/${encodeURIComponent(domain)}`);
}

export async function getShop(shopId) {
    return apiRequest(`/shops/${shopId}`);
}

export async function createShop(shopData) {
    return apiRequest('/shops', {
        method: 'POST',
        body: JSON.stringify(shopData)
    });
}

export async function updateShop(shopId, shopData) {
    return apiRequest(`/shops/${shopId}`, {
        method: 'PUT',
        body: JSON.stringify(shopData)
    });
}

export async function getMyShop() {
    return apiRequest('/shops/my-shop');
}

export async function followShop(shopId) {
    return apiRequest(`/shops/${shopId}/follow`, {
        method: 'POST'
    });
}

export async function unfollowShop(shopId) {
    return apiRequest(`/shops/${shopId}/follow`, {
        method: 'DELETE'
    });
}

export async function getFollowedShops() {
    return apiRequest('/shops/followed');
}

// ============ Products API ============

export async function getShopProducts(shopId) {
    return apiRequest(`/products/shop/${shopId}`);
}

export async function getProduct(productId) {
    return apiRequest(`/products/${productId}`);
}

export async function createProduct(formData) {
    return apiRequest('/products', {
        method: 'POST',
        body: formData,
        headers: {} // Let browser set content-type for FormData
    });
}

export async function updateProduct(productId, formData) {
    return apiRequest(`/products/${productId}`, {
        method: 'PUT',
        body: formData,
        headers: {}
    });
}

export async function deleteProduct(productId) {
    return apiRequest(`/products/${productId}`, {
        method: 'DELETE'
    });
}

export function getProductImageUrl(filename) {
    if (!filename) return '/assets/placeholder-product.png';
    return `${API_BASE_URL}/products/image/${filename}`;
}

// ============ Bargain API ============

export async function getBargainStatus(productId) {
    return apiRequest(`/bargain/status/${productId}`);
}

export async function submitBargainAttempt(productId, offeredPrice) {
    return apiRequest('/bargain/attempt', {
        method: 'POST',
        body: JSON.stringify({ product_id: productId, offered_price: offeredPrice })
    });
}

export async function lockPrice(productId, lockType, price = null) {
    const body = { product_id: productId, lock_type: lockType };
    if (price !== null) body.price = price;
    
    return apiRequest('/bargain/lock', {
        method: 'POST',
        body: JSON.stringify(body)
    });
}

export async function unlockPrice(productId) {
    return apiRequest(`/bargain/unlock/${productId}`, {
        method: 'POST'
    });
}

export async function getMyLocks() {
    return apiRequest('/bargain/my-locks');
}

// ============ Orders API ============

export async function createOrder(lockId, deliveryType, quantity = 1) {
    return apiRequest('/orders', {
        method: 'POST',
        body: JSON.stringify({ lock_id: lockId, delivery_type: deliveryType, quantity })
    });
}

export async function getOrders() {
    return apiRequest('/orders');
}

export async function getOrder(orderId) {
    return apiRequest(`/orders/${orderId}`);
}

export async function updateOrderStatus(orderId, status) {
    return apiRequest(`/orders/${orderId}`, {
        method: 'PATCH',
        body: JSON.stringify({ status })
    });
}

export async function getOrdersByStatus(status) {
    return apiRequest(`/orders/status/${status}`);
}

// ============ Notifications API ============

export async function sendNotification(type, message, productId = null) {
    const body = { type, message };
    if (productId) body.product_id = productId;
    
    return apiRequest('/notifications', {
        method: 'POST',
        body: JSON.stringify(body)
    });
}

export async function getNotifications(limit = 50) {
    return apiRequest(`/notifications?limit=${limit}`);
}

export async function getUnreadNotifications() {
    return apiRequest('/notifications/unread');
}

export async function getUnreadCount() {
    return apiRequest('/notifications/unread-count');
}

export async function markNotificationRead(notificationId) {
    return apiRequest(`/notifications/${notificationId}/read`, {
        method: 'POST'
    });
}

export async function markAllNotificationsRead() {
    return apiRequest('/notifications/read-all', {
        method: 'POST'
    });
}
