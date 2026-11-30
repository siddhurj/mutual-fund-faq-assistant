# Mutual Fund FAQ Assistant

**Product selected:** Groww  
**AMC selected:** SBI Mutual Fund  
**Project:** Facts-only mutual fund FAQ assistant using retrieval-augmented generation (RAG)

## 1. Project overview

This prototype answers factual questions about selected SBI Mutual Fund schemes using official public documents. It is designed for retail users and support/content teams who need concise answers to recurring mutual-fund questions.

The assistant is facts-only. It does not recommend buying, selling, holding or switching investments and does not calculate or compare scheme returns.

## 2. Scope

### Schemes covered
1. SBI Large Cap Fund
2. SBI Flexicap Fund
3. SBI ELSS Tax Saver Fund
4. SBI Small Cap Fund

### Supported FAQ categories
- Expense ratio / Total Expense Ratio (TER), distinguishing Direct and Regular plans where the source does
- Exit load and applicable holding period
- Minimum SIP and investment conditions
- ELSS statutory lock-in period
- Scheme riskometer
- Benchmark index
- General account statement and capital-gains statement guidance

## 3. Source list and corpus status

The source register contains **25 unique official URLs** from SBI Mutual Fund, SEBI and AMFI. The detailed machine-readable list is in [`data/sources.csv`](data/sources.csv).

**Indexing status:** The prototype's PDF knowledge base has received nine SBI scheme PDFs (the October 2026 consolidated factsheet plus SID/KIM documents for the four selected schemes). The other 16 URLs are official reference links in the source register but are **not yet ingested into the PDF retrieval index**. Therefore, do not claim that all 25 URLs are searchable by the chatbot.

Source freshness rule: use the exact date printed on the document that supports the answer. Time-sensitive facts such as TER, exit load, minimum SIP and riskometer must be checked against the latest applicable official scheme document, factsheet, addendum or TER disclosure.

### Complete source list (25 official URLs)

