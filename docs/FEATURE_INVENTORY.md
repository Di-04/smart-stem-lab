# Feature inventory — observed source, not runtime certification
| Feature | Source | Persistence / behavior |
|---|---|---|
| KZ/RU content | catalog.json, courses.json, lectures.json, ru.json, i18n.py, long_lessons.py | 50 projects, 10 courses, 30 mini-lessons and expanded lectures |
| PBL | pbl_route.py, app.py | 8 packs, six-hour route, synthetic CSV and Colab downloads; works table tracks six stages |
| Lab | app.py, electronics.py, core.py, model.py | Greenhouse classification, heat, Ohm, home logic, color recognition, Arduino fixed-scenario models with external Wokwi |
| CodeQuest | codequest assets, app.py | Embedded app; local browser progress separate from LMS |
| Accounts and roles | storage.py, google_auth.py, email_verify.py, app.py | Student/teacher/admin; teacher approval; Google/OTP need configuration |
| Assessment | exam.py, exam_frontend/index.html, app.py | Course/custom tests; timer, local camera/mic observations; attempts records |
| Teacher/admin | app.py, storage.py | Groups, project review, assignment grades, account activation, material publication |
| AI | ai_tutor.py | Gemini server-side API and offline guidance; teacher final assessment |
| Portfolio | app.py, storage.py | Attempts, works and submissions; CSV export |
| Research | model.py, app.py | Synthetic tree model, metrics, test CSV |
