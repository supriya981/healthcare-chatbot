# Project Overview

This project is a full-stack Healthcare Chatbot with a FastAPI backend and a React TypeScript frontend. It integrates with OpenAI (v1 API) and includes a robust fallback system for when the API is unavailable.

## Architecture

- Backend (FastAPI):
  - Endpoints:
    - `GET /` – health check
    - `POST /diagnose` – analyze symptoms and return advice + severity
    - `GET /history` – return saved conversation history
  - OpenAI Integration via `openai` v1 client (with fallback)
  - JSON storage at `conversations.json`
  - CORS enabled for `http://localhost:3000`

- Frontend (React + TypeScript):
  - Chat UI inspired by ChatGPT/Gemini
  - Axios for API calls
  - Severity highlighting and typing indicator
  - Responsive layout

## Data Flow
1. User submits symptoms via the frontend chat
2. Frontend calls `POST /diagnose`
3. Backend attempts OpenAI generation; on failure uses rule-based fallback
4. Backend classifies severity and persists record to `conversations.json`
5. Frontend displays response and severity style

## Fallback System
- If the OpenAI API key is missing/invalid or a runtime error occurs, the backend generates helpful, safe, rule-based guidance and severity classification without calling the API.

## Security & Safety
- No PHI is stored beyond chat content; for production, consider encryption and safe storage
- Includes disclaimers; does not diagnose specific conditions
