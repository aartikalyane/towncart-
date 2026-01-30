/**
 * TownCart Authentication Module
 * Handles login, registration, and auth state management.
 */

import { login, register, getCurrentUser, isAuthenticated, logout } from './api.js';

/**
 * Initialize auth check - redirect if not authenticated
 */
export function requireAuth() {
    if (!isAuthenticated()) {
        window.location.href = '/pages/login.html';
        return false;
    }
    return true;
}

/**
 * Redirect authenticated users away from login/register pages
 */
export function redirectIfAuthenticated() {
    if (isAuthenticated()) {
        const user = getCurrentUser();
        if (user.role === 'shopkeeper') {
            window.location.href = '/pages/shopkeeper-dashboard.html';
        } else {
            window.location.href = '/pages/user-dashboard.html';
        }
        return true;
    }
    return false;
}

/**
 * Handle login form submission
 */
export async function handleLogin(event) {
    event.preventDefault();
    
    const form = event.target;
    const email = form.querySelector('#email').value;
    const password = form.querySelector('#password').value;
    const errorDiv = document.getElementById('error-message');
    const submitBtn = form.querySelector('button[type="submit"]');
    
    // Clear previous error
    if (errorDiv) errorDiv.classList.add('hidden');
    
    // Disable button and show loading
    submitBtn.disabled = true;
    submitBtn.innerHTML = '<span class="spinner inline-block w-4 h-4 mr-2"></span> Logging in...';
    
    try {
        const data = await login(email, password);
        
        // Redirect based on role and shop status
        if (data.user.role === 'shopkeeper') {
            if (data.has_shop) {
                window.location.href = '/pages/shopkeeper-dashboard.html';
            } else {
                window.location.href = '/pages/create-shop.html';
            }
        } else {
            window.location.href = '/pages/user-dashboard.html';
        }
    } catch (error) {
        if (errorDiv) {
            errorDiv.textContent = error.message;
            errorDiv.classList.remove('hidden');
        }
        submitBtn.disabled = false;
        submitBtn.textContent = 'Login';
    }
}

/**
 * Handle registration form submission
 */
export async function handleRegister(event) {
    event.preventDefault();
    
    const form = event.target;
    const name = form.querySelector('#name').value;
    const email = form.querySelector('#email').value;
    const password = form.querySelector('#password').value;
    const confirmPassword = form.querySelector('#confirm-password').value;
    const role = form.querySelector('input[name="role"]:checked').value;
    const errorDiv = document.getElementById('error-message');
    const submitBtn = form.querySelector('button[type="submit"]');
    
    // Clear previous error
    if (errorDiv) errorDiv.classList.add('hidden');
    
    // Validate passwords match
    if (password !== confirmPassword) {
        if (errorDiv) {
            errorDiv.textContent = 'Passwords do not match';
            errorDiv.classList.remove('hidden');
        }
        return;
    }
    
    // Validate password length
    if (password.length < 6) {
        if (errorDiv) {
            errorDiv.textContent = 'Password must be at least 6 characters';
            errorDiv.classList.remove('hidden');
        }
        return;
    }
    
    // Disable button and show loading
    submitBtn.disabled = true;
    submitBtn.innerHTML = '<span class="spinner inline-block w-4 h-4 mr-2"></span> Creating account...';
    
    try {
        const data = await register(name, email, password, role);
        
        // Redirect based on role
        if (data.user.role === 'shopkeeper') {
            window.location.href = '/pages/create-shop.html';
        } else {
            window.location.href = '/pages/user-dashboard.html';
        }
    } catch (error) {
        if (errorDiv) {
            errorDiv.textContent = error.message;
            errorDiv.classList.remove('hidden');
        }
        submitBtn.disabled = false;
        submitBtn.textContent = 'Create Account';
    }
}

/**
 * Handle logout
 */
export function handleLogout() {
    logout();
}

/**
 * Update navigation based on auth state
 */
export function updateNavigation() {
    const user = getCurrentUser();
    const navLinks = document.getElementById('nav-links');
    
    if (!navLinks) return;
    
    if (isAuthenticated() && user) {
        navLinks.innerHTML = `
            <a href="${user.role === 'shopkeeper' ? '/pages/shopkeeper-dashboard.html' : '/pages/user-dashboard.html'}" class="nav-link">Dashboard</a>
            <a href="/pages/orders.html" class="nav-link">Orders</a>
            <a href="/pages/notifications.html" class="nav-link relative">
                Notifications
                <span id="notification-badge" class="notification-badge hidden">0</span>
            </a>
            <span class="text-gray-400">|</span>
            <span class="text-gray-600">${user.name}</span>
            <button onclick="window.handleLogout()" class="btn-secondary text-sm">Logout</button>
        `;
        
        // Make handleLogout available globally
        window.handleLogout = handleLogout;
    } else {
        navLinks.innerHTML = `
            <a href="/pages/login.html" class="btn-secondary">Login</a>
            <a href="/pages/register.html" class="btn-primary">Register</a>
        `;
    }
}
