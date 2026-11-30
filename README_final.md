# Mutual Fund FAQ Assistant

**Product context:** Groww  
**AMC:** SBI Mutual Fund  
**Project type:** Facts-only FAQ assistant using retrieval-augmented generation (RAG)

## 1. Project overview

This prototype answers factual questions about selected SBI Mutual Fund schemes using official public documents and investor-education sources. It is intended for retail users and support/content teams who need concise answers to recurring scheme questions.

The assistant is **facts-only**. It does not recommend buying, selling, holding or switching investments, and it does not calculate or compare scheme returns.

## 2. Scope

### Product selected
Groww

### AMC selected
SBI Mutual Fund

### Schemes in scope
1. SBI Large Cap Fund
2. SBI Flexicap Fund
3. SBI ELSS Tax Saver Fund
4. SBI Small Cap Fund

### FAQ categories
- Expense ratio / Total Expense Ratio (TER), distinguishing Direct and Regular plans where the source does
- Exit load and applicable holding period
- Minimum SIP and investment conditions
- ELSS statutory lock-in period
- Scheme riskometer
- Benchmark index
- General account statement and capital-gains statement guidance

## 3. Source policy and corpus

The source register is `data/sources.csv` and contains 25 unique official SBI Mutual Fund, SEBI and AMFI URLs.

Only official public sources are permitted:
- SBI Mutual Fund factsheets, Scheme Information Documents (SID), Key Information Memoranda (KIM), official scheme pages and investor-service disclosures
- SEBI investor education and regulatory pages/documents
- AMFI investor service and TER disclosure pages

**Source freshness rule:** Scheme-specific values that can change (for example, TER, exit load, minimum SIP and riskometer) must be checked against the latest applicable official scheme document or disclosure. The app displays the document date entered at upload time. The operator must enter the date printed on that exact uploaded document—not the date of another factsheet.

The source register distinguishes documents uploaded to the prototype from general reference pages that are listed but not yet ingested. Do not claim that a reference page is searchable until its content has actually been added to the knowledge base.

## 4. How the RAG assistant works

1. The operator uploads an official PDF and supplies the direct public source URL and document date.
2. `pypdf` extracts selectable text from the PDF.
3. The text is divided into overlapping chunks.
4. A local BM25 lexical-retrieval function ranks chunks against a user's question. Finance-related terms are expanded (for example, “TER” and “expense ratio”; “lock-in” and “lock in”), and scheme/FAQ-term matches receive additional weight.
5. The assistant selects retrieved passages from the best-matching source document.
6. Gemini generates a concise answer using only those retrieved passages. A lighter model is tried first, with a second model as fallback; transient service errors are retried.
7. The app displays one official source URL and the document date stored with the retrieved PDF.

BM25 is a lightweight lexical retrieval method. It does not use neural embeddings; it may miss paraphrases or terminology that does not overlap with the document text. This is an intentionally small-corpus prototype.

## 5. Technology stack

- Python
- Streamlit
- Google Gemini API (`google-genai`)
- BM25 retrieval implemented in Python
- pypdf for PDF text extraction
- GitHub for source control
- Streamlit Community Cloud for hosting

## 6. Project structure

```text
mutual-fund-faq-assistant/
├── app.py
├── rag.py
├── requirements.txt
├── README.md
├── sample_qa.md
├── .gitignore
└── data/
    ├── sources.csv
    └── documents/
```

The runtime knowledge index is stored locally under `data/knowledge_base.json` and is excluded from GitHub. Uploaded PDFs should not be committed to this public repository unless their distribution and licensing permissions have been checked.

## 7. Local setup

Requires Python 3.10 or newer.

Create and activate a virtual environment:

```bash
python -m venv .venv
```

Windows:
```bash
.venv\Scripts\activate
```

macOS/Linux:
```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the app:

```bash
streamlit run app.py
```

Open the local URL printed in the terminal (usually `http://localhost:8501`).

## 8. Gemini API key

Create an API key in Google AI Studio:

https://aistudio.google.com/apikey

Enter the key in the password field in the Streamlit app sidebar. Do not commit the API key to GitHub or include it in screenshots, documents or messages.

The app uses the Gemini API for answer generation. Availability, rate limits and latency depend on Google's service and the user's API project.

## 9. Deploy on Streamlit Community Cloud

1. Push the project repository to GitHub.
2. Sign in to https://share.streamlit.io/ using GitHub.
3. Create an app and select this repository.
4. Set the main file path to `app.py`.
5. Deploy the app.
6. Enter the Gemini API key in the app sidebar.
7. Upload current official PDFs, one at a time, with their exact direct PDF URL and the date printed in each document.

Streamlit Community Cloud's local storage can reset after an app restart or rebuild. If the indexed knowledge base is lost, upload the official PDFs again. Do not assume a previously visible chunk count guarantees persistence.

## 10. Testing

The observed test cases and responses are recorded in `sample_qa.md`.

Before final submission:
- Ask at least five factual questions and capture each answer with its source link.
- Check that the source URL opens the exact official document used.
- Check that the displayed date matches the uploaded document's cover/effective date.
- Confirm the expense-ratio answer distinguishes Direct and Regular plans where applicable.
- Confirm the benchmark is reproduced exactly, including “(TRI)” where the official source includes it.
- Confirm the answer is no more than three sentences.
- Confirm an investment-advice question is politely refused.

## 11. Privacy and safety

- Do not ask users to enter PAN, Aadhaar, OTPs, bank/account numbers, phone numbers or email addresses.
- Do not store personal information.
- Do not provide investment, portfolio, buy/sell/hold/switch recommendations.
- Do not calculate or compare investment returns.
- If the uploaded documents do not support a fact, the assistant should say that it could not find the information rather than guess.

## 12. Disclaimer

> Facts-only. No investment advice. This assistant provides factual information from official public documents uploaded to its knowledge base. It does not recommend buying, selling, holding or switching any mutual fund. Mutual fund investments are subject to market risks. Read all scheme-related documents carefully.

## 13. Known limitations

- This is an educational prototype, not a production financial service.
- BM25 is lexical retrieval and can miss semantically similar wording.
- Only uploaded and successfully extracted documents can support scheme-specific answers.
- Scanned/image-only PDFs are not supported because OCR is not included.
- The app displays one source document link per answer; questions requiring multiple documents may need a future multi-source citation design.
- Scheme-specific information may become outdated. The source date shown is the upload metadata entered by the operator.
- The Gemini API can be unavailable, rate-limited or slow. The app retries transient failures and tries a backup model, but service availability is not guaranteed.
- The app does not access Groww or SBI investor accounts.
- The app does not collect personal information or process transactions.

## 14. Repository and prototype

- GitHub repository: https://github.com/siddhurj/mutual-fund-faq-assistant
- Streamlit prototype: https://mutual-fund-faq-assistant-gw2djg2jyebnhzhmafs2rg.streamlit.app/
