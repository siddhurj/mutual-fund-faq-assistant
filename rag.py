import io
import re
import chromadb
from pypdf import PdfReader
from google import genai

DB_DIR = "./chroma_db"
COLLECTION_NAME = "sbi_mutual_fund_faq"
_client = chromadb.PersistentClient(path=DB_DIR)
_collection = _client.get_or_create_collection(name=COLLECTION_NAME, metadata={"hnsw:space": "cosine"})

REFUSAL_TERMS = [
    "should i invest", "should i buy", "should i sell", "should i switch",
    "should i hold", "is this a good investment", "which fund should",
    "recommend a fund", "best fund for me", "portfolio advice", "where should i invest"
]
PII_TERMS = ["pan", "aadhaar", "otp", "account number", "phone number", "email address"]

def get_collection_count():
    return _collection.count()

def _chunk_text(text, size=900, overlap=150):
    text = re.sub(r"\s+", " ", text).strip()
    chunks, start = [], 0
    while start < len(text):
        end = min(len(text), start + size)
        piece = text[start:end].strip()
        if piece:
            chunks.append(piece)
        if end == len(text):
            break
        start = max(end - overlap, start + 1)
    return chunks

def ingest_pdf(pdf_bytes, filename, source_url, document_date):
    reader = PdfReader(io.BytesIO(pdf_bytes))
    pages = []
    for page_no, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        if text.strip():
            pages.append((page_no, text))
    ids, docs, metas = [], [], []
    for page_no, text in pages:
        for chunk_no, chunk in enumerate(_chunk_text(text)):
            ids.append(f"{filename}-{page_no}-{chunk_no}")
            docs.append(chunk)
            metas.append({
                "filename": filename,
                "page": page_no,
                "source_url": source_url,
                "document_date": document_date,
                "source_name": filename
            })
    if ids:
        # Replace existing chunks from the same filename to avoid duplicates on re-upload.
        try:
            _collection.delete(where={"filename": filename})
        except Exception:
            pass
        _collection.add(ids=ids, documents=docs, metadatas=metas)
    return len(ids)

def _is_advice_request(q):
    ql = q.lower()
    return any(term in ql for term in REFUSAL_TERMS) or (
        any(x in ql for x in ["recommend", "advice", "buy or sell", "what should i"]) and
        any(x in ql for x in ["fund", "scheme", "invest", "portfolio"])
    )

def answer_question(question, api_key):
    if _is_advice_request(question):
        return {
            "answer": "I can provide factual information about mutual fund schemes, but I can't recommend whether you should buy, sell, hold or switch an investment. For general investor education, see SEBI's official investor education resources.",
            "source_url": "https://investor.sebi.gov.in/",
            "source_name": "SEBI Investor Education",
            "document_date": "Official education resource; check the page for its latest update",
            "refused": True
        }

    if _collection.count() == 0:
        return {
            "answer": "The official scheme documents have not yet been added to this prototype's knowledge base. Please upload the relevant current SBI Mutual Fund PDF in the sidebar before asking scheme-specific questions.",
            "source_url": "https://www.sbimf.com/offer-document-sid-kim",
            "source_name": "SBI Mutual Fund official SID/KIM repository",
            "document_date": "Check the latest document listed on the official page",
            "refused": False
        }

    results = _collection.query(query_texts=[question], n_results=min(4, _collection.count()))
    docs = results.get("documents", [[]])[0]
    metas = results.get("metadatas", [[]])[0]
    if not docs or not metas:
        return {
            "answer": "I couldn't find supporting information for this question in the uploaded official documents. Please consult the latest SBI Mutual Fund factsheet or scheme document.",
            "source_url": "https://www.sbimf.com/factsheets",
            "source_name": "SBI Mutual Fund official factsheets",
            "document_date": "Check the latest available factsheet",
            "refused": False
        }

    # Use only the highest-ranked retrieved source for the one-link requirement.
    chosen_meta = metas[0]
    context = "\n\n".join(
        f"[Document: {m.get('filename')} | Page: {m.get('page')}]\n{d}"
        for d, m in zip(docs, metas)
    )
    client = genai.Client(api_key=api_key)
    prompt = f"""
You are a facts-only mutual fund FAQ assistant for a prototype using SBI Mutual Fund official public documents.

Answer the user's factual question using ONLY the retrieved context below.
Rules:
- Maximum 3 sentences.
- Do not provide investment advice or performance predictions.
- Do not calculate or compare returns.
- Do not invent missing values, dates, scheme details or rules.
- If the context does not answer the question, say that the information was not found in the uploaded documents.
- Distinguish Regular and Direct plan values if relevant.
- If the value is date-sensitive, state the document date when available.
- Do not output a URL; the application adds exactly one source link separately.
- Do not request or repeat personal information.

Retrieved official document excerpts:
{context}

User question: {question}
"""
    try:
        response = client.models.generate_content(model="gemini-3.8-flash", contents=prompt)
        answer = (response.text or "").strip()
        if not answer:
            answer = "I couldn't generate a supported answer from the retrieved document excerpts."
        sentences = re.split(r"(?<=[.!?])\s+", answer)
        answer = " ".join(sentences[:3])
        return {
            "answer": answer,
            "source_url": chosen_meta.get("source_url"),
            "source_name": chosen_meta.get("source_name", chosen_meta.get("filename")),
            "document_date": chosen_meta.get("document_date", "Date not supplied"),
            "refused": False
        }
    except Exception as e:
        return {"answer": f"Unable to generate an answer right now. Check your Gemini API key and try again. Technical detail: {e}", "source_url": None}
