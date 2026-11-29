import os
import time
import chromadb
from chromadb.utils import embedding_functions
from pypdf import PdfReader
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

# Free local embedding model (downloads ~90 MB on first run)
embed_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="all-MiniLM-L6-v2"
)
db = chromadb.PersistentClient(path="chroma_db")
collection = db.get_or_create_collection("docs", embedding_function=embed_fn)

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# Models are tried in this order. If one is busy or retired, the next is used.
MODELS = ["gemini-3.8-flash", "gemini-3.5-flash-lite"]

CHUNK_SIZE = 800
CHUNK_OVERLAP = 150
TOP_K = 4


def chunk_text(text, size=CHUNK_SIZE, overlap=CHUNK_OVERLAP):
    """Split text into overlapping chunks so answers aren't cut mid-idea."""
    chunks, start = [], 0
    while start < len(text):
        chunks.append(text[start:start + size])
        start += size - overlap
    return chunks


def ingest_pdf(file, filename):
    """Read a PDF, chunk it page by page, store in the vector DB."""
    reader = PdfReader(file)
    ids, docs, metas = [], [], []
    for page_num, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        for i, chunk in enumerate(chunk_text(text)):
            ids.append(f"{filename}-p{page_num}-c{i}")
            docs.append(chunk)
            metas.append({"source": filename, "page": page_num})
    if docs:
        collection.upsert(ids=ids, documents=docs, metadatas=metas)
    return len(docs)


def ask_llm(system, prompt):
    """Try each model; retry on busy servers, skip models that no longer exist."""
    for model in MODELS:
        for attempt in range(3):
            try:
                response = client.models.generate_content(
                    model=model,
                    contents=prompt,
                    config=types.GenerateContentConfig(system_instruction=system),
                )
                return response.text
            except Exception as e:
                msg = str(e)
                # Technical details go to the terminal only, not the app screen
                print(f"[{model}] attempt {attempt + 1} failed: {msg[:200]}")
                if "404" in msg or "NOT_FOUND" in msg:
                    break  # model retired -> go straight to the next model
                time.sleep(2 * (attempt + 1))
    return None


def answer(question, k=TOP_K):
    """Retrieve the top-k chunks and ask the LLM to answer using only them."""
    if collection.count() == 0:
        return "No documents uploaded yet. Please upload and process a PDF first.", []

    res = collection.query(query_texts=[question], n_results=k)
    docs, metas = res["documents"][0], res["metadatas"][0]

    context = "\n\n".join(
        f"[Source: {m['source']}, page {m['page']}]\n{d}"
        for d, m in zip(docs, metas)
    )

    system = (
        "You answer questions using ONLY the provided context. "
        "If the answer is not in the context, say you could not find it in the documents. "
        "Cite sources as (filename, page X)."
    )

    text = ask_llm(system, f"Context:\n{context}\n\nQuestion: {question}")
    if text is None:
        return (
            "The AI service is very busy right now. "
            "Please wait about a minute and ask again.",
            metas,
        )
    return text, metas