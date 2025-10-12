import streamlit as st

st.markdown(
    '<meta name="google-site-verification" content="fKXxJI_IajF4xQRJIL0HEX_gY9V2aJmR9T0TWNkVXHY" />',
    unsafe_allow_html=True
)






import streamlit as st
from groq import Groq
from dotenv import load_dotenv
import os
import chardet 
import PyPDF2
from docx import Document
import pandas as pd

# Load environment variables
load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# Initialize Groq client
client = Groq(api_key=GROQ_API_KEY)

# ---------- Streamlit Page Settings ----------
st.set_page_config(
    page_title="🤖 LLM Agent - Groq",
    page_icon="💬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------- Sidebar ----------
st.sidebar.title("⚙️ Agent Settings")

# Model selection
model_choice = st.sidebar.selectbox(
    "Choose LLM Model",
    ["llama-3.1-8b-instant", "llama3-70b-8192"],
    help="Pick a model — 8B is faster, 70B is smarter."
)

# System prompt customization
default_system_prompt = "You are a helpful and knowledgeable AI assistant."
system_prompt = st.sidebar.text_area(
    "🧠 System Prompt",
    value=default_system_prompt,
    help="This defines the assistant's personality and behavior."
)

# Clear conversation button
if st.sidebar.button("🧼 Clear Chat"):
    st.session_state["messages"] = []
    st.rerun()

# Download conversation as text
if "messages" in st.session_state and len(st.session_state["messages"]) > 0:
    chat_text = "\n\n".join(
        [f"{msg['role'].upper()}: {msg['content']}" for msg in st.session_state["messages"]]
    )
    st.sidebar.download_button(
        label="💾 Download Chat",
        data=chat_text,
        file_name="conversation.txt",
        mime="text/plain"
    )

# File upload
uploaded_file = st.sidebar.file_uploader(
    "📎 Upload a text file",
    type=["txt", "md"],
    help="You can upload a .txt or .md file for the agent to analyze."
)
file_content = None
# # Read raw bytes
# raw_bytes = uploaded_file.read()

# # Try to detect encoding automatically
# detected = chardet.detect(raw_bytes)
# encoding = detected["encoding"] or "utf-8"

# try:
#     file_content = raw_bytes.decode(encoding)
#     st.sidebar.success(f"✅ File uploaded (detected encoding: {encoding})")
# except UnicodeDecodeError:
#     # Fallback to latin-1 if all else fails
#     file_content = raw_bytes.decode("latin-1")
#     st.sidebar.warning("⚠️ Used fallback decoding (latin-1). Some characters may not display correctly.")
if uploaded_file:
    file_ext = uploaded_file.name.split(".")[-1].lower()

    try:
        if file_ext in ["txt", "md"]:
            raw_bytes = uploaded_file.read()
            detected = chardet.detect(raw_bytes)
            encoding = detected["encoding"] or "utf-8"
            try:
                file_content = raw_bytes.decode(encoding)
                st.sidebar.success(f"✅ Text file uploaded (detected encoding: {encoding})")
            except UnicodeDecodeError:
                file_content = raw_bytes.decode("latin-1")
                st.sidebar.warning("⚠️ Used fallback decoding (latin-1). Some characters may not display correctly.")
        
        elif file_ext == "pdf":
            reader = PyPDF2.PdfReader(uploaded_file)
            file_content = "\n".join([page.extract_text() or "" for page in reader.pages])
            st.sidebar.success("✅ PDF uploaded successfully")
        
        elif file_ext == "docx":
            doc = Document(uploaded_file)
            file_content = "\n".join([para.text for para in doc.paragraphs])
            st.sidebar.success("✅ DOCX uploaded successfully")
        
        elif file_ext == "csv":
            df = pd.read_csv(uploaded_file)
            file_content = df.to_string(index=False)
            st.sidebar.success("✅ CSV uploaded successfully")
        
        else:
            st.sidebar.warning("⚠️ Unsupported file type")
            file_content = None

    except Exception as e:
        st.sidebar.error(f"❌ Failed to read file: {str(e)}")
        file_content = None

# ---------- Main Chat UI ----------
st.title("🤖 LLM Agent using Groq + Streamlit")
st.write("🚀 Ask anything below — powered by Groq LLaMA 3.1 (Free & Fast)")

if "messages" not in st.session_state:
    st.session_state["messages"] = []

# Display previous messages
for msg in st.session_state["messages"]:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Chat input
prompt = st.chat_input("Type your question here...")

if prompt or file_content:
    if file_content:
        prompt = f"{prompt}\n\nAlso, analyze this file content:\n\n{file_content}"

    # Save user message
    st.session_state["messages"].append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Generate AI response
    with st.chat_message("assistant"):
        placeholder = st.empty()
        full_response = ""

        response = client.chat.completions.create(
            model=model_choice,
            messages=[
                {"role": "system", "content": system_prompt},
                *st.session_state["messages"]
            ],
            stream=True,
        )

        for chunk in response:
            content = getattr(chunk.choices[0].delta, "content", "")
            if content:
                full_response += content
                placeholder.markdown(full_response + "▌")

        placeholder.markdown(full_response)

    # Save assistant response
    st.session_state["messages"].append({"role": "assistant", "content": full_response})

# ---------- Footer ----------
st.markdown(
    """
    <hr>
    <div style="text-align: center; opacity: 0.6;">
        Built with ❤️ using <b>Streamlit</b> + <b>Groq</b> | Model: LLaMA 3.1
    </div>
    """,
    unsafe_allow_html=True
)
