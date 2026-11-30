# Module 05 – AI Tools & Mini Project

## Project: AI Study Buddy

AI Study Buddy is a beginner-friendly AI-powered study assistant built with Python, Streamlit and Google's Gemini API.

### Module objectives covered
1. Explore a generative AI tool (Gemini).
2. Demonstrate how AI can assist with learning, summarizing and practice.
3. Build a simple AI-powered application.
4. Document the project and share the learning experience.

### Features
- Explain a topic in beginner-friendly language.
- Summarize notes into key points.
- Generate a five-question practice quiz with an answer key.
- Adjust responses for a selected learning level.
- Simple web interface using Streamlit.

### Technologies
- Python
- Streamlit
- Google Gen AI Python SDK (`google-genai`)
- Gemini

### Project structure
```text
Module-05-AI-Tools-Mini-Project/
├── app.py
├── requirements.txt
├── README.md
└── .gitignore
```

### Setup and run

1. Install Python 3.10 or later.
2. Open a terminal in this project folder.
3. Install the packages:

```bash
py -m pip install -r requirements.txt
```

If `py` is unavailable, use `python -m pip install -r requirements.txt`.

4. Start the app:

```bash
py -m streamlit run app.py
```

Or use `python -m streamlit run app.py`.

5. The app opens in your browser. Enter an eligible Gemini API key in the sidebar, select a task, enter a topic and click **Generate**.

### API key safety
The app accepts the key through a password field and does not write it to a file. Never put an API key in `app.py`, README files, screenshots, or GitHub commits. API access and account eligibility are subject to Google's current terms and age requirements. Follow those requirements and ask a parent/guardian for help if needed. Do not bypass age or account restrictions.

### Learning outcome
This project demonstrates how a Python application can collect user input, send a prompt to a generative AI service, handle the generated response, and display useful learning content.

### Responsible use
AI-generated information can be incorrect. Verify important facts with reliable learning materials and do not enter private or sensitive information.
