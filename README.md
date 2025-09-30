# 🩺 Healthcare Chatbot

A modern healthcare assistant chatbot powered by OpenAI GPT-4 that provides guidance for common health concerns while maintaining safety standards.

![Healthcare Chatbot](https://img.shields.io/badge/Python-FastAPI-blue)
![React](https://img.shields.io/badge/Frontend-React%20TypeScript-61dafb)
![OpenAI](https://img.shields.io/badge/AI-OpenAI%20GPT--4-green)

## ✨ Features

- Intelligent Health Guidance: Uses OpenAI GPT-4 to provide healthcare advice
- Severity Assessment: Automatically categorizes symptoms as mild or serious
- Modern Chat Interface: ChatGPT/Gemini-style UI with smooth animations
- Conversation History: Stores all interactions in JSON database
- Responsive Design: Works seamlessly on desktop and mobile devices
- Safety First: Includes appropriate medical disclaimers and recommendations

## 🚀 Quick Start

### Prerequisites
- Python 3.8+ with pip
- Node.js 16+ with npm
- OpenAI API Key (optional: app falls back to smart mock responses)

### 1. Clone & Setup
```bash
# clone your repo first, then:
cd "HealthCare ChatBot"
```

### 2. Configure Environment
```bash
cp .env.example .env
# Edit .env and add your OpenAI API key
```

### 3. Start Backend
```bash
cd backend
# If on Windows without bash, run the steps in start.sh manually
./start.sh
```

### 4. Start Frontend
```bash
cd ../frontend
npm install
npm start
```

Open http://localhost:3000

⚠️ Medical Disclaimer: This chatbot provides general health information only and is not a substitute for professional medical advice, diagnosis, or treatment.

## 🧪 Testing & Validation
- Backend: http://localhost:8000 should return a running message
- Frontend: UI loads, send a message like "I have a headache"
- Verify severity label and conversations saved to conversations.json

## 📖 Docs
See docs/ for setup, API reference, and troubleshooting.
