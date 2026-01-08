import streamlit as st
import requests

# Set page configuration
st.set_page_config(page_title="AI Document Assistant", layout="wide")

st.title("📄 AI Knowledge Assistant (Groq + MongoDB)")
st.markdown("---")

# Backend API URL
BASE_URL = "http://127.0.0.1:8000"

# --- SIDEBAR: UPLOAD & FILE SELECTION ---
with st.sidebar:
    st.header("Upload Knowledge")
    uploaded_file = st.file_uploader("Choose a PDF or DOCX", type=["pdf", "docx", "txt"])
    
    if st.button("Index Document"):
        if uploaded_file:
            with st.spinner("Processing document..."):
                files = {"file": (uploaded_file.name, uploaded_file.getvalue())}
                response = requests.post(f"{BASE_URL}/upload", files=files)
                
                if response.status_code == 200:
                    data = response.json()
                    st.success(data.get("message"))
                    # Store the name of the most recently uploaded file in the session
                    st.session_state["current_filename"] = data.get("filename")
                else:
                    st.error(f"Upload failed: {response.text}")
        else:
            st.warning("Please select a file first.")

    st.markdown("---")
    # Display the file currently being targeted
    current_file = st.session_state.get("current_filename", "None (Searching all)")
    st.info(f"**Targeting File:** {current_file}")
    
    if st.button("Clear Chat History"):
        st.session_state.messages = []
        st.rerun()

# --- MAIN CHAT INTERFACE ---
st.subheader("Chat with your Documents")

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# React to user input
if prompt := st.chat_input("Ask a question about your documents..."):
    # Display user message
    st.chat_message("user").markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                # Get the filename from session state to filter the search
                target_file = st.session_state.get("current_filename")
                
                # Send the query AND the filename to the backend
                params = {"query": prompt}
                if target_file:
                    params["filename"] = target_file
                
                response = requests.get(f"{BASE_URL}/chat", params=params)
                
                if response.status_code == 200:
                    answer = response.json().get("answer")
                    st.markdown(answer)
                    st.session_state.messages.append({"role": "assistant", "content": answer})
                else:
                    st.error("Backend error. Check if Uvicorn is running.")
            except Exception as e:
                st.error(f"Connection Error: {e}")