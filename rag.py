import json
import math
import re
from collections import Counter
from pathlib import Path

from google import genai
from pypdf import PdfReader

DATA_DIR = Path("data")
STORE_PATH = DATA_DIR / "knowledge_base.json"

REFUSAL_TERMS = [
    "should i invest", "should i buy", "should i sell", "should i switch",
    "should i hold", "is this a good investment", "which fund should",
    "recommend a fund", "best fund for me", "portfolio advice",
    "where should i invest", "is it a good time to invest",
]

QUERY_EXPANSIONS = {
    "sip": ["systematic investment plan", "installment", "instalment", "monthly investment"],
    "ter": ["expense ratio", "total expense ratio", "total recurring expenses"],
    "expense": ["ter", "total expense ratio", "recurring expenses"],
    "exit": ["exit load", "redemption", "redemption load"],
    "load": ["exit load", "redemption load"],
    "lockin": ["lock in", "lock-in period", "three years", "3 years"],
    "riskometer": ["risk", "risk level", "risk classification"],
    "benchmark": ["index", "benchmark index", "tracking index"],
    "statement": ["consolidated account statement", "cas", "account statement"],
    "capital": ["capital gains statement", "tax statement"],
}

def _tokens(text):
    return re.findall(r"[a-z0-9]+", (text or "").lower())

def _expanded_query_tokens(query):
    terms = _tokens(query)
    extra = []
    for term in terms:
        extra.extend(_tokens(" ".join(QUERY_EXPANSIONS.get(term, []))))
    # Preserve original terms and remove repeated terms.
    return list(dict.fromkeys(terms + extra))

