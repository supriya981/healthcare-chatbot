# Setup Guide

## Prerequisites
- Python 3.8+
- Node.js 16+
- npm

## Environment
1. Copy `.env.example` to `.env`
2. Add your OpenAI API key to `.env` (optional; app will fallback without it)

## Backend
```bash
cd backend
# If on Windows without bash, create a venv and install manually:
# python -m venv venv
# venv\Scripts\Activate.ps1
# pip install -r requirements.txt
# python app\main.py

# On bash-compatible shells:
./start.sh
```

API will run at http://localhost:8000

## Frontend
```bash
# If not already created, scaffold React app:
# npx --yes create-react-app frontend --template typescript

cd frontend
npm install
npm start
```

Frontend will run at http://localhost:3000

## Troubleshooting
- CORS errors: Ensure backend is running on port 8000
- Network errors: Confirm API base URL is `http://localhost:8000`
- OpenAI errors: Check `.env` key and account credits; otherwise fallback is automatic
- CSS errors: Validate braces and semicolons in `src/App.css`
