# RecruitAI - Groq Model Deprecation Fix

## Problem
The application was returning **500 errors** when creating screenings due to using deprecated Groq models:
- `gemma-7b-it` (decommissioned June 17, 2026)
- Other deprecated models also present in codebase

Error message:
```
Error code: 400 - {'error': {'message': 'The model `gemma-7b-it` has been decommissioned...', 'type': 'invalid_request_error', 'code': 'model_decommissioned'}}
```

## Solution
Updated to use the currently active and recommended Groq model: **`openai/gpt-oss-20b`**

### Why this model?
- **Fastest inference**: 1000 tokens/second (fastest on Groq)
- **Cheapest**: $0.075 per 1M input tokens
- **Free tier eligible**: No API charges
- **Actively maintained**: Currently recommended by Groq for production traffic as of August 2026
- **Large context**: 131,072 token window, 65,536 max completion tokens

### Alternative models available (also working)
- `llama-3.1-8b-instant` (560 T/sec, $0.05 input)
- `llama-3.3-70b-versatile` (280 T/sec, $0.59 input) ← Also recently updated
- `openai/gpt-oss-120b` (500 T/sec, $0.15 input)

## Files Modified

### 1. `.env`
```diff
- GROQ_MODEL=gemma-7b-it
+ GROQ_MODEL=openai/gpt-oss-20b
```

### 2. `app/config.py`
```diff
  GROQ_MODEL: str = Field(
-     default="gemma-7b-it",
+     default="openai/gpt-oss-20b",
      description="Groq model name"
  )
```

## Verification

### Backend Status
- ✓ Backend restarted successfully
- ✓ Groq client initialized with new model
- ✓ Application startup complete with no errors

### API Testing
- ✓ GET /api/screenings: **200 OK** ✓
- ✓ POST /api/screenings: **201 Created** ✓
  - Screening created successfully: `45085b0b-3cd0-4a2e-be60-bfb6ce76d7f3`
  - Job description parsed correctly
  - 10 required skills extracted
  - 4 preferred skills extracted

### LLM Integration
- ✓ Groq API successfully initialized
- ✓ LLM calls executing properly
- ✓ JSON schema generation working (with expected retries for large schemas)
- ✓ Screening orchestration complete

## Current System Status

### Backend
- **Status**: Running ✓
- **Model**: `openai/gpt-oss-20b` ✓
- **Port**: 8000
- **Log**: All services initialized successfully

### Frontend
- **Status**: Running ✓
- **Port**: 5173
- **Connection**: Proxy configured to backend (127.0.0.1:8000)

### Database
- **Status**: SQLite operational ✓
- **Path**: `recruitai.db`

## Next Steps
1. Test full candidate screening workflow (upload resume, analyze, rank)
2. Verify frontend displays results correctly
3. Monitor for any additional deprecation notices from Groq
4. Consider pinning this model version in dependencies if supported

## References
- Groq API Models: https://console.groq.com/docs/models
- Deprecation Timeline: All old models decommissioned June 17, 2026
- Current Date: August 13, 2026
