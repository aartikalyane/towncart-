# Install MongoDB on Windows - Quick Guide

## Method 1: Automated Installation (Recommended)

1. **Open PowerShell as Administrator**
   - Press `Win + X`
   - Select "Windows PowerShell (Admin)" or "Terminal (Admin)"
   - Click "Yes" when prompted

2. **Run the Installation Script**
   ```powershell
   cd D:\towncart
   .\install_mongodb.ps1
   ```

3. **Follow the prompts** - The script will:
   - Download MongoDB Community Edition
   - Install it automatically
   - Start the MongoDB service

---

## Method 2: Manual Installation

### Step 1: Download MongoDB

1. Go to: https://www.mongodb.com/try/download/community
2. Select:
   - **Version**: 7.0 (or latest stable)
   - **Platform**: Windows
   - **Package**: MSI
3. Click **Download**

### Step 2: Install MongoDB

1. Run the downloaded `.msi` file
2. Click **Next** on the setup wizard
3. Accept the license agreement
4. Choose **Complete** installation
5. **IMPORTANT**: Check ✅ **"Install MongoDB as a Service"**
   - Service Name: `MongoDB`
   - Service Account: `Network Service`
6. Check ✅ **"Install MongoDB Compass"** (optional GUI tool)
7. Click **Install**
8. Wait for installation to complete
9. Click **Finish**

### Step 3: Verify Installation

1. **Check if MongoDB Service is Running:**
   ```powershell
   Get-Service -Name MongoDB
   ```
   Should show `Status: Running`

2. **If not running, start it:**
   ```powershell
   Start-Service -Name MongoDB
   ```

3. **Or use Services GUI:**
   - Press `Win + R`
   - Type `services.msc` and press Enter
   - Find "MongoDB" service
   - Right-click → Start (if not running)

### Step 4: Test MongoDB

Open a new PowerShell window and test:

```powershell
# Test MongoDB connection
& "C:\Program Files\MongoDB\Server\7.0\bin\mongod.exe" --version
```

Or test via MongoDB shell:
```powershell
& "C:\Program Files\MongoDB\Server\7.0\bin\mongo.exe" --eval "db.version()"
```

---

## Troubleshooting

### MongoDB Service Won't Start

1. **Check if port 27017 is in use:**
   ```powershell
   netstat -ano | findstr :27017
   ```

2. **Check MongoDB logs:**
   - Location: `C:\Program Files\MongoDB\Server\7.0\log\mongod.log`

3. **Common Issues:**
   - **Port already in use**: Stop other applications using port 27017
   - **Permission issues**: Make sure you installed as Administrator
   - **Data directory locked**: Restart your computer

### MongoDB Not Found in PATH

Add MongoDB to your PATH:
1. Open "Environment Variables"
2. Edit "Path" variable
3. Add: `C:\Program Files\MongoDB\Server\7.0\bin`
4. Restart PowerShell

---

## After Installation

1. **Restart TownCart Backend:**
   ```powershell
   cd D:\towncart\backend
   python run.py
   ```

2. **Test the API:**
   - Open browser: http://localhost:5000/api/health
   - Should return: `{"status": "healthy", "message": "TownCart API is running"}`

3. **Start Using TownCart!**
   - Frontend: http://localhost:5173
   - Register an account and start shopping!

---

## MongoDB Compass (GUI Tool)

MongoDB Compass is a visual tool to manage your database:
- View databases and collections
- Run queries
- Manage data

It should be installed automatically. Look for "MongoDB Compass" in your Start menu.

---

## Need Help?

- MongoDB Documentation: https://docs.mongodb.com/manual/installation/
- MongoDB Community Forums: https://developer.mongodb.com/community/forums/
