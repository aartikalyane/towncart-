/**
 * TownCart Main JavaScript Entry Point
 * Initializes common functionality across all pages.
 */

import { updateNavigation } from './auth.js';
import { isAuthenticated, getCurrentUser, getUnreadCount } from './api.js';

/**
 * Initialize the application
 */
export function initApp() {
    // Update navigation
    updateNavigation();
    
    // Update notification badge if authenticated
    if (isAuthenticated()) {
        updateNotificationBadge();
    }
}

/**
 * Update the notification badge count
 */
export async function updateNotificationBadge() {
    try {
        const user = getCurrentUser();
        if (!user || user.role === 'shopkeeper') return;
        
        const data = await getUnreadCount();
        const badge = document.getElementById('notification-badge');
        
        if (badge) {
            if (data.unread_count > 0) {
                badge.textContent = data.unread_count > 99 ? '99+' : data.unread_count;
                badge.classList.remove('hidden');
            } else {
                badge.classList.add('hidden');
            }
        }
    } catch (error) {
        console.error('Failed to fetch notification count:', error);
    }
}

/**
 * Show a toast notification
 */
export function showToast(message, type = 'info') {
    const toast = document.createElement('div');
    toast.className = `fixed bottom-4 right-4 px-6 py-3 rounded-lg shadow-lg z-50 transform transition-all duration-300 translate-y-full`;
    
    switch (type) {
        case 'success':
            toast.classList.add('bg-green-600', 'text-white');
            break;
        case 'error':
            toast.classList.add('bg-red-600', 'text-white');
            break;
        case 'warning':
            toast.classList.add('bg-yellow-500', 'text-white');
            break;
        default:
            toast.classList.add('bg-primary-600', 'text-white');
    }
    
    toast.textContent = message;
    document.body.appendChild(toast);
    
    // Animate in
    setTimeout(() => {
        toast.classList.remove('translate-y-full');
    }, 10);
    
    // Remove after 3 seconds
    setTimeout(() => {
        toast.classList.add('translate-y-full');
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

/**
 * Format currency (Indian Rupees)
 */
export function formatCurrency(amount) {
    return new Intl.NumberFormat('en-IN', {
        style: 'currency',
        currency: 'INR',
        minimumFractionDigits: 0,
        maximumFractionDigits: 2
    }).format(amount);
}

/**
 * Format date/time
 */
export function formatDateTime(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-IN', {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

/**
 * Get time remaining from an expiry date
 */
export function getTimeRemaining(expiryDate) {
    const now = new Date();
    const expiry = new Date(expiryDate);
    const diff = expiry - now;
    
    if (diff <= 0) return 'Expired';
    
    const minutes = Math.floor(diff / 60000);
    const seconds = Math.floor((diff % 60000) / 1000);
    
    if (minutes > 0) {
        return `${minutes}m ${seconds}s`;
    }
    return `${seconds}s`;
}

/**
 * Show loading state on a button
 */
export function setButtonLoading(button, loading, originalText = null) {
    if (loading) {
        button.dataset.originalText = button.textContent;
        button.disabled = true;
        button.innerHTML = `<span class="spinner inline-block w-4 h-4 mr-2"></span> Loading...`;
    } else {
        button.disabled = false;
        button.textContent = originalText || button.dataset.originalText || 'Submit';
    }
}

/**
 * Get domain icon
 */
export function getDomainIcon(domain) {
    const icons = {
        'Grocery': '🛒',
        'Clothing': '👕',
        'Electronics': '📱',
        'Furniture': '🛋️',
        'Pharmacy': '💊',
        'Bakery': '🍞',
        'Hardware': '🔧',
        'Stationery': '📚',
        'Sports': '⚽',
        'Books': '📖'
    };
    return icons[domain] || '🏪';
}

/**
 * Get status badge class
 */
export function getStatusBadgeClass(status) {
    const classes = {
        'pending': 'badge-warning',
        'confirmed': 'badge-primary',
        'preparing': 'badge-primary',
        'ready': 'badge-success',
        'completed': 'badge-success',
        'cancelled': 'badge-danger'
    };
    return classes[status] || 'badge-primary';
}

// Initialize on DOM load
document.addEventListener('DOMContentLoaded', initApp);

// Export for use in other modules
window.TownCart = {
    showToast,
    formatCurrency,
    formatDateTime,
    getTimeRemaining,
    setButtonLoading,
    getDomainIcon,
    getStatusBadgeClass,
    updateNotificationBadge
};