def _read_store():
    if not STORE_PATH.exists():
        return []
    try:
        with STORE_PATH.open("r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, list) else []
    except (OSError, json.JSONDecodeError):
        return []

def _write_store(records):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    temp_path = STORE_PATH.with_suffix(".tmp")
    with temp_path.open("w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False)
    temp_path.replace(STORE_PATH)

def get_collection_count():
    return len(_read_store())

def _chunk_text(text, size=1000, overlap=160):
    text = re.sub(r"\s+", " ", text).strip()
    chunks = []
    start = 0
    while start < len(text):
        end = min(len(text), start + size)
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end >= len(text):
            break
        start = max(end - overlap, start + 1)
    return chunks

def ingest_pdf(pdf_bytes, filename, source_url, document_date):
    try:
        reader = PdfReader(io.BytesIO(pdf_bytes))
    except Exception as exc:
        raise ValueError(f"Could not open this PDF: {exc}") from exc

    extracted_pages = []
    for page_num, page in enumerate(reader.pages, start=1):
        page_text = page.extract_text() or ""
        if page_text.strip():
            extracted_pages.append((page_num, page_text))

    if not extracted_pages:
        raise ValueError(
            "No selectable text was found in this PDF. It may be scanned or image-only. "
            "Please use a text-searchable official SBI factsheet, SID or KIM PDF."
        )

    new_records = []
    for page_num, page_text in extracted_pages:
        for chunk_num, chunk in enumerate(_chunk_text(page_text)):
            new_records.append({
                "text": chunk,
                "filename": filename,
                "page": page_num,
                "chunk": chunk_num,
                "source_url": source_url,
                "document_date": document_date,
                "source_name": filename,
            })

    existing = _read_store()
    # Replace earlier indexed content with the same filename and URL.
    existing = [
        item for item in existing
        if not (
            item.get("filename") == filename
            and item.get("source_url") == source_url
        )
    ]
    combined = existing + new_records
    _write_store(combined)
    return len(new_records)

def _bm25_search(query, records, top_k=6):
    """Small-corpus BM25 retrieval, implemented locally with Python only."""
    if not records:
        return []

    query_terms = _expanded_query_tokens(query)
    tokenized_docs = [_tokens(item.get("text", "")) for item in records]
    doc_lengths = [len(doc) for doc in tokenized_docs]
    avgdl = (sum(doc_lengths) / len(doc_lengths)) if doc_lengths else 0
    if avgdl == 0:
        return []

    doc_freq = Counter()
    doc_counts = []
    for tokens in tokenized_docs:
        counts = Counter(tokens)
        doc_counts.append(counts)
        doc_freq.update(set(tokens))

    total_docs = len(records)
    k1, b = 1.5, 0.75
    scored = []
    for idx, counts in enumerate(doc_counts):
        score = 0.0
        dl = doc_lengths[idx]
        for term in query_terms:
            tf = counts.get(term, 0)
            if not tf:
                continue
            df = doc_freq.get(term, 0)
            idf = math.log(1 + (total_docs - df + 0.5) / (df + 0.5))
            denom = tf + k1 * (1 - b + b * dl / avgdl)
            score += idf * (tf * (k1 + 1)) / denom
        if score > 0:
            scored.append((score, records[idx]))

    scored.sort(key=lambda pair: pair[0], reverse=True)
    return scored[:top_k]

def _is_advice_request(question):
    q = question.lower()
    if any(term in q for term in REFUSAL_TERMS):
        return True
    advice_words = ["recommend", "advice", "buy or sell", "what should i", "which one should"]
    finance_words = ["fund", "scheme", "invest", "portfolio", "mutual fund"]
    return any(word in q for word in advice_words) and any(word in q for word in finance_words)

def answer_question(question, api_key):
    if _is_advice_request(question):
        return {
            "answer": (
                "I can provide factual information about mutual fund schemes, but I can't "
                "recommend whether you should buy, sell, hold or switch an investment. "
                "For general investor education, see SEBI's official investor education resources."
            ),
            "source_url": "https://investor.sebi.gov.in/",
            "source_name": "SEBI Investor Education",
            "document_date": "Check the official page for its latest update",
            "refused": True,
        }

    records = _read_store()
    if not records:
        return {
            "answer": (
                "The official scheme documents have not yet been added to this prototype's "
                "knowledge base. Upload a current SBI Mutual Fund PDF first."
            ),
            "source_url": "https://www.sbimf.com/offer-document-sid-kim",
            "source_name": "SBI Mutual Fund official SID/KIM repository",
            "document_date": "Check the latest document listed on the official page",
            "refused": False,
        }

    results = _bm25_search(question, records, top_k=8)
    if not results or results[0][0] < 0.15:
        return {
            "answer": (
                "I couldn't find supporting information for this question in the uploaded "
                "official documents. Please consult the latest SBI Mutual Fund factsheet or scheme document."
            ),
            "source_url": "https://www.sbimf.com/factsheets",
            "source_name": "SBI Mutual Fund official factsheets",
            "document_date": "Check the latest available factsheet",
            "refused": False,
        }

    # Select a single source document so one citation supports the generated answer.
    chosen = results[0][1]
    source_url = chosen.get("source_url")
    source_filename = chosen.get("filename")
    same_document = [
        rec for score, rec in results
        if rec.get("filename") == source_filename
        and rec.get("source_url") == source_url
    ]
    context = "\n\n".join(
        f"[Page {rec.get('page')}]\n{rec.get('text', '')}"
        for rec in same_document[:5]
    )

    try:
        client = genai.Client(api_key=api_key)
        prompt = f"""
You are a facts-only mutual fund FAQ assistant. The chosen product context is Groww.
The knowledge-base corpus is SBI Mutual Fund official public scheme documents.

Answer the user's question using ONLY the retrieved excerpts below.
Rules:
- Maximum 3 sentences.
- Do not provide investment or portfolio advice, or buy/sell/hold/switch recommendations.
- Do not calculate or compare investment returns.
- Never invent rates, amounts, dates, conditions or scheme facts.
- If the excerpts do not contain the requested fact, clearly say it was not found in the uploaded document.
- Distinguish Direct and Regular plans when the source does.
- For date-sensitive facts, mention the document date.
- Do not output a URL; the application displays one official source link separately.
- Do not request or repeat personal information.

Document: {source_filename}
Document date: {chosen.get('document_date')}
Retrieved official excerpts:
{context}

User question: {question}
"""
        response = client.models.generate_content(
            model="gemini-3.8-flash",
            contents=prompt,
        )
        answer = (response.text or "").strip()
        if not answer:
            answer = "I couldn't generate a supported answer from the retrieved official document."
        sentences = re.split(r"(?<=[.!?])\s+", answer)
        answer = " ".join(sentences[:3])
        return {
            "answer": answer,
            "source_url": source_url,
            "source_name": chosen.get("source_name", source_filename),
            "document_date": chosen.get("document_date", "Date not supplied"),
            "refused": False,
        }
    except Exception as exc:
        return {
            "answer": (
                "The document was retrieved, but Gemini could not generate the answer. "
                f"Check your API key and try again. Error: {type(exc).__name__}: {exc}"
            ),
            "source_url": source_url,
            "source_name": chosen.get("source_name", source_filename),
            "document_date": chosen.get("document_date", "Date not supplied"),
            "refused": False,
        }

# io is imported after function declaration for readability in the module namespace.
import io
