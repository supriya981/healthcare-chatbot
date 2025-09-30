# API Reference

## Base URL
`http://localhost:8000`

## Endpoints

### GET /
Health check.

Response:
```json
{"message": "Healthcare Chatbot API is running"}
```

### POST /diagnose
Analyze symptoms and return advice + severity.

Request body (application/json):
```json
{
  "symptoms": "I have a headache and mild fever"
}
```

Response 200 (application/json):
```json
{
  "advice": "...",
  "severity": "mild|serious",
  "timestamp": "2025-01-01T12:34:56.000Z"
}
```

### GET /history
Return conversation history stored in `conversations.json`.

Response 200 (application/json):
```json
{
  "conversations": [
    {
      "user": "...",
      "response": "...",
      "severity": "mild",
      "timestamp": "..."
    }
  ]
}
```

## Notes
- If the OpenAI API is unavailable or no key is provided, the backend will respond using a safe rule-based fallback with severity classification.
- CORS is enabled for `http://localhost:3000`.
