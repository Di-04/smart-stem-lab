# Smart STEM Lab
Smart технологияларды STEM жобалары арқылы оқытуға арналған прототип.
## Run
Install Python 3.11, then:
```
pip install -r requirements.txt
python model.py
python -m streamlit run app.py
```
Model uses synthetic data, independent train and test feature pairs. Render free hosting has ephemeral disk; use anonymous demo accounts, not real student records. Optional environment variables: TEACHER_PASSWORD, GEMINI_API_KEY, GEMINI_MODEL. Without Gemini credentials the assistant offers rule-based learning hints. The 3D lab is a browser simulation; headset mode is unverified.
