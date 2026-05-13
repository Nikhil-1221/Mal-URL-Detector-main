# Quick Deployment Checklist

## Before You Start
- [ ] GitHub account with project pushed
- [ ] Render account created
- [ ] Vercel account created
- [ ] MongoDB Atlas account created

## MongoDB Atlas Setup
- [ ] Create cluster (M0 free tier)
- [ ] Create database user (mldetector)
- [ ] Allow network access from anywhere (0.0.0.0/0)
- [ ] Copy connection string with password
- [ ] Test connection string format

## Backend - Render Deployment
- [ ] Push all code to GitHub
- [ ] Check `render.yaml` exists in root
- [ ] Check `Procfile` exists in root
- [ ] Generate secure JWT_SECRET: `python -c "import secrets; print(secrets.token_urlsafe(32))"`
- [ ] Go to Render.com → New Web Service
- [ ] Connect GitHub repository
- [ ] Select Mal-URL-Detector repo
- [ ] Set Runtime: Python 3
- [ ] Set Build Command: `pip install -r backend/requirements.txt`
- [ ] Set Start Command: `uvicorn backend.main:app --host 0.0.0.0 --port $PORT`
- [ ] Add Environment Variables:
  - `MONGODB_URI`: Your MongoDB connection string
  - `DATABASE_NAME`: `mal_url_detector`
  - `JWT_SECRET`: Your generated secret
  - `TOKEN_EXPIRE_MINUTES`: `60`
  - `MODEL_DIR`: `backend/model`
- [ ] Click "Create Web Service"
- [ ] Wait for deployment (5-10 minutes)
- [ ] Copy backend URL (e.g., https://mal-url-detector-api.onrender.com)
- [ ] Check logs for errors

## Frontend - Vercel Deployment
- [ ] Update `frontend/.env.production` with backend URL
- [ ] Update `frontend/src/api.js` to use VITE_API_URL env var
- [ ] Go to Vercel.com → Add New Project
- [ ] Import GitHub repository
- [ ] Select Mal-URL-Detector repo
- [ ] Set Root Directory: `./frontend`
- [ ] Set Build Command: `npm run build`
- [ ] Set Output Directory: `dist`
- [ ] Add Environment Variables:
  - `VITE_API_URL`: Your Render backend URL
- [ ] Click "Deploy"
- [ ] Wait for deployment (2-5 minutes)
- [ ] Copy frontend URL (e.g., https://mal-url-detector.vercel.app)

## Update Backend CORS
- [ ] Update `backend/main.py` with Vercel frontend URL
- [ ] Push to GitHub: `git add . && git commit -m "Update CORS" && git push`
- [ ] Render auto-redeploys
- [ ] Check Render logs to confirm deployment

## Final Testing
- [ ] Open frontend URL in browser
- [ ] Test signup flow
- [ ] Test login flow
- [ ] Test URL prediction
- [ ] Check browser console for errors
- [ ] Check network requests going to correct backend

## Successful Deployment Signs
✓ Frontend loads without errors
✓ Can sign up / login successfully
✓ API requests go to Render backend
✓ Database operations work (history saves)
✓ Model predictions work

## Troubleshooting Links
- Render Logs: https://dashboard.render.com → Select Service → Logs
- Vercel Logs: https://vercel.com → Select Project → Deployments → View Logs
- MongoDB Connection Test: Use MongoDB Compass
- Backend Health Check: Visit `https://your-backend.onrender.com/docs`

