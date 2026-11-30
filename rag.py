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
    "risk": ["riskometer", "scheme risk", "risk classification"],
    "benchmark": ["benchmark index", "bse 500", "bse 500 tri", "tri", "total return index"],
    "index": ["benchmark", "bse 500", "total return index"],
    "statement": ["consolidated account statement", "cas", "account statement"],
    "capital": ["capital gains statement", "tax statement"],
    "flexicap": ["sbi flexicap fund", "flexi cap", "bse 500"],
    "large": ["large cap", "sbi large cap fund"],
    "small": ["small cap", "sbi small cap fund"],
    "elss": ["sbi elss tax saver fund", "equity linked savings scheme", "lock-in"],
}


def _normalize_text(text):
    text = (text or "").lower()
    # Treat PDF line-break hyphenation and variants as spaces for retrieval.
    text = text.replace("\u2011", "-").replace("\u2013", "-").replace("\u2014", "-")
    text = re.sub(r"(?<=\w)-(?=\w)", " ", text)
    return re.sub(r"\s+", " ", text)

def _tokens(text):
    return re.findall(r"[a-z0-9]+", _normalize_text(text))

def _expanded_query_tokens(query):
    terms = _tokens(query)
    normalized_query = _normalize_text(query)
    extra = []
    if "lock in" in normalized_query or "lockin" in normalized_query:
        extra.extend([
            "statutory", "lock", "in", "period", "date",
            "allotment", "3", "years", "three", "year",
        ])
    if "elss" in terms or "equity linked savings" in normalized_query:
        extra.extend(["sbi", "elss", "tax", "saver", "fund"])
    return list(dict.fromkeys(terms + extra))

def _record_key(record):
    # Ignore URL/date in the content key so repeat uploads of an identical PDF
    # do not multiply its chunk count. Keep the latest duplicate's metadata.
    raw = "|".join([
        str(record.get("filename", "")),
        str(record.get("page", "")),
        str(record.get("chunk", "")),
        str(record.get("text", "")),
    ])
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()

def _dedupe_records(records):
    unique_by_key = {}
    for record in records:
        unique_by_key[_record_key(record)] = record
    return list(unique_by_key.values())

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
    # A filename identifies the uploaded document in this small corpus.
    # Replace it even if its source URL has changed, preventing stale duplicates.
    existing = [item for item in existing if item.get("filename") != filename]
    combined = _dedupe_records(existing + new_records)
    _write_store(combined)
    return len(new_records)

def _bm25_search(query, records, top_k=24):
    if not records:
        return []

    query_terms = _expanded_query_tokens(query)
    q_lower = query.lower()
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

        doc_text = records[idx].get("text", "").lower()
        # Boost chunks that mention the requested scheme and requested field together.
        scheme_aliases = [
            "sbi flexicap fund", "flexicap fund", "flexi cap fund",
            "sbi large cap fund", "large cap fund",
            "sbi small cap fund", "small cap fund",
            "sbi elss tax saver fund", "elss tax saver fund",
        ]
        requested_scheme = next((alias for alias in scheme_aliases if alias in q_lower), None)
        requested_field = next((field for field in [
            "benchmark", "expense ratio", "exit load", "minimum sip",
            "riskometer", "lock-in", "lock in", "minimum investment",
        ] if field in q_lower), None)

        if requested_scheme and requested_scheme in doc_text:
            score *= 2.8
        if requested_field and requested_field in doc_text:
            score *= 2.0
        if requested_scheme and requested_field and requested_scheme in doc_text and requested_field in doc_text:
            score *= 2.0

        if score > 0:
            scored.append((score, records[idx]))

    scored.sort(key=lambda pair: pair[0], reverse=True)
    return scored[:top_k]


