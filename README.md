# Hybrid Malicious URL Detector (CNN-BiLSTM + Ensemble + SHAP)

End-to-end project with:
- Hybrid deep model: **CNN + BiLSTM** for URL sequence learning
- Ensemble: combines deep model probability with **RandomForest** lexical probability
- Explainable AI: **SHAP** explanations from lexical model
- Backend: **FastAPI** + JWT authentication + URL history storage
- Frontend: **React (Vite)** with Login, Signup, Dashboard, and real-time prediction UI

## Project Structure

```text
Mal-URL-Detector/
├── backend/
│   ├── main.py
│   ├── auth.py
│   ├── db.py
│   ├── schemas.py
│   ├── requirements.txt
│   ├── .env.example
│   ├── model/
│   │   ├── feature_utils.py
│   │   ├── train_model.py
│   │   ├── model.h5              # generated
│   │   ├── tokenizer.pkl          # generated
│   │   ├── rf_model.pkl           # generated
│   │   ├── feature_names.pkl      # generated
│   │   └── shap_explainer.pkl     # generated
├── frontend/
│   ├── package.json
│   ├── .env.example
│   ├── index.html
│   ├── vite.config.js
│   └── src/
│       ├── App.jsx
│       ├── api.js
│       ├── main.jsx
│       ├── styles.css
│       └── pages/
│           ├── Login.jsx
│           ├── Signup.jsx
│           └── Dashboard.jsx
└── dataset/
    └── urls.csv
```

## 1) Backend Setup

### Prerequisites
- Python 3.10+
- MongoDB running on local machine (default: `mongodb://localhost:27017`)

### Install dependencies

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Configure environment

```bash
cp .env.example .env
```

Edit `.env` if needed:
- `MONGODB_URI`
- `DATABASE_NAME`
- `JWT_SECRET`
- `TOKEN_EXPIRE_MINUTES`
- `MODEL_DIR`

### Train model artifacts

From project root:

```bash
cd backend/model
python train_model.py
```

This generates all required model artifacts in `backend/model/`.

### Run FastAPI server

From project root:

```bash
cd backend
uvicorn main:app --reload
```

API base URL: `http://localhost:8000`

## 2) Frontend Setup

### Install dependencies

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

Frontend URL: `http://localhost:5173`

## 3) API Endpoints

- `POST /signup`
  - body: `{ "name": "Your Name", "email": "a@b.com", "password": "secret123" }`
- `POST /login`
  - body: `{ "email": "a@b.com", "password": "secret123" }`
- `POST /predict` (Bearer token required)
  - body: `{ "url": "http://example.com" }`
  - returns: prediction, confidence, SHAP-based feature explanation
- `GET /history` (Bearer token required)
  - returns recent prediction history for logged user

## 4) Notes for Interview Demo

- Mention that ensemble probability = `0.7 * deep_model + 0.3 * random_forest`
- Explain CNN catches local suspicious patterns while BiLSTM captures sequence context
- Show SHAP explanation list to demonstrate trust and interpretability
- Show auth + persistent user history as real-world product readiness

## 5) Optional Upgrades

- Add larger public datasets (PhishTank, ISCX URL datasets)
- Add Docker compose for backend + MongoDB
- Improve explanation UI with charts
- Deploy frontend (Vercel) + backend (Render)
