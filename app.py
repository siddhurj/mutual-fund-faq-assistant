import os
import streamlit as st
from pathlib import Path
from rag import ingest_pdf, answer_question, get_collection_count

st.set_page_config(page_title="Mutual Fund FAQ Assistant", page_icon="📘", layout="centered")

st.title("📘 Mutual Fund FAQ Assistant")
st.caption("Groww product context · SBI Mutual Fund knowledge base")
st.info("Facts-only. No investment advice. Answers are based on the official documents uploaded to this prototype.")

with st.sidebar:
    st.header("Knowledge base")
    st.write("Upload official SBI Mutual Fund SID/KIM/factsheet PDFs. Add the exact official source URL and document date for each file.")
    api_key = st.text_input("Gemini API key", type="password", help="Used only for this session. Do not paste PAN, Aadhaar, OTP, bank details, email or phone numbers.")
    uploaded = st.file_uploader("Upload official PDF documents", type=["pdf"], accept_multiple_files=True)
    source_url = st.text_input("Official source URL", placeholder="https://www.sbimf.com/...")
    doc_date = st.text_input("Document date / effective date", placeholder="e.g. October 2026")
    if st.button("Add uploaded PDFs to knowledge base", use_container_width=True):
        if not uploaded:
            st.warning("Upload at least one PDF.")
        elif not source_url.strip().startswith("https://"):
            st.warning("Enter the official HTTPS source URL for the uploaded document.")
        else:
            total = 0
            for f in uploaded:
                try:
                    total += ingest_pdf(f.getvalue(), f.name, source_url.strip(), doc_date.strip() or "Date not supplied")
                except Exception as e:
                    st.error(f"Could not process {f.name}: {e}")
            st.success(f"Added {total} text chunks. Knowledge base now contains {get_collection_count()} chunks.")
    st.caption(f"Indexed text chunks: {get_collection_count()}")
    st.caption("Prototype note: Streamlit Cloud local storage can reset. Re-upload documents after a restart unless you configure persistent storage.")

st.subheader("Welcome!")
st.write("Ask factual questions about SBI Mutual Fund schemes, scheme costs, risk labels, benchmarks and statement guidance.")

examples = [
    "What is the exit load of SBI ELSS Tax Saver Fund?",
    "What is the benchmark of SBI Flexicap Fund?",
    "How can I download my consolidated account statement?"
]
cols = st.columns(1)
for q in examples:
    if st.button(q, use_container_width=True):
        st.session_state["question"] = q

question = st.chat_input("Ask a mutual fund facts question...")
if "question" in st.session_state and not question:
    question = st.session_state.pop("question")

if question:
    if any(x in question.lower() for x in ["pan", "aadhaar", "otp", "account number", "phone number", "email address"]):
        st.warning("Please don't share personal or sensitive information. This assistant does not need PAN, Aadhaar, OTPs, account numbers, email addresses or phone numbers.")
    elif not api_key:
        st.error("Add your Gemini API key in the sidebar to generate an answer.")
    else:
        with st.chat_message("user"):
            st.write(question)
        with st.chat_message("assistant"):
            with st.spinner("Checking the official source documents..."):
                result = answer_question(question, api_key)
            st.write(result["answer"])
            if result.get("source_url"):
                st.markdown(f"**Source:** [{result.get('source_name', 'Official source')}]({result['source_url']})")
                st.caption(f"Last updated from sources: {result.get('document_date', 'Date not supplied')}")
            elif result.get("refused"):
                st.caption("Facts-only assistant · No investment advice")
            else:
                st.caption("No source link was returned because no supporting official document was found.")
st.divider()
st.caption("Disclaimer: This assistant provides factual information only and does not provide investment advice. Mutual fund investments are subject to market risks. Read all scheme-related documents carefully.")