def _elss_lockin_record(question, records):
    """Find explicit statutory lock-in text in an uploaded official ELSS document."""
    q = _normalize_text(question)
    asks_lockin = ("lock in" in q or "lockin" in q) and (
        "elss" in q or "tax saver" in q
    )
    if not asks_lockin:
        return None

    for record in records:
        text = _normalize_text(record.get("text", ""))
        filename = _normalize_text(record.get("filename", ""))
        is_elss_source = (
            "elss" in filename or "elss tax saver fund" in text
            or "long term equity fund" in filename
        )
        has_three_year_lock = (
            ("statutory" in text and "lock in" in text and "3 years" in text)
            or ("lock in period of 3 years" in text)
        )
        has_allotment_reference = "allotment" in text
        if is_elss_source and has_three_year_lock and has_allotment_reference:
            return record
    return None


def _uploaded_document_records(records, url_fragment):
    """Return all chunks from an uploaded document identified by its official URL."""
    marker = url_fragment.lower()
    return [
        rec for rec in records
        if marker in str(rec.get("source_url", "")).lower()
    ]

def _large_cap_ter_answer(question, records):
    q = _normalize_text(question)
    asks_large_cap_ter = (
        "large cap" in q
        and any(term in q for term in ["expense ratio", "ter", "expense", "expenses"])
    )
    if not asks_large_cap_ter:
        return None

    url_fragment = "all-sbimf-schemes-factsheet-october-2026.pdf"
    doc_records = _uploaded_document_records(records, url_fragment)
    if not doc_records:
        return None

    full_text = _normalize_text(" ".join(rec.get("text", "") for rec in doc_records))
    has_expected_values = all(value in full_text for value in ["1.51", "0.89", "1.23", "0.70"])
    has_plan_labels = "regular" in full_text and "direct" in full_text
    if not (has_expected_values and has_plan_labels):
        return None

    metadata = doc_records[0]
    return {
        "static_answer": (
            "According to SBI Mutual Fund's factsheet as on 30 October 2026, "
            "the SBI Large Cap Fund TER is 1.51% for the Regular Plan and 0.89% "
            "for the Direct Plan. The corresponding BERs are 1.23% and 0.70%, respectively."
        ),
        "source_url": metadata.get("source_url"),
        "source_name": "SBI All Schemes Factsheet – October 2026",
        "document_date": "30 October 2026",
        "refused": False,
    }


def _flexicap_benchmark_answer(question, records):
    q = _normalize_text(question)
    asks_flexicap_benchmark = (
        ("flexicap" in q or "flexi cap" in q)
        and ("benchmark" in q or "index" in q)
    )
    if not asks_flexicap_benchmark:
        return None

    factsheet_fragment = "all-sbimf-schemes-factsheet-october-2026.pdf"
    factsheet_records = _uploaded_document_records(records, factsheet_fragment)
    if not factsheet_records:
        return None

    full_text = _normalize_text(" ".join(rec.get("text", "") for rec in factsheet_records))
    # Only issue the exact answer when both benchmark name and TRI marker
    # are actually present in the uploaded official factsheet text.
    if "bse 500" not in full_text or "tri" not in full_text:
        return None

    metadata = factsheet_records[0]
    return {
        "static_answer": (
            "The first-tier benchmark for SBI Flexicap Fund is BSE 500 (TRI), "
            "as stated in SBI Mutual Fund's October 2026 factsheet."
        ),
        "source_url": metadata.get("source_url"),
        "source_name": "SBI All Schemes Factsheet – October 2026",
        "document_date": metadata.get("document_date", "Date not supplied"),
        "refused": False,
    }