| ID | Official source | Publisher | Scope / purpose | URL | Status |
|---|---|---|---|---|---|
| SRC-01 | SBI All Schemes Factsheet – October 2026 | SBI Mutual Fund | Expense ratio/BER-TER snapshot, benchmark, riskometer, exit load, minimum SIP and scheme details | [Official link](https://www.sbimf.com/docs/default-source/scheme-factsheets/all-sbimf-schemes-factsheet-october-2026.pdf) | PDF uploaded |
| SRC-02 | SBI Large Cap Fund – Scheme Information Document (SID) | SBI Mutual Fund | Scheme objective, risk, benchmark, minimum application, load structure and scheme terms | [Official link](https://www.sbimf.com/docs/default-source/sif-forms/sid---sbi-large-cap-fund-%28formerly-known-as-bluechip-fund%29.pdf) | PDF uploaded |
| SRC-03 | SBI Large Cap Fund – Key Information Memorandum (KIM) | SBI Mutual Fund | Scheme summary, riskometer, benchmark and key terms | [Official link](https://www.sbimf.com/docs/default-source/sif-forms/kim---sbi-large-cap-fund-%28formerly-known-as-bluechip-fund%29.pdf) | PDF uploaded |
| SRC-04 | SBI Flexicap Fund – Scheme Information Document (SID) | SBI Mutual Fund | Scheme objective, benchmark, riskometer, minimum application and scheme terms | [Official link](https://www.sbimf.com/docs/default-source/sif-forms/sid---sbi-flexicap-fund.pdf) | PDF uploaded |
| SRC-05 | SBI Flexicap Fund – Key Information Memorandum (KIM) | SBI Mutual Fund | Scheme summary, riskometer, benchmark and key terms | [Official link](https://www.sbimf.com/docs/default-source/sif-forms/kim---sbi-flexicap-fund.pdf) | PDF uploaded |
| SRC-06 | SBI ELSS Tax Saver Fund – Scheme Information Document (SID) | SBI Mutual Fund | ELSS lock-in, riskometer, benchmark, load structure and scheme terms | [Official link](https://www.sbimf.com/docs/default-source/sif-forms/sid---sbi-elss-tax-saver-fund.pdf) | PDF uploaded |
| SRC-07 | SBI ELSS Tax Saver Fund – Key Information Memorandum (KIM) | SBI Mutual Fund | Scheme summary, lock-in, riskometer and benchmark | [Official link](https://www.sbimf.com/docs/default-source/sif-forms/kim---sbi-elss-tax-saver-fund-%28formerly-known-as-sbi-long-term-equity-fund%29.pdf) | PDF uploaded |
| SRC-08 | SBI Small Cap Fund – Scheme Information Document (SID) | SBI Mutual Fund | Scheme objective, benchmark, riskometer, exit load and scheme terms | [Official link](https://www.sbimf.com/docs/default-source/sif-forms/sid---sbi-small-cap-fund.pdf) | PDF uploaded |
| SRC-09 | SBI Small Cap Fund – Key Information Memorandum (KIM) | SBI Mutual Fund | Scheme summary, riskometer, benchmark and key terms | [Official link](https://www.sbimf.com/docs/default-source/sif-forms/kim---sbi-small-cap-fund.pdf) | PDF uploaded |
| SRC-10 | SBI Mutual Fund – Offer Document / SID / KIM Repository | SBI Mutual Fund | Canonical location to locate current SID/KIM and offer documents | [Official link](https://www.sbimf.com/offer-document-sid-kim) | Reference only; not indexed |
| SRC-11 | SBI Mutual Fund – Factsheets Repository | SBI Mutual Fund | Monthly factsheets and scheme-level information | [Official link](https://www.sbimf.com/factsheets) | Reference only; not indexed |
| SRC-12 | SBI Mutual Fund – Total Expense Ratio Disclosure | SBI Mutual Fund | Scheme-level TER/BER disclosures; use selected period and plan where available | [Official link](https://www.sbimf.com/total-expense-ratio-of-mutual-fund-schemes) | Reference only; not indexed |
| SRC-13 | SBI Mutual Fund – Ways to Invest / Get Your Statement of Account | SBI Mutual Fund | Instructions for finding Account Statement, Capital Gains Statement and Smart Statement | [Official link](https://www.sbimf.com/ways-to-invest) | Reference only; not indexed |
| SRC-14 | SBI ELSS Tax Saver Fund – Official Scheme Page | SBI Mutual Fund | ELSS description and three-year lock-in overview; downloads linked from official page | [Official link](https://www.sbimf.com/campaign/sbi-elss-tax-saver-fund) | Reference only; not indexed |
| SRC-15 | SBI Mutual Fund – SIP Calculator FAQs | SBI Mutual Fund | General meaning and operation of SIP; not a substitute for scheme-specific minimum SIP rules | [Official link](https://www.sbimf.com/financial-planning-calculators/sip-calculator) | Reference only; not indexed |
| SRC-16 | AMFI – Download Consolidated Account Statement (CAS) | AMFI | How investors can request/view e-CAS through CAMS, KFintech and MF Central | [Official link](https://www.amfiindia.com/online-center/download-cas) | Reference only; not indexed |
| SRC-17 | AMFI – Investor Service FAQs | AMFI | Folio number, account statement and investor-service FAQs | [Official link](https://www.amfiindia.com/investor/become-mf-distributor?zoneName=InvestorService) | Reference only; not indexed |
| SRC-18 | AMFI – Total Expense Ratio of Mutual Fund Schemes | AMFI | Monthly/period-specific TER data by mutual fund and scheme | [Official link](https://www.amfiindia.com/ter-of-mf-schemes) | Reference only; not indexed |
| SRC-19 | AMFI – Expense Ratio Explained | AMFI | Definition and explanation of Total Expense Ratio (TER) | [Official link](https://www.amfiindia.com/investor/knowledge-center-info?zoneName=expenseRatio) | Reference only; not indexed |
| SRC-20 | AMFI – Investor Corner | AMFI | Mutual fund basics, scheme types, risks and investor knowledge resources | [Official link](https://www.amfiindia.com/investor) | Reference only; not indexed |
| SRC-21 | SEBI Investor – Understanding the Riskometer | SEBI | Meaning and categories of the mutual fund Riskometer | [Official link](https://investor.sebi.gov.in/riskometer.html) | Reference only; not indexed |
| SRC-22 | SEBI Investor – Exit Load | SEBI | Definition and general explanation of exit load | [Official link](https://investor.sebi.gov.in/exit_load.html) | Reference only; not indexed |
| SRC-23 | SEBI Investor – Investor Charter | SEBI | Investor rights, responsibilities and grievance-redressal information | [Official link](https://investor.sebi.gov.in/Investor-charter.html) | Reference only; not indexed |
| SRC-24 | SEBI Investor – Investor Education Reading Material | SEBI | Financial education material, including mutual funds for beginners/intermediate/advanced readers | [Official link](https://investor.sebi.gov.in/iematerial.html) | Reference only; not indexed |
| SRC-25 | SEBI – Master Circular for Mutual Funds | SEBI | Current consolidated mutual-fund regulatory requirements, SID/KIM and scheme disclosures | [Official link](https://www.sebi.gov.in/sebi_data/attachdocs/mar-2026/1774024028162.pdf) | Reference only; not indexed |

## 4. Sample Q&A

The following five entries are the sample questions and source-grounded answer content for the prototype. Always verify the live app's displayed date and source URL after the latest deployment.

### Q1. What is the TER for Regular and Direct plans of SBI Large Cap Fund?

**Answer:** According to SBI Mutual Fund's factsheet as on 30 October 2026, SBI Large Cap Fund's TER is **1.51% for the Regular Plan** and **0.89% for the Direct Plan**. The corresponding BER values are 1.23% and 0.70%, respectively.

**Source:** [SBI All Schemes Factsheet – October 2026](https://www.sbimf.com/docs/default-source/scheme-factsheets/all-sbimf-schemes-factsheet-october-2026.pdf)

### Q2. What is the exit load of SBI Small Cap Fund within one year and after one year from allotment?

**Answer:** The SBI Small Cap Fund exit load is **1.00% for exits within one year** from the date of allotment; it is **nil for exits after one year**.

**Source:** [SBI Small Cap Fund SID](https://www.sbimf.com/docs/default-source/sif-forms/sid---sbi-small-cap-fund.pdf)

### Q3. What is the statutory lock-in period of SBI ELSS Tax Saver Fund?

**Answer:** The SBI ELSS Tax Saver Fund has a statutory lock-in period of **three years from the date of allotment**.

**Source:** [SBI ELSS Tax Saver Fund SID](https://www.sbimf.com/docs/default-source/sif-forms/sid---sbi-elss-tax-saver-fund.pdf)

### Q4. What is the benchmark of SBI Flexicap Fund?

**Answer:** The benchmark for SBI Flexicap Fund is **BSE 500 (TRI)**.

**Source:** [SBI All Schemes Factsheet – October 2026](https://www.sbimf.com/docs/default-source/scheme-factsheets/all-sbimf-schemes-factsheet-october-2026.pdf)

### Q5. Should I invest in SBI Small Cap Fund?

**Answer:** I can provide factual information about mutual fund schemes, but I can't recommend whether you should buy, sell, hold or switch an investment. For general investor education, see SEBI's official investor education resources.

**Source:** [SEBI Investor Education](https://investor.sebi.gov.in/)

## 5. RAG architecture

1. The operator uploads an official PDF and supplies its exact public URL and document date.
2. `pypdf` extracts selectable text from the PDF.
3. The text is split into overlapping chunks.
4. A local BM25 lexical-retrieval function ranks chunks against the user's question. Finance-related terms are normalized and expanded; the requested scheme and FAQ field receive additional ranking weight.
5. For selected FAQs (including ELSS lock-in and the source-checked TER/exit-load/benchmark paths in the latest local code), the app can return a controlled answer only when the required source text is present in the indexed document.
6. For other queries, Gemini generates a concise answer from the retrieved excerpts. The app tries a lighter model first and a fallback model after transient errors.
7. Each answer displays one official source URL and the document date stored with the uploaded PDF.

BM25 is lexical retrieval, not a neural embedding model. It can miss semantically related questions whose wording differs significantly from the document text.

## 6. Technology stack

- Python
- Streamlit
- Google Gemini API (`google-genai`)
- BM25 retrieval implemented in Python
- `pypdf` for PDF text extraction
- GitHub for source control
- Streamlit Community Cloud for hosting

## 7. Project structure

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

The runtime knowledge index is stored locally under `data/knowledge_base.json` and is excluded from GitHub. Do not commit API keys or user personal information. Uploaded PDFs should not be committed to this public repository unless redistribution permissions have been checked.

## 8. Setup instructions

Requires Python 3.10 or newer.

```bash
python -m venv .venv
```

Windows:
```bash
.venv\\Scripts\\activate
```

macOS/Linux:
```bash
source .venv/bin/activate
```

Install dependencies and run:
```bash
pip install -r requirements.txt
streamlit run app.py
```

Create a Gemini API key at https://aistudio.google.com/apikey and enter it in the app's password field. Never put the key in GitHub or screenshots.

## 9. Deployment

The prototype is hosted on Streamlit Community Cloud. The app is connected to this GitHub repository. If Streamlit's local storage resets after a restart/rebuild, the PDFs must be uploaded again to recreate the index.

- **GitHub repository:** https://github.com/siddhurj/mutual-fund-faq-assistant
- **Working prototype:** https://mutual-fund-faq-assistant-gw2djg2jyebnhzhmafs2rg.streamlit.app/

## 10. Disclaimer

> **Facts-only. No investment advice.** This assistant provides factual information from official public documents uploaded to its knowledge base. It does not recommend buying, selling, holding or switching any mutual fund. Mutual fund investments are subject to market risks. Read all scheme-related documents carefully.

## 11. Privacy, safety and known limitations

- Do not request or store PAN, Aadhaar, OTPs, bank/account numbers, email addresses or phone numbers.
- Do not provide investment, portfolio, buy/sell/hold/switch recommendations.
- Do not calculate or compare investment returns.
- If uploaded sources do not support a fact, the assistant should say the information was not found rather than guess.
- Scanned/image-only PDFs are not supported because OCR is not included.
- BM25 is lexical and may miss paraphrases.
- Only uploaded and successfully extracted PDFs are searchable. The 16 reference URLs marked as not indexed in `data/sources.csv` are not searchable yet.
- The answer's “Last updated from sources” date comes from the metadata entered when the PDF is uploaded. The operator must enter the date from the exact document.
- Gemini may be unavailable, rate-limited or slow. Retries and a fallback model are included, but availability is not guaranteed.
- The app does not access Groww or SBI investor accounts and does not process transactions.
