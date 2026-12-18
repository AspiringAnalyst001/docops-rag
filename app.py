import sys
sys.path.append("src")

import streamlit as st
from docops.rag import answer

st.title("DocOps: MLflow docs assistant")

if question := st.chat_input("Ask about MLflow"):
    st.chat_message("user").write(question)
    with st.spinner("Searching the docs..."):
        reply = answer(question)
    st.chat_message("assistant").write(reply)