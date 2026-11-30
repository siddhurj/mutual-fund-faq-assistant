# Mutual Fund FAQ Assistant

**Product context:** Groww  
**AMC corpus:** SBI Mutual Fund  
**Purpose:** Facts-only mutual fund FAQ prototype using retrieval-augmented generation (RAG).

## What it does

- Accepts official SBI Mutual Fund PDFs (factsheets, SID and KIM).
- Extracts selectable PDF text with `pypdf`.
- Splits the text into overlapping chunks.
- Uses BM25 lexical retrieval to find relevant document passages.
- Streams Gemini's answer as it is generated.
- Tries Gemini 3.5 Flash-Lite first and falls back to Gemini 3.8 Flash on service errors. This avoids downloading a separate embedding model and is suitable for a small, controlled FAQ corpus.
- Uses Gemini to generate answers grounded in retrieved passages.
- Displays one source URL and the document date with each answer.
- Refuses investment recommendation questions.
- Warns users not to submit personal information.

## Scope

Initial scheme scope:
1. SBI Large Cap Fund (formerly SBI BlueChip Fund)
2. SBI Flexicap Fund
3. SBI ELSS Tax Saver Fund (formerly SBI Long Term Equity Fund)
4. SBI Small Cap Fund

Verify the current official scheme names and document versions before relying on scheme-specific facts.

## RAG architecture

1. Operator uploads an official PDF and supplies its exact public URL and document date.
2. `pypdf` extracts selectable text.
3. Text is split into overlapping chunks.
4. BM25 ranks chunks by lexical relevance to the question, expands common finance terms, and boosts passages that mention both the requested scheme and requested FAQ field.
5. The app selects passages from the highest-ranked source document.
6. Gemini 3.5 Flash-Lite is tried first with minimal thinking; Gemini 3.8 Flash is a backup. The SDK retries transient API errors with bounded backoff.
7. The app displays one source URL and the document date.

BM25 is a sparse lexical retrieval method, not a neural embedding model. It can miss paraphrases or terminology that does not overlap with the source text. For the milestone's small 15–25-page corpus, it provides a lightweight transparent RAG baseline.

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

Install:
```bash
pip install -r requirements.txt
```

Run:
```bash
streamlit run app.py
```

## Gemini API key

Create a key in Google AI Studio: https://aistudio.google.com/apikey

Paste the key into the password field in the app sidebar. Do not commit API keys to GitHub or share them in screenshots/messages.

## Deploy on Streamlit Community Cloud

1. Push this repository to GitHub.
2. Sign in to https://share.streamlit.io/ using GitHub.
3. Choose **Create app** and select this repository.
4. Set the main file path to `app.py`.
5. Deploy.
6. Enter your Gemini API key in the app sidebar.
7. Upload the latest official PDFs with the exact matching PDF URL and document date.

## Official source list

See `data/sources.csv`. Use only official SBI Mutual Fund, SEBI and AMFI sources. Verify each URL and document date before adding it to the production knowledge base. Scheme-specific TER, exit load, minimum SIP, riskometer and benchmark values must come from current scheme-specific official documents.

## Sample Q&A test plan

See `sample_qa.md`. The file contains test questions and expected behaviour, not pre-verified scheme figures. Run tests after uploading current official documents and verify every response against its displayed source.

## Disclaimer

> Facts-only. No investment advice. This assistant provides factual information from official public documents uploaded to its knowledge base. It does not recommend buying, selling, holding or switching any mutual fund. Mutual fund investments are subject to market risks. Read all scheme-related documents carefully.

## Known limitations

- Educational prototype, not a production financial service.
- BM25 is lexical retrieval; it may miss semantically related questions with little word overlap.
- Only uploaded and successfully extracted documents can support scheme-specific answers.
- Scanned/image-only PDFs are not supported because OCR is not included.
- The app currently cites one top-ranked source document for each generated answer.
- Streamlit Community Cloud local storage may reset; re-upload documents after a reset.
- Exact duplicate PDF chunks are deduplicated; re-uploading a same-named PDF replaces its prior indexed content.
- The app deduplicates exact repeated document chunks using the filename, source URL, date, page and text as a key.
- The app does not access Groww or SBI investor accounts.
- It does not calculate or compare returns.
- It does not collect PAN, Aadhaar, OTPs, account numbers, emails or phone numbers.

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
