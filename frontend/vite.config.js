import { defineConfig } from 'vite';
import { resolve } from 'path';

export default defineConfig({
  root: '.',
  publicDir: 'public',
  build: {
    outDir: 'dist',
    rollupOptions: {
      input: {
        main: resolve(__dirname, 'index.html'),
        login: resolve(__dirname, 'pages/login.html'),
        register: resolve(__dirname, 'pages/register.html'),
        userDashboard: resolve(__dirname, 'pages/user-dashboard.html'),
        shopkeeperDashboard: resolve(__dirname, 'pages/shopkeeper-dashboard.html'),
        shop: resolve(__dirname, 'pages/shop.html'),
        product: resolve(__dirname, 'pages/product.html'),
        addProduct: resolve(__dirname, 'pages/add-product.html'),
        orders: resolve(__dirname, 'pages/orders.html'),
        notifications: resolve(__dirname, 'pages/notifications.html'),
        createShop: resolve(__dirname, 'pages/create-shop.html'),
        myLocks: resolve(__dirname, 'pages/my-locks.html')
      }
    }
  },
  server: {
    port: 5173,
    proxy: {
      '/api': {
        target: 'http://localhost:5000',
        changeOrigin: true
      }
    }
  }
});
