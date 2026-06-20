from __future__ import annotations

import re
from dataclasses import dataclass
from io import BytesIO

import requests
from pypdf import PdfReader


DEFAULT_DOCUMENTS = {
    "HA Specification Library 2018 - OGCIO": "https://www.housingauthority.gov.hk/common/pdf/business-partnerships/resources/specification-library/SL2018_OGCIO_completed_OGCIO_V3_11072023.pdf",
}


@dataclass(frozen=True)
class DocumentPage:
    document_name: str
    source_url: str
    page_number: int
    text: str


@dataclass(frozen=True)
class SearchResult:
    document_name: str
    page_number: int
    score: int
    snippet: str
    page_url: str


def download_pdf(url: str, timeout: int = 90) -> bytes:
    response = requests.get(url, timeout=timeout)
    response.raise_for_status()
    return response.content


def extract_pdf_pages(document_name: str, source_url: str, pdf_bytes: bytes) -> list[DocumentPage]:
    reader = PdfReader(BytesIO(pdf_bytes))
    pages = []
    for idx, page in enumerate(reader.pages, start=1):
        text = normalize_space(page.extract_text() or "")
        if text:
            pages.append(
                DocumentPage(
                    document_name=document_name,
                    source_url=source_url,
                    page_number=idx,
                    text=text,
                )
            )
    return pages


def normalize_space(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def query_terms(query: str) -> list[str]:
    terms = []
    seen = set()
    for raw in re.split(r"[\s,;，；]+", query.strip()):
        term = raw.strip()
        key = term.lower()
        if term and key not in seen:
            terms.append(term)
            seen.add(key)
    return terms


def search_pages(pages: list[DocumentPage], query: str, limit: int = 25) -> list[SearchResult]:
    terms = query_terms(query)
    if not terms:
        return []

    results = []
    lowered_terms = [term.lower() for term in terms]
    phrase = query.strip().lower()
    for page in pages:
        lowered_text = page.text.lower()
        counts = [lowered_text.count(term) for term in lowered_terms]
        if not any(counts):
            continue

        phrase_bonus = 30 if phrase and phrase in lowered_text else 0
        all_terms_bonus = 20 if all(counts) else 0
        score = sum(counts) + phrase_bonus + all_terms_bonus
        results.append(
            SearchResult(
                document_name=page.document_name,
                page_number=page.page_number,
                score=score,
                snippet=build_snippet(page.text, terms),
                page_url=f"{page.source_url}#page={page.page_number}",
            )
        )

    return sorted(results, key=lambda item: (-item.score, item.document_name, item.page_number))[:limit]


def build_snippet(text: str, terms: list[str], radius: int = 220) -> str:
    lowered_text = text.lower()
    positions = [lowered_text.find(term.lower()) for term in terms]
    positions = [pos for pos in positions if pos >= 0]
    center = min(positions) if positions else 0
    start = max(0, center - radius)
    end = min(len(text), center + radius)
    snippet = text[start:end].strip()
    if start > 0:
        snippet = "..." + snippet
    if end < len(text):
        snippet = snippet + "..."
    return highlight_terms(snippet, terms)


def highlight_terms(text: str, terms: list[str]) -> str:
    highlighted = text
    for term in sorted(terms, key=len, reverse=True):
        pattern = re.compile(re.escape(term), flags=re.IGNORECASE)
        highlighted = pattern.sub(lambda match: f"**{match.group(0)}**", highlighted)
    return highlighted
