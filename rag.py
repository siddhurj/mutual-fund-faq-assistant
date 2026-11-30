import hashlib
import io
import json
import math
import re
from collections import Counter
from pathlib import Path

from google import genai
from google.genai import types
from pypdf import PdfReader

DATA_DIR = Path("data")
STORE_PATH = DATA_DIR / "knowledge_base.json"

# Flash-Lite is a lower-latency model for simple FAQ generation.
# The regular Flash model is used as a backup in case Flash-Lite is unavailable.
MODEL_FALLBACKS = [
    ("gemini-3.5-flash-lite", "minimal"),
    ("gemini-3.8-flash", "low"),
]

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

def _record_key(record):
    raw = "|".join([
        str(record.get("filename", "")),
        str(record.get("source_url", "")),
        str(record.get("document_date", "")),
        str(record.get("page", "")),
        str(record.get("text", "")),
    ])
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()

def _dedupe_records(records):
    seen = set()
    unique = []
    for record in records:
        key = _record_key(record)
        if key not in seen:
            seen.add(key)
            unique.append(record)
    return unique

def _write_store(records):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    temp_path = STORE_PATH.with_suffix(".tmp")
    with temp_path.open("w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False)
    temp_path.replace(STORE_PATH)

def get_collection_count():
    records = _read_store()
    unique = _dedupe_records(records)
    if len(unique) != len(records):
        _write_store(unique)
    return len(unique)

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
            "No selectable text was found in this PDF. It may be scanned/image-only. "
            "Use a text-searchable official SBI factsheet, SID or KIM PDF."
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

    existing = _dedupe_records(_read_store())
    existing = [
        item for item in existing
        if not (
            item.get("filename") == filename
            and item.get("source_url") == source_url
        )
    ]
    combined = _dedupe_records(existing + new_records)
    _write_store(combined)
    return len(new_records)

def _bm25_search(query, records, top_k=6):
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

def prepare_answer(question):
    if _is_advice_request(question):
        return {
            "static_answer": (
                "I can provide factual information about mutual fund schemes, but I can't "
                "recommend whether you should buy, sell, hold or switch an investment. "
                "For general investor education, see SEBI's official investor education resources."
            ),
            "source_url": "https://investor.sebi.gov.in/",
            "source_name": "SEBI Investor Education",
            "document_date": "Check the official page for its latest update",
            "refused": True,
        }

    records = _dedupe_records(_read_store())
    if not records:
        return {
            "static_answer": (
                "The official scheme documents have not yet been added to this prototype's "
                "knowledge base. Upload a current SBI Mutual Fund PDF first."
            ),
            "source_url": "https://www.sbimf.com/offer-document-sid-kim",
            "source_name": "SBI Mutual Fund official SID/KIM repository",
            "document_date": "Check the latest document listed on the official page",
            "refused": False,
        }

    results = _bm25_search(question, records, top_k=6)
    if not results or results[0][0] < 0.15:
        return {
            "static_answer": (
                "I couldn't find supporting information for this question in the uploaded "
                "official documents. Please consult the latest SBI Mutual Fund factsheet or scheme document."
            ),
            "source_url": "https://www.sbimf.com/factsheets",
            "source_name": "SBI Mutual Fund official factsheets",
            "document_date": "Check the latest available factsheet",
            "refused": False,
        }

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
        for rec in same_document[:3]
    )

    prompt = f"""
You are a facts-only mutual fund FAQ assistant. Product context: Groww.
Knowledge base: official public documents of SBI Mutual Fund, SEBI and AMFI.

Answer the user's question using ONLY the retrieved official excerpts.
Rules:
- At most 3 short sentences.
- Do not provide investment/portfolio advice or buy, sell, hold or switch recommendations.
- Do not calculate or compare returns.
- Never invent rates, amounts, dates, conditions or scheme facts.
- If the excerpts do not contain the requested fact, say it was not found in the uploaded document.
- Distinguish Direct and Regular plans when the source does.
- Mention the source document date for date-sensitive facts.
- Do not output URLs; the app displays one official source link separately.
- Do not request or repeat personal information.

Document: {source_filename}
Document date: {chosen.get('document_date')}
Retrieved official excerpts:
{context}

Question: {question}
"""
    return {
        "prompt": prompt,
        "source_url": source_url,
        "source_name": chosen.get("source_name", source_filename),
        "document_date": chosen.get("document_date", "Date not supplied"),
        "refused": False,
    }

def _stream_one_model(client, model_name, thinking_level, prompt):
    config = types.GenerateContentConfig(
        thinking_config=types.ThinkingConfig(thinking_level=thinking_level),
        max_output_tokens=180,
        temperature=0.2,
    )
    for chunk in client.models.generate_content_stream(
        model=model_name,
        contents=prompt,
        config=config,
    ):
        if getattr(chunk, "text", None):
            yield chunk.text

def stream_answer(prompt, api_key):
    # Retry transient service overloads briefly; then fall back to a second supported model.
    retry_options = types.HttpRetryOptions(
        attempts=2,
        initial_delay=1.0,
        max_delay=4.0,
        exp_base=2.0,
        jitter=0.3,
        http_status_codes=[408, 429, 500, 502, 503, 504],
    )
    client = genai.Client(
        api_key=api_key,
        http_options=types.HttpOptions(retry_options=retry_options),
    )

    errors_seen = []
    for index, (model_name, thinking_level) in enumerate(MODEL_FALLBACKS):
        try:
            if index == 1:
                yield "\n\n*(The faster model is unavailable; trying the backup model.)*\n\n"
            yield from _stream_one_model(client, model_name, thinking_level, prompt)
            return
        except Exception as exc:
            errors_seen.append(f"{model_name}: {type(exc).__name__}: {exc}")
            continue

    raise RuntimeError(
        "Both Gemini model options are temporarily unavailable. "
        "Please try again later. Details: " + " | ".join(errors_seen)
    )
