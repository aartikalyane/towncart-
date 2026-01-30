# MongoDB Setup Guide for TownCart

## Option 1: MongoDB Atlas (Cloud - Recommended) ⭐

### Quick Setup Steps:

1. **Create a Free Account**
   - Go to https://www.mongodb.com/cloud/atlas/register
   - Sign up for a free account (no credit card required)

2. **Create a Cluster**
   - Click "Build a Database"
   - Choose "M0 FREE" tier
   - Select a cloud provider and region (choose closest to you)
   - Click "Create"

3. **Create Database User**
   - Go to "Database Access" → "Add New Database User"
   - Username: `towncart_user`
   - Password: Create a strong password (save it!)
   - Database User Privileges: "Atlas admin"
   - Click "Add User"

4. **Whitelist Your IP**
   - Go to "Network Access" → "Add IP Address"
   - Click "Allow Access from Anywhere" (for development)
   - Or add your current IP: `0.0.0.0/0`
   - Click "Confirm"

5. **Get Connection String**
   - Go to "Database" → Click "Connect" on your cluster
   - Choose "Connect your application"
   - Copy the connection string
   - It looks like: `mongodb+srv://<username>:<password>@cluster0.xxxxx.mongodb.net/?retryWrites=true&w=majority`

6. **Update .env File**
   - Open `backend/.env`
   - Replace the MONGO_URI with your Atlas connection string:
   ```
   MONGO_URI=mongodb+srv://towncart_user:YOUR_PASSWORD@cluster0.xxxxx.mongodb.net/towncart?retryWrites=true&w=majority
   ```
   - Replace `YOUR_PASSWORD` with your actual password
   - Replace `cluster0.xxxxx` with your actual cluster address

7. **Restart Backend**
   - Stop the backend server (Ctrl+C)
   - Start it again: `python run.py`

---

## Option 2: Local MongoDB Installation

### Windows Installation:

1. **Download MongoDB**
   - Go to https://www.mongodb.com/try/download/community
   - Select Windows → MSI installer
   - Download and run the installer

2. **Install MongoDB**
   - Choose "Complete" installation
   - Install as a Windows Service (recommended)
   - Install MongoDB Compass (GUI tool, optional)

3. **Start MongoDB**
   - MongoDB should start automatically as a Windows Service
   - Or manually start: Open Services → Find "MongoDB" → Start

4. **Verify Installation**
   - Open Command Prompt
   - Run: `mongod --version`
   - Should show MongoDB version

5. **Keep Default Settings**
   - The `.env` file already has the correct local connection string
   - No changes needed if using local MongoDB

---

## Quick Test

After setup, test the connection:

```bash
# Test backend health
curl http://localhost:5000/api/health
```

Should return:
```json
{
  "status": "healthy",
  "message": "TownCart API is running"
}
```

---

## Troubleshooting

**Connection Refused Error:**
- Make sure MongoDB is running (check Windows Services)
- Verify the connection string in `.env` is correct
- For Atlas: Check IP whitelist and credentials

**Authentication Failed:**
- Double-check username and password in connection string
- Ensure special characters in password are URL-encoded

**Network Timeout:**
- Check your internet connection (for Atlas)
- Verify firewall isn't blocking MongoDB port (27017 for local)
