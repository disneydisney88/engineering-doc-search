from __future__ import annotations

import streamlit as st

from search_engine import DEFAULT_DOCUMENTS, download_pdf, extract_pdf_pages, search_pages


st.set_page_config(page_title="Engineering Document Search", layout="wide")


@st.cache_data(ttl=86400, show_spinner=False)
def load_document_pages(document_name: str, source_url: str):
    pdf_bytes = download_pdf(source_url)
    return extract_pdf_pages(document_name, source_url, pdf_bytes)


def load_selected_documents(selected_names: list[str], custom_name: str, custom_url: str):
    pages = []
    errors = []
    for name in selected_names:
        try:
            pages.extend(load_document_pages(name, DEFAULT_DOCUMENTS[name]))
        except Exception as exc:
            errors.append(f"{name}: {exc}")

    if custom_url.strip():
        name = custom_name.strip() or "Custom engineering document"
        try:
            pages.extend(load_document_pages(name, custom_url.strip()))
        except Exception as exc:
            errors.append(f"{name}: {exc}")

    return pages, errors


st.title("Engineering Document Search")
st.caption("Search engineering specification PDFs by text, then jump straight to the relevant original page.")

with st.sidebar:
    st.header("Documents")
    selected_documents = st.multiselect(
        "Built-in documents",
        options=list(DEFAULT_DOCUMENTS),
        default=list(DEFAULT_DOCUMENTS),
    )
    st.divider()
    st.subheader("Add another PDF")
    custom_doc_name = st.text_input("Document name", placeholder="e.g. Electrical specification")
    custom_doc_url = st.text_input("PDF URL", placeholder="https://...")
    max_results = st.slider("Maximum results", min_value=5, max_value=75, value=25, step=5)

query = st.text_input("Search engineering text", placeholder="e.g. API, backup, security, conduit, testing, certificate")

if not selected_documents and not custom_doc_url.strip():
    st.info("Choose at least one document, or paste a PDF URL in the sidebar.")
    st.stop()

if not query:
    st.info("Enter a keyword or phrase to search inside the selected engineering document(s).")
    st.stop()

with st.spinner("Loading and searching document text..."):
    pages, load_errors = load_selected_documents(selected_documents, custom_doc_name, custom_doc_url)

for error in load_errors:
    st.warning(error)

if not pages:
    st.error("No searchable text could be loaded from the selected document(s).")
    st.stop()

results = search_pages(pages, query, limit=int(max_results))

st.caption(f"Indexed {len(pages)} searchable page(s) from {len(set(page.document_name for page in pages))} document(s).")

if not results:
    st.warning("No matching text found. Try fewer words, another spelling, or a related engineering term.")
    st.stop()

st.success(f"Found {len(results)} relevant page(s).")

for result in results:
    with st.container(border=True):
        top = st.columns([2, 1, 1])
        top[0].markdown(f"**{result.document_name}**")
        top[1].metric("Page", result.page_number)
        top[2].metric("Score", result.score)
        st.markdown(result.snippet)
        st.link_button("Open original PDF at this page", result.page_url)
