# 🧭 CareerCompass AI

An interactive AI/ML career guidance app built with **Python, Streamlit and scikit-learn**.
It helps students answer four questions: *Which role fits me? Is my resume good enough? What should I learn next? Am I interview-ready?*

## ✨ Features
| Page | What it does |
|------|--------------|
| 🎯 Career Predictor | Select your skills; an ML classifier predicts your best-fit roles with probabilities and charts |
| 📄 Resume Analyzer | Upload a PDF resume, compare with a job description or role, get an ATS score, missing skills and a checklist |
| 🗺️ Learning Roadmap | Personalised, trackable study plan with hour estimates, weekly timeline and downloadable Markdown |
| 🎤 Mock Interview | Randomised quizzes on Python, ML, Deep Learning, SQL and Web with instant explanations and progress chart |

## 🧠 How it works
- **Role prediction:** Random Forest and Logistic Regression are trained on 3,600 synthetic skill profiles generated from role definitions; the better model (by test accuracy) is used.
- **Resume analysis:** keyword/alias skill extraction + **TF-IDF cosine similarity** + ATS-style structure checks.
- **Roadmap:** missing skills are sorted by prerequisites and converted to weeks using your weekly study hours.

## 🚀 Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```
On Windows you can also double-click `run.bat`.

## 📁 Structure
```
app.py              # Streamlit UI (all pages)
core/data.py        # skills, roles, hours, aliases
core/model.py       # synthetic data + ML models
core/resume.py      # resume / job-description analysis
core/quiz_data.py   # interview question bank
.streamlit/config.toml
requirements.txt
```

## ⚠️ Limitations & future scope
- Predictions are guidance based on synthetic data, not a hiring decision.
- Future: real job-posting dataset, embedding-based skill matching, LLM feedback, user accounts.

## 👩‍💻 Author
Sowmiya · [GitHub](https://github.com/sowmiyanarasimhan7-tech)
