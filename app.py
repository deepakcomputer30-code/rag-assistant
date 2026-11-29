import streamlit as st
from rag import ingest_pdf, answer

st.set_page_config(page_title="Chat with your Documents", page_icon="📄")
st.title("📄 RAG Document Assistant")

with st.sidebar:
    st.header("Upload documents")
    files = st.file_uploader("PDF files", type="pdf", accept_multiple_files=True)
    if st.button("Process documents") and files:
        for f in files:
            n = ingest_pdf(f, f.name)
            st.success(f"{f.name}: {n} chunks stored")

if "history" not in st.session_state:
    st.session_state.history = []

for role, text in st.session_state.history:
    st.chat_message(role).write(text)

if question := st.chat_input("Ask a question about your documents"):
    st.chat_message("user").write(question)
    with st.spinner("Searching documents..."):
        reply, metas = answer(question)
    st.chat_message("assistant").write(reply)
    with st.expander("Sources used"):
        for m in metas:
            st.write(f"- {m['source']}, page {m['page']}")
    st.session_state.history += [("user", question), ("assistant", reply)]
