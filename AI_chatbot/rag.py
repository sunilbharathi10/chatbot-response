from sentence_transformers import SentenceTransformer
import faiss
from pypdf import PdfReader

# -------- PDF text extract --------
def load_pdf_text(pdf_path):
    reader = PdfReader(pdf_path)
    text = ""
    for page in reader.pages:
        text += page.extract_text()
    return text

pdf_text = load_pdf_text("data/gate_notes.pdf")

# Split text into chunks
chunks = [pdf_text[i:i+500] for i in range(0, len(pdf_text), 500)]

# Embeddings
model = SentenceTransformer("all-MiniLM-L6-v2")
embeddings = model.encode(chunks)

# Vector DB
index = faiss.IndexFlatL2(len(embeddings[0]))
index.add(embeddings)

def rag_answer(query):
    q_embed = model.encode([query])
    D, I = index.search(q_embed, k=1)
    return chunks[I[0][0]] 