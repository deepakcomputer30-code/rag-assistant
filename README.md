# 📄 RAG Document Assistant

Ask questions about your PDFs and get answers with page-level source citations.

## Architecture
PDF → text extraction → overlapping chunks → embeddings (MiniLM) → ChromaDB → top-k retrieval → LLM answer with citations

## Tech stack
Python · Streamlit · ChromaDB · sentence-transformers · Anthropic API · pypdf

## Setup
```bash
python -m venv venv
venv\Scripts\activate          # Windows  (Mac/Linux: source venv/bin/activate)
pip install -r requirements.txt
copy .env.example .env         # Mac/Linux: cp .env.example .env  -> then add your API key
streamlit run app.py
```

## Evaluation
Run `python eval.py` after adding your own test questions.

| Setting | Accuracy |
|---|---|
| chunk 400 / top-k 4 | TBD |
| chunk 800 / top-k 4 | TBD |
| chunk 800 / top-k 6 | TBD |

## Limitations
- Works on text-based PDFs only (no OCR for scanned files)
- Answers depend on retrieval quality

## Future work
- Support .docx / .txt, conversation memory, highlighted source passages
