# Engineering Document Search

A standalone Streamlit web app for searching engineering specification PDFs.

The default document is the Hong Kong Housing Authority Specification Library PDF:

https://www.housingauthority.gov.hk/common/pdf/business-partnerships/resources/specification-library/SL2018_OGCIO_completed_OGCIO_V3_11072023.pdf

## Run locally

```powershell
cd engineering_doc_search
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Features

- Search PDF text by keyword or phrase
- Show matching page number and context snippet
- Open the original PDF directly at the relevant page
- Add another PDF URL from the sidebar
- Cache extracted PDF text for 24 hours
