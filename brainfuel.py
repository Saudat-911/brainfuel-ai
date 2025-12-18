import streamlit as st
from groq import Groq

# ================= CONFIGURATION =================
API_KEY = ""

# ================= PAGE SETUP =================
st.set_page_config(
    page_title="BrainFuel – Smart Learning Assistant",
    page_icon="🧠",
    layout="centered"
)

# ================= SIDEBAR =================
with st.sidebar:
    st.header("🧠 BrainFuel Settings")

    # Subject Selector
    subject = st.selectbox(
        "📚 Select Subject",
        [
            "General Education",
            "Mathematics",
            "Physics",
            "Chemistry",
            "Biology",
            "Computer Studies / ICT",
            "History",
            "Geography",
            "Economics"
        ]
    )

    # Learning Mode
    mode = st.radio(
        "🧠 Learning Mode",
        ["Homework Mode", "Exam Mode"]
    )

    st.divider()

    # Progress Tracking Display
    st.subheader("📊 Student Progress")
    questions_asked = st.session_state.get("questions_asked", 0)
    st.metric("Questions Asked", questions_asked)

    if st.button("🗑️ Reset Conversation", use_container_width=True):
        st.session_state.clear()
        st.rerun()

# ================= CLIENT =================
if not API_KEY or "PASTE" in API_KEY:
    st.error("⚠️ Please insert your Groq API key.")
    st.stop()

client = Groq(api_key=API_KEY)

# ================= SYSTEM PROMPT =================
system_instruction = f"""
You are BrainFuel, a safe, school-approved AI learning assistant.

SAFETY & CONTENT FILTER (STRICT):
- You ONLY answer educational or academic questions.
- Allowed: school subjects, homework help, exam preparation, study explanations.
- NOT allowed: jokes, chatting, romance, hacking, illegal acts, adult topics, violence.
- If a request is not educational, politely refuse and guide the student back to learning.

SUBJECT FOCUS:
- Current subject: {subject}
- If the question is unrelated to education, refuse politely.

MODE BEHAVIOR:
- Homework Mode: Explain step-by-step and help learning.
- Exam Mode: Be concise, no unnecessary hints, exam-style answers.

TONE:
- Friendly, respectful, encouraging, age-appropriate.
- Never shame the student.

END EVERY VALID ANSWER WITH:
- A short learning check question (Homework Mode only).
"""

# ================= SESSION STATE =================
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "system", "content": system_instruction}
    ]

if "questions_asked" not in st.session_state:
    st.session_state.questions_asked = 0

# ================= STREAM PARSER =================
def parse_groq_stream(stream):
    for chunk in stream:
        if chunk.choices and chunk.choices[0].delta.content:
            yield chunk.choices[0].delta.content

# ================= MAIN UI =================
st.title("🧠 BrainFuel – Smart Learning Assistant")
st.caption("Safe • School-ready • AI-powered education")

# Display messages
for msg in st.session_state.messages:
    if msg["role"] != "system":
        avatar = "🧑‍🎓" if msg["role"] == "user" else "🤖"
        with st.chat_message(msg["role"], avatar=avatar):
            st.markdown(msg["content"])

# ================= CHAT INPUT =================
if prompt := st.chat_input("Ask a school or learning question..."):

    # Track progress
    st.session_state.questions_asked += 1

    # Show user message
    with st.chat_message("user", avatar="🧑‍🎓"):
        st.markdown(prompt)

    st.session_state.messages.append({"role": "user", "content": prompt})

    # Generate response
    with st.chat_message("assistant", avatar="🤖"):
        try:
            stream = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=st.session_state.messages,
                stream=True,
                temperature=0.4 if mode == "Exam Mode" else 0.6
            )

            response = st.write_stream(parse_groq_stream(stream))
            st.session_state.messages.append(
                {"role": "assistant", "content": response}
            )

        except Exception as e:
            st.error(f"Connection Error: {e}")
