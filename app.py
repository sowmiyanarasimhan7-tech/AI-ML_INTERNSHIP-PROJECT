import streamlit as st
from google import genai

st.set_page_config(page_title="AI Study Buddy", page_icon="📚", layout="centered")
st.title("📚 AI Study Buddy")
st.caption("An AI-powered learning assistant built with Python, Streamlit and Gemini.")

st.info("Use this app to understand a topic, summarize notes, or practise with a short quiz. Verify important information with your class materials.")

with st.sidebar:
    st.header("Setup")
    api_key = st.text_input("Gemini API key", type="password",
                            help="Used for this session only. Do not share or upload it.")
    st.caption("The app does not save your API key.")

mode = st.radio("What would you like help with?",
                ["Explain a topic", "Summarize notes", "Create a quiz"],
                horizontal=True)
topic = st.text_input("Topic or subject", placeholder="Example: Photosynthesis")
details = st.text_area("Notes or extra instructions (optional)")
level = st.selectbox("Learning level", ["Beginner", "School student", "College student"])

if st.button("✨ Generate", type="primary", use_container_width=True):
    if not api_key.strip():
        st.warning("Enter your Gemini API key in the sidebar.")
    elif not topic.strip():
        st.warning("Please enter a topic first.")
    else:
        if mode == "Explain a topic":
            prompt = f"Explain {topic} for a {level} in simple language. Use headings, one example and a short recap. {details}"
        elif mode == "Summarize notes":
            prompt = f"Summarize these notes for a {level}. Use concise bullet points, explain key terms and give 3 takeaways. Topic: {topic}. Notes: {details}"
        else:
            prompt = f"Create a 5-question practice quiz about {topic} for a {level}. Include multiple-choice and short-answer questions, then provide an answer key at the end."

        try:
            with st.spinner("Generating your study material..."):
                client = genai.Client(api_key=api_key.strip())
                response = client.models.generate_content(
                    model="gemini-3.8-flash",
                    contents=prompt
                )
            st.subheader("Your study result")
            st.markdown(response.text or "No text was returned. Please try again.")
        except Exception as error:
            st.error("The AI request could not be completed. Check your connection, API key and model access.")
            st.caption("Technical details:")
            st.code(str(error))

st.divider()
st.markdown("**Module 05 – AI Tools & Mini Project**")
