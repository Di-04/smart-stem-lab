# Architecture
## Current
Browser -> Render Streamlit app.py -> storage.py -> PostgreSQL (or SQLite fallback). Streamlit session state manages navigation, auth and in-progress tests. Embedded HTML components support CodeQuest, exam and electronics. model.py uses generated CSV; ai_tutor.py calls Gemini on the server. Google OIDC relies on Streamlit auth secrets. 
## Target (proposal; not deployed)
Next.js App Router + TypeScript + Tailwind -> versioned FastAPI -> shared STEM core + SQLAlchemy repositories -> existing PostgreSQL with additive Alembic migrations. Same-origin API proxy preferred. Separate staging environment; KZ/RU localization, accessibility, responsive design. Existing Streamlit service stays available. Do not create a second independent source of truth. Never send secrets or correct quiz answer keys to clients. Preserve existing roles and project IDs. 
