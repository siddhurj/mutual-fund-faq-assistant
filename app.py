import streamlit as st
from rag import ingest_pdf, prepare_answer, stream_answer, get_collection_count

st.set_page_config(page_title="Mutual Fund FAQ Assistant", page_icon="📘", layout="centered")
st.title("📘 Mutual Fund FAQ Assistant")
st.caption("Groww product context · SBI Mutual Fund knowledge base")
st.info("Facts-only. No investment advice. Answers are based on official public documents uploaded to this prototype.")

with st.sidebar:
    st.header("Knowledge base")
    st.write("Upload one official SBI Mutual Fund SID, KIM or factsheet PDF at a time. Enter the exact public URL of that PDF and its document date.")
    api_key = st.text_input("Gemini API key", type="password", help="Used only for this session. Never share or commit this key.")
    uploaded_files = st.file_uploader("Upload official PDF documents", type=["pdf"], accept_multiple_files=True)
    source_url = st.text_input("Official source URL", placeholder="https://www.sbimf.com/.../document.pdf")
    doc_date = st.text_input("Document date / effective date", placeholder="e.g. October 2026")

    if st.button("Add uploaded PDFs to knowledge base", use_container_width=True):
        if not uploaded_files:
            st.warning("Choose at least one PDF first.")
        elif not source_url.strip().startswith("https://"):
            st.warning("Enter the exact official HTTPS URL for the PDF.")
        elif not doc_date.strip():
            st.warning("Enter the date printed on the PDF or its effective date.")
        else:
            total, errors = 0, []
            with st.spinner("Extracting PDF text and indexing it..."):
                for uploaded in uploaded_files:
                    try:
                        total += ingest_pdf(uploaded.getvalue(), uploaded.name, source_url.strip(), doc_date.strip())
                    except Exception as exc:
                        errors.append(f"{uploaded.name}: {exc}")
            if total:
                st.success(f"Indexed {total} text chunks. Knowledge base total: {get_collection_count()}.")
            for error in errors:
                st.error(error)

    st.metric("Indexed text chunks", get_collection_count())
    st.caption("Duplicate chunks are removed automatically. Streamlit Cloud local storage can reset after a restart; re-upload PDFs if the index resets.")

st.subheader("Welcome!")
st.write("Ask factual questions about SBI Mutual Fund schemes, scheme costs, risk labels, benchmarks and statement guidance.")

for example in [
    "What is the exit load of SBI ELSS Tax Saver Fund?",
    "What is the benchmark of SBI Flexicap Fund?",
    "How can I download my consolidated account statement?",
]:
    if st.button(example, use_container_width=True):
        st.session_state["question_to_ask"] = example

question = st.chat_input("Ask a mutual fund facts question...")
if not question and "question_to_ask" in st.session_state:
    question = st.session_state.pop("question_to_ask")

if question:
    sensitive_terms = ["aadhaar", "otp", "pan", "passport", "account number", "phone number", "email address"]
    if any(term in question.lower() for term in sensitive_terms):
        st.warning("Please don't share personal or sensitive information. This assistant does not need PAN, Aadhaar, OTPs, account numbers, emails or phone numbers.")
    elif not api_key:
        st.error("Enter your Gemini API key in the sidebar to generate an answer.")
    else:
        with st.chat_message("user"):
            st.write(question)
        with st.chat_message("assistant"):
            prepared = prepare_answer(question)
            if "static_answer" in prepared:
                st.write(prepared["static_answer"])
            else:
                try:
                    st.write_stream(stream_answer(prepared["prompt"], api_key))
                except Exception as exc:
                    st.error(
                        "The Gemini service is temporarily unavailable on both configured models. "
                        "Your PDF is still indexed; please try the question again later. "
                        f"Technical detail: {type(exc).__name__}: {exc}"
                    )
            if prepared.get("source_url"):
                st.markdown(f"**Source:** [{prepared.get('source_name', 'Official source')}]({prepared['source_url']})")
                st.caption(f"Last updated from sources: {prepared.get('document_date', 'Date not supplied')}")

st.divider()
st.caption("Disclaimer: This assistant provides factual information only and does not provide investment advice. Mutual fund investments are subject to market risks. Read all scheme-related documents carefully.")
