# 🏠 EstateAI — Real Estate AI Chatbot

A full-stack AI chatbot for real estate using **FastAPI + JWT + Google Gemini (free)**.

## 🏗️ Project Structure

```
real_estate_chatbot/
├── backend/
│   ├── main.py            ← FastAPI app (all-in-one)
│   ├── requirements.txt
│   └── .env.example
└── frontend/
    └── src/
        └── App.jsx        ← React frontend (single file)
```

---

## ⚡ Backend Setup (FastAPI)

### 1. Get Free Gemini API Key
1. Go to https://aistudio.google.com/app/apikey
2. Sign in with Google
3. Click **"Create API Key"** → copy it

### 2. Install & Run

```bash
cd backend

# Install dependencies
pip install -r requirements.txt

# Set environment variables
export GEMINI_API_KEY=your_key_here
export JWT_SECRET=your-random-secret-key

# Run the server
uvicorn main:app --reload --port 8000
```

**Windows (PowerShell):**
```powershell
$env:GEMINI_API_KEY="your_key_here"
$env:JWT_SECRET="your-random-secret-key"
uvicorn main:app --reload --port 8000
```

### 3. Test the API
- Docs: http://localhost:8000/docs
- Health: http://localhost:8000/health

---

## 🎨 Frontend Setup (React)

### Option A: Use with Vite (recommended)

```bash
# Create new Vite project
npm create vite@latest estate-frontend -- --template react
cd estate-frontend

# Replace src/App.jsx with the provided App.jsx
# Install and run
npm install
npm run dev
```

### Option B: Use existing React project
Just drop `App.jsx` into your `src/` folder and run.

---

## 🔑 Demo Credentials

| Email                | Password  |
|----------------------|-----------|
| demo@estate.com      | demo123   |
| agent@estate.com     | agent123  |

---

## 🤖 How It Works

```
User types: "3BHK apartment under 1 crore in Bandra with pool"
        ↓
FastAPI receives request (JWT verified)
        ↓
AI (Gemini) converts to structured filters:
  { bhk: 3, max_price: 10000000, location: "Bandra", amenity: "pool" }
        ↓
Python filters the listings database
        ↓
Returns matching properties + AI message to user
```

---

## 🛠️ API Endpoints

| Method | Endpoint         | Auth | Description              |
|--------|------------------|------|--------------------------|
| POST   | /auth/login      | ❌   | Login → get JWT token    |
| POST   | /auth/register   | ❌   | Register new user        |
| POST   | /chat            | ✅   | AI chat with listings    |
| GET    | /listings        | ✅   | Get all listings         |
| GET    | /listings/{id}   | ✅   | Get single listing       |
| GET    | /health          | ❌   | Health check             |

---

## 🚀 Adding Real Database (Production)

Replace `FAKE_USERS` and `LISTINGS` with:

```python
# SQLAlchemy example
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

DATABASE_URL = "postgresql://user:password@localhost/estatedb"
engine = create_engine(DATABASE_URL)
```

---

## 💡 Sample Queries to Try

- "Show me 2BHK apartments under 50 lakhs"
- "I want a furnished villa with swimming pool"  
- "Properties in Bandra or Juhu"
- "Budget flats for first-time buyers"
- "Luxury penthouse — money is no object"
- "Rental properties only"
- "3BHK with gym and parking"

---

## 🔧 Environment Variables

| Variable       | Description                    | Required |
|----------------|--------------------------------|----------|
| GEMINI_API_KEY | Google Gemini free API key     | Yes      |
| JWT_SECRET     | Secret for signing JWT tokens  | Yes      |