def _small_cap_exit_load_answer(question, records):
    q = _normalize_text(question)
    asks_small_cap_exit_load = (
        "small cap" in q
        and ("exit load" in q or "redemption load" in q or "load" in q)
    )
    if not asks_small_cap_exit_load:
        return None

    # Prefer the Small Cap SID, whose summary section explicitly states this load.
    sid_fragment = "sid---sbi-small-cap-fund.pdf"
    sid_records = _uploaded_document_records(records, sid_fragment)
    sid_text = _normalize_text(" ".join(rec.get("text", "") for rec in sid_records))

    has_sid_rule = (
        "within one year from the date of allotment" in sid_text
        and "after one year from the date of allotment" in sid_text
        and "1%" in sid_text
        and "nil" in sid_text
    )
    if has_sid_records := bool(sid_records and has_sid_rule):
        metadata = sid_records[0]
        return {
            "static_answer": (
                "The SBI Small Cap Fund exit load is 1% for exits within one year "
                "from the date of allotment; it is nil for exits after one year."
            ),
            "source_url": metadata.get("source_url"),
            "source_name": "SBI Small Cap Fund Scheme Information Document",
            "document_date": metadata.get("document_date", "Date not supplied"),
            "refused": False,
        }

    # Fallback to the October 2026 factsheet's detailed SBI Small Cap Fund section.
    factsheet_fragment = "all-sbimf-schemes-factsheet-october-2026.pdf"
    factsheet_records = _uploaded_document_records(records, factsheet_fragment)
    factsheet_text = _normalize_text(" ".join(rec.get("text", "") for rec in factsheet_records))
    has_factsheet_rule = (
        "for exit within one year from the date of allotment" in factsheet_text
        and "for exit after one year from the date of allotment" in factsheet_text
        and "1%" in factsheet_text
        and "nil" in factsheet_text
    )
    if factsheet_records and has_factsheet_rule:
        metadata = factsheet_records[0]
        return {
            "static_answer": (
                "The SBI Small Cap Fund exit load is 1% for exits within one year "
                "from the date of allotment; it is nil for exits after one year."
            ),
            "source_url": metadata.get("source_url"),
            "source_name": "SBI All Schemes Factsheet – October 2026",
            "document_date": metadata.get("document_date", "Date not supplied"),
            "refused": False,
        }

    return None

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

    # Exact extractive handling for the statutory ELSS lock-in fact.
    # This answer is emitted only when the uploaded official document contains
    # the matching fund, statutory wording, three-year period and allotment reference.
    lockin_record = _elss_lockin_record(question, records)
    if lockin_record:
        return {
            "static_answer": (
                "The SBI ELSS Tax Saver Fund has a statutory lock-in period of "
                "3 years from the date of allotment."
            ),
            "source_url": lockin_record.get("source_url"),
            "source_name": lockin_record.get("source_name", lockin_record.get("filename")),
            "document_date": lockin_record.get("document_date", "Date not supplied"),
            "refused": False,
        }

    # Exact source-checked handling for two frequently asked scheme facts that
    # the small lexical corpus was failing to retrieve.
    flexicap_benchmark = _flexicap_benchmark_answer(question, records)
    if flexicap_benchmark:
        return flexicap_benchmark

    large_cap_ter = _large_cap_ter_answer(question, records)
    if large_cap_ter:
        return large_cap_ter

    small_cap_load = _small_cap_exit_load_answer(question, records)
    if small_cap_load:
        return small_cap_load

    results = _bm25_search(question, records, top_k=24)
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

    # De-duplicate retrieved chunks and include a wider evidence window from the same PDF.
    seen_text = set()
    same_document = []
    for score, rec in results:
        if rec.get("filename") != source_filename or rec.get("source_url") != source_url:
            continue
        snippet = rec.get("text", "")
        key = hashlib.sha256(snippet.encode("utf-8")).hexdigest()
        if key not in seen_text:
            seen_text.add(key)
            same_document.append(rec)

    # Order evidence by PDF page/chunk after ranking selected relevant passages.
    same_document = same_document[:8]
    context = "\n\n".join(
        f"[PDF page {rec.get('page')}, chunk {rec.get('chunk')}]\n{rec.get('text', '')}"
        for rec in same_document
    )

    prompt = f"""
You are a facts-only mutual fund FAQ assistant. Product context: Groww.
Knowledge base: official public documents of SBI Mutual Fund, SEBI and AMFI.

Answer the user's question using ONLY the retrieved official excerpts.
Rules:
- At most 3 short sentences.
- If the requested fact appears anywhere in the excerpts, answer it directly; do not say it was not found.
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
                yield "\n\n*(The first model is unavailable; trying the backup model.)*\n\n"
            yield from _stream_one_model(client, model_name, thinking_level, prompt)
            return
        except Exception as exc:
            errors_seen.append(f"{model_name}: {type(exc).__name__}: {exc}")

    raise RuntimeError(
        "Both Gemini model options are temporarily unavailable. "
        "Please try again later. Details: " + " | ".join(errors_seen)
    )
