# Mutual Fund FAQ Assistant

**Product context:** Groww  
**AMC corpus:** SBI Mutual Fund  
**Purpose:** Facts-only FAQ prototype using retrieval-augmented generation (RAG).

## What it does

- Answers factual questions from official SBI Mutual Fund PDFs uploaded by the operator.
- Retrieves relevant text chunks using ChromaDB.
- Uses the Gemini API to write a concise answer grounded in retrieved excerpts.
- Displays one source link and the document date for each grounded answer.
- Refuses investment recommendation questions.
- Warns users not to submit personal information.

## Scope

Initial scheme scope:
1. SBI Large Cap Fund (previously SBI BlueChip Fund)
2. SBI Flexicap Fund
3. SBI ELSS Tax Saver Fund (previously SBI Long Term Equity Fund)
4. SBI Small Cap Fund

**Important:** The repository contains a starter official source list, not a claim that every scheme's latest SID/KIM has already been ingested. Upload current scheme documents and verify each document's effective date before using the chatbot for a demo. The app does not treat a general educational page as proof of a scheme-specific value.

## Architecture

1. Operator uploads an official PDF and supplies its exact public URL and document date.
2. `pypdf` extracts text from the PDF.
3. Text is split into overlapping chunks.
4. ChromaDB stores the chunks and metadata.
5. A user asks a question.
6. ChromaDB retrieves the most relevant chunks.
7. Gemini generates a maximum-three-sentence answer from those chunks.
8. The app displays one source URL and the uploaded document date.

## Run locally

Requires Python 3.10 or newer.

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

Install packages:
```bash
pip install -r requirements.txt
```

Run:
```bash
streamlit run app.py
```

Open the local URL shown in the terminal, usually `http://localhost:8501`.

## Gemini API key

Create a Gemini API key in Google AI Studio: https://aistudio.google.com/apikey

For this beginner prototype, paste the key into the password field in the app sidebar for the current session. Do not commit API keys to GitHub. For deployment, use Streamlit Community Cloud Secrets if you later adapt the app to read a stored secret.

## Deploy on Streamlit Community Cloud

1. Push this repository to GitHub.
2. Sign in to https://share.streamlit.io/ using GitHub.
3. Choose **Create app** and select this repository.
4. Set the main file path to `app.py`.
5. Deploy.
6. Add a Gemini API key in the app sidebar.

## Official source list

See `data/sources.csv`. Sources are official SBI Mutual Fund, SEBI or AMFI pages/documents. Always confirm the latest version before relying on time-sensitive scheme facts such as TER, exit load, minimum SIP and riskometer.

## Sample Q&A test plan

See `sample_qa.md`. Do not treat the sample questions as verified answers. Expected answers must be generated after uploading the relevant current official document and checking its cited source.

## Disclaimer

> Facts-only. No investment advice. This assistant provides general factual information from the official public documents uploaded to its knowledge base. It does not recommend buying, selling, holding or switching any mutual fund. Mutual fund investments are subject to market risks. Read all scheme-related documents carefully.

## Known limitations

- This is an educational prototype, not a production financial service.
- Answer quality depends on the documents uploaded by the operator and their freshness.
- Scanned/image-only PDFs may not yield extractable text; OCR is not included.
- The app currently selects one top-ranked retrieved chunk's source URL for citation. Review multi-source questions carefully.
- The local ChromaDB directory is ephemeral on many hosted deployments. Re-upload documents after a restart unless persistent storage is configured.
- The app does not access Groww accounts or SBI investor accounts.
- The app does not calculate returns or provide investment recommendations.
- The app does not collect PAN, Aadhaar, OTPs, account numbers, email addresses or phone numbers.
- This starter project should be tested before submission; it is not a guarantee of correctness.

## Project structure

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
