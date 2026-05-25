import streamlit as st
import os
from chat import TechnicalDocGenerator

# =========================
# PAGE CONFIG
# =========================
st.set_page_config(
    page_title="AI Documentation Generator",
    page_icon="🤖",
    layout="wide"
)

# =========================
# SESSION STATE
# =========================
if "doc_generator" not in st.session_state:
    st.session_state.doc_generator = TechnicalDocGenerator()

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "document_processed" not in st.session_state:
    st.session_state.document_processed = False

# =========================
# CSS
# =========================
st.markdown("""
<style>

/* Main width */
.block-container {
    max-width: 100% !important;
    width: 100% !important;
    padding-left: 2rem !important;
    padding-right: 2rem !important;
}

/* Chat messages */
.stChatMessage {
    width: 100% !important;
    max-width: 100% !important;
}

/* Chat content */
.stChatMessageContent {
    width: 100% !important;
    max-width: 100% !important;
}

/* Markdown */
.stMarkdown {
    width: 100% !important;
    max-width: 100% !important;
}

/* Paragraphs */
p {
    word-break: normal !important;
    overflow-wrap: break-word !important;
    white-space: normal !important;
    line-height: 1.8 !important;
    font-size: 18px !important;
}

/* Buttons */
.stButton button {
    width: 100% !important;
    border-radius: 10px !important;
    height: 3rem !important;
    font-weight: 600 !important;
}

/* Code blocks */
pre {
    white-space: pre-wrap !important;
    overflow-x: auto !important;
}

</style>
""", unsafe_allow_html=True)

# =========================
# SIDEBAR
# =========================
with st.sidebar:

    st.title("📂 Upload Files")

    file_type = st.selectbox(
        "File Type",
        [
            "pdf",
            "docx",
            "txt",
            "py",
            "js",
            "java",
            "cpp",
            "html",
            "json"
        ]
    )

    uploaded_file = st.file_uploader(
        f"Choose a {file_type.upper()} file",
        type=[file_type]
    )

    if uploaded_file is not None:

        temp_file_path = f"temp_{uploaded_file.name}"

        with open(temp_file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())

        if st.button("🚀 Process Document"):

            actual_file_type = (
                "txt"
                if file_type in [
                    "py",
                    "js",
                    "java",
                    "cpp",
                    "html",
                    "json"
                ]
                else file_type
            )

            with st.spinner("Processing document..."):

                vectorstore = (
                    st.session_state.doc_generator
                    .process_document(
                        temp_file_path,
                        actual_file_type
                    )
                )

                if vectorstore:

                    st.session_state.document_processed = True
                    st.session_state.chat_history = []

                    st.success(
                        f"Processed: {uploaded_file.name}"
                    )

                else:
                    st.error("Failed to process document")

            os.remove(temp_file_path)

    if st.session_state.document_processed:

        st.success("✅ Ready")

        if st.button("🗑 Clear Database"):

            st.session_state.doc_generator.clear_database()

            st.session_state.document_processed = False
            st.session_state.chat_history = []

            st.rerun()

# =========================
# MAIN PAGE
# =========================
st.title("🤖 AI Documentation Generator")

st.markdown("""
Generate:
- API Documentation
- README.md
- Deployment Guides
- Codebase Documentation
""")

# =========================
# CHECK DOCUMENT
# =========================
if not st.session_state.document_processed:

    st.warning(
        "Please upload and process a file first."
    )

else:

    # =========================
    # CHAT HISTORY
    # =========================
    for message in st.session_state.chat_history:

        with st.chat_message(message["role"]):

            st.markdown(
                f"""
<div style="
width:100%;
max-width:100%;
padding:10px;
font-size:18px;
line-height:1.9;
word-wrap:break-word;
overflow-wrap:break-word;
white-space:normal;
">

{message["content"]}

</div>
""",
                unsafe_allow_html=True
            )

    # =========================
    # BUTTONS
    # =========================
    col1, col2, col3 = st.columns(3)

    # API DOCS
    with col1:

        if st.button("📘 Generate API Docs"):

            query = "Generate complete API documentation"

            st.session_state.chat_history.append({
                "role": "user",
                "content": query
            })

            with st.spinner("Generating API documentation..."):

                response = (
                    st.session_state.doc_generator
                    .generate_documentation(
                        query,
                        "api"
                    )
                )

                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": response
                })

                st.rerun()

    # README
    with col2:

        if st.button("📄 Generate README"):

            query = "Generate professional README.md"

            st.session_state.chat_history.append({
                "role": "user",
                "content": query
            })

            with st.spinner("Generating README..."):

                response = (
                    st.session_state.doc_generator
                    .generate_documentation(
                        query,
                        "readme"
                    )
                )

                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": response
                })

                st.rerun()

    # DEPLOYMENT
    with col3:

        if st.button("🚀 Deployment Guide"):

            query = "Generate deployment documentation"

            st.session_state.chat_history.append({
                "role": "user",
                "content": query
            })

            with st.spinner("Generating deployment guide..."):

                response = (
                    st.session_state.doc_generator
                    .generate_documentation(
                        query,
                        "deployment"
                    )
                )

                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": response
                })

                st.rerun()

    # =========================
    # CHAT INPUT
    # =========================
    query = st.chat_input(
        "Ask anything about the uploaded code..."
    )

    if query:

        st.session_state.chat_history.append({
            "role": "user",
            "content": query
        })

        with st.spinner("Generating response..."):

            response = (
                st.session_state.doc_generator
                .generate_documentation(
                    query,
                    "general"
                )
            )

            st.session_state.chat_history.append({
                "role": "assistant",
                "content": response
            })

            st.rerun()