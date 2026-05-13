# Deployment Guide: Vercel & Render

This guide walks you through deploying your Mal-URL-Detector project on **Vercel** (frontend) and **Render** (backend).

## Prerequisites

- GitHub account with your project repository
- Render account (https://render.com)
- Vercel account (https://vercel.com)
- MongoDB Atlas account (https://www.mongodb.com/cloud/atlas)

---

## Part 1: Setup MongoDB Atlas (Database)

### Step 1: Create MongoDB Cluster

1. Go to [MongoDB Atlas](https://www.mongodb.com/cloud/atlas)
2. Sign up or log in
3. Create a new project called "Mal-URL-Detector"
4. Click "Build a Cluster"
5. Choose:
   - Provider: AWS
   - Region: (nearest to you)
   - Cluster tier: M0 (Free)
6. Click "Create Cluster"

### Step 2: Create Database User

1. In MongoDB Atlas, go to **Database Access**
2. Click **Add New Database User**
3. Create username: `mldetector`
4. Create password: (save this securely)
5. Database privileges: **Read and write to any database**
6. Click **Add User**

### Step 3: Allow Network Access

1. Go to **Network Access**
2. Click **Add IP Address**
3. Select **Allow Access from Anywhere** (0.0.0.0/0)
4. Click **Confirm**

### Step 4: Get Connection String

1. Click the **Connect** button on your cluster
2. Choose **Drivers**
3. Copy the connection string that looks like:
   ```
   mongodb+srv://mldetector:<password>@cluster0.xxxxx.mongodb.net/?retryWrites=true&w=majority
   ```
4. Replace `<password>` with your actual password
5. Save this connection string (you'll need it for Render)

---

## Part 2: Deploy Backend on Render

### Step 1: Prepare Backend for Render

1. Create a file named `render.yaml` in your project root:

```yaml
services:
  - type: web
    name: mal-url-detector-api
    runtime: python
    runtimeVersion: '3.11'
    buildCommand: pip install -r backend/requirements.txt
    startCommand: uvicorn backend.main:app --host 0.0.0.0 --port $PORT
    envVars:
      - key: MONGODB_URI
        scope: run
        value: mongodb+srv://mldetector:PASSWORD@cluster0.xxxxx.mongodb.net/?retryWrites=true&w=majority
      - key: DATABASE_NAME
        value: mal_url_detector
      - key: JWT_SECRET
        value: your-secure-secret-key-here
      - key: TOKEN_EXPIRE_MINUTES
        value: '60'
      - key: MODEL_DIR
        value: backend/model
      - key: PYTHON_VERSION
        value: '3.11'
```

2. Update `.env` file to remove local MongoDB reference (for production):
   ```
   # Comment out for production:
   # MONGODB_URI=mongodb://localhost:27017
   
   # The production URI will be set in Render dashboard
   DATABASE_NAME=mal_url_detector
   JWT_SECRET=your-secure-secret-key-here
   TOKEN_EXPIRE_MINUTES=60
   MODEL_DIR=backend/model
   ```

3. Create a `Procfile` in your project root (for Render):
   ```
   web: uvicorn backend.main:app --host 0.0.0.0 --port $PORT
   ```

### Step 2: Push to GitHub

1. Initialize/update Git:
   ```bash
   git add .
   git commit -m "Add deployment configuration"
   git push origin main
   ```

### Step 3: Deploy on Render

1. Go to [Render.com](https://render.com)
2. Click **New +** → **Web Service**
3. Connect your GitHub repository
4. Select your Mal-URL-Detector repository
5. Configure:
   - **Name**: `mal-url-detector-api`
   - **Region**: (nearest to you)
   - **Branch**: `main`
   - **Runtime**: `Python 3`
   - **Build Command**: `pip install -r backend/requirements.txt`
   - **Start Command**: `uvicorn backend.main:app --host 0.0.0.0 --port $PORT`
   - **Plan**: Free

6. Scroll down to **Environment Variables** and add:
   - `MONGODB_URI`: Your MongoDB connection string
   - `DATABASE_NAME`: `mal_url_detector`
   - `JWT_SECRET`: Generate a secure secret (use: `python -c "import secrets; print(secrets.token_urlsafe(32))"`)
   - `TOKEN_EXPIRE_MINUTES`: `60`
   - `MODEL_DIR`: `backend/model`

7. Click **Create Web Service**
8. Wait for deployment (5-10 minutes)
9. Once deployed, note your backend URL (e.g., `https://mal-url-detector-api.onrender.com`)

---

## Part 3: Deploy Frontend on Vercel

### Step 1: Create Frontend Configuration Files

1. Create `vercel.json` in your frontend folder:

```json
{
  "buildCommand": "npm run build",
  "outputDirectory": "dist",
  "framework": "vite"
}
```

2. Update [frontend/vite.config.js](frontend/vite.config.js):

```javascript
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
  },
  build: {
    outDir: 'dist',
  }
});
```

3. Create [frontend/.env.production](frontend/.env.production):

```
VITE_API_URL=https://mal-url-detector-api.onrender.com
```

4. Update [frontend/src/api.js](frontend/src/api.js) to use the environment variable:

```javascript
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  withCredentials: true,
});

export default api;
```

### Step 2: Update CORS on Backend

Update [backend/main.py](backend/main.py) to allow Vercel domain:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5173",
        "https://your-vercel-domain.vercel.app"  # Add your Vercel URL
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### Step 3: Push Changes to GitHub

```bash
git add .
git commit -m "Add Vercel deployment configuration"
git push origin main
```

### Step 4: Deploy on Vercel

1. Go to [Vercel.com](https://vercel.com)
2. Click **Add New...** → **Project**
3. Import your GitHub repository
4. Select your Mal-URL-Detector repo
5. Configure:
   - **Framework Preset**: Vite
   - **Root Directory**: `./frontend`
   - **Build Command**: `npm run build`
   - **Output Directory**: `dist`

6. Add Environment Variables:
   - `VITE_API_URL`: Your Render backend URL (e.g., `https://mal-url-detector-api.onrender.com`)

7. Click **Deploy**
8. Wait for deployment (2-5 minutes)
9. Note your frontend URL (e.g., `https://mal-url-detector.vercel.app`)

---

## Part 4: Final Configuration

### Step 1: Update Backend CORS

1. Go back to Render dashboard
2. Select your backend service
3. Go to **Environment** → **Environment Variables**
4. Add/Update:
   - `FRONTEND_URL`: Your Vercel URL
   
5. Update [backend/main.py](backend/main.py):

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5173",
        "https://mal-url-detector.vercel.app"  # Your Vercel URL
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

6. Push changes:
```bash
git add .
git commit -m "Update CORS for production"
git push origin main
```

Render will auto-redeploy.

### Step 2: Test Your Deployment

1. Go to your Vercel frontend URL
2. Test the signup/login flow
3. Test URL prediction
4. Check browser console for errors
5. Check Render logs for backend errors:
   - Go to Render dashboard → Select service → Logs

---

## Troubleshooting

### Backend Issues

**Problem**: 502 Bad Gateway
- Check Render logs for errors
- Verify MongoDB connection string
- Ensure MODEL_DIR path is correct

**Problem**: CORS errors in browser
- Update CORS origins in [backend/main.py](backend/main.py)
- Redeploy backend

**Problem**: Model files not found
- Ensure model files are in `backend/model/` folder
- Commit them to Git: `git add backend/model/`

### Frontend Issues

**Problem**: Cannot connect to backend
- Check `VITE_API_URL` environment variable
- Verify backend URL is correct
- Check browser network tab

**Problem**: Build fails
- Check build logs in Vercel dashboard
- Ensure `npm run build` works locally
- Check for TypeScript errors

---

## Environment Variables Summary

### Backend (Render)
```
MONGODB_URI=mongodb+srv://mldetector:password@cluster.mongodb.net/
DATABASE_NAME=mal_url_detector
JWT_SECRET=your-secure-secret
TOKEN_EXPIRE_MINUTES=60
MODEL_DIR=backend/model
```

### Frontend (Vercel)
```
VITE_API_URL=https://your-backend.onrender.com
```

---

## Deploy Updates

To update your deployed apps:

1. Make changes locally
2. Test locally
3. Push to GitHub: `git push origin main`
4. Render and Vercel will auto-redeploy

---

## Cost Estimates (Free Tier)

- **MongoDB Atlas**: Free tier includes 512MB storage
- **Render**: Free tier has limitations (sleeps after 15 min inactivity)
- **Vercel**: Free tier unlimited deployments

For production, consider upgrading to paid plans.

