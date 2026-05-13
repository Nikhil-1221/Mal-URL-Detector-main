# Code Changes for Deployment

## 1. Update Backend CORS Configuration

**File:** `backend/main.py`

Replace the CORS middleware section with:

```python
from os import getenv

# Get frontend URL from environment for production
FRONTEND_URL = getenv("FRONTEND_URL", "http://localhost:5173")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5173",
        "http://localhost:8000",
        FRONTEND_URL,
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

Then add to Render environment variables:
```
FRONTEND_URL=https://your-vercel-app.vercel.app
```

---

## 2. Frontend API Configuration

**File:** `frontend/src/api.js`

✓ Already configured correctly! It uses:
```javascript
const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "http://localhost:8000",
});
```

Just make sure `.env.production` has your backend URL.

---

## 3. Vite Configuration

**File:** `frontend/vite.config.js`

Make sure it includes build output config:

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
    sourcemap: false,  // Set to true for debugging
  }
});
```

---

## 4. Environment Variables Needed

### Render Backend (.env or Render Dashboard)
```env
MONGODB_URI=mongodb+srv://mldetector:PASSWORD@cluster0.xxxxx.mongodb.net/?retryWrites=true&w=majority
DATABASE_NAME=mal_url_detector
JWT_SECRET=your-secure-random-string-here
TOKEN_EXPIRE_MINUTES=60
MODEL_DIR=backend/model
FRONTEND_URL=https://your-vercel-app.vercel.app
```

### Vercel Frontend (.env.production or Vercel Dashboard)
```env
VITE_API_URL=https://your-render-backend.onrender.com
```

---

## 5. Generate Secure JWT Secret

Run this in your terminal:
```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Output example:
```
SomeRandomSecureStringLikeThis_abcd1234xyz
```

Use this value for `JWT_SECRET` in Render.

---

## 6. Quick Start: Local Testing

Before deploying, test locally:

```bash
# Terminal 1: Backend
cd backend
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Mac/Linux
pip install -r requirements.txt
uvicorn main:app --reload

# Terminal 2: Frontend
cd frontend
npm install
npm run dev

# Visit http://localhost:5173
```

---

## 7. MongoDB Connection String Format

Your connection string should look like:
```
mongodb+srv://mldetector:your_password@cluster0.xxxxx.mongodb.net/?retryWrites=true&w=majority
```

**Important:** Replace `your_password` with the actual password you set for the `mldetector` user.

---

## 8. Health Check URLs

After deployment, test these:

```
# Backend Health
GET https://your-backend.onrender.com/docs
GET https://your-backend.onrender.com/openapi.json

# Frontend
GET https://your-frontend.vercel.app

# API Test (from frontend browser console)
fetch('https://your-backend.onrender.com/health')
```

---

## 9. Debugging Common Issues

### Issue: "Cannot GET /" on Render backend
**Solution:** Backend needs start command: 
```
uvicorn backend.main:app --host 0.0.0.0 --port $PORT
```

### Issue: CORS errors in browser console
**Solution:** Update CORS in `backend/main.py` with your Vercel URL and redeploy.

### Issue: API requests returning 404
**Solution:** Check that `VITE_API_URL` is correct in `.env.production` and rebuild.

### Issue: Model files not found error
**Solution:** Ensure all files in `backend/model/` are committed to Git:
```bash
git add backend/model/
git commit -m "Add model files"
git push
```

