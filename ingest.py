import os
import zipfile
import xml.etree.ElementTree as ET
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

# --- CONFIGURACIÓN ---
FILE_PATH = "Documentacion.odt"
FAISS_PATH = "rag_faiss_index"

def extract_text_from_odt(file_path):
    """Extrae texto de un archivo ODT."""
    if not os.path.exists(file_path):
        return ""
    
    with zipfile.ZipFile(file_path) as z:
        content = z.read('content.xml')
        root = ET.fromstring(content)
        ns = {'text': 'urn:oasis:names:tc:opendocument:xmlns:text:1.0'}
        paragraphs = root.findall('.//text:p', ns)
        return "\n".join([' '.join(p.itertext()) for p in paragraphs])

def ingest():
    print("Extracting text from documentation...")
    raw_text = extract_text_from_odt(FILE_PATH)
    
    if not raw_text:
        print("Error: No text found in documentation.")
        return

    print("Splitting text into chunks...")
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50,
        add_start_index=True
    )
    chunks = text_splitter.split_text(raw_text)
    
    print(f"Generated {len(chunks)} chunks.")

    print("Generating embeddings and creating FAISS index...")
    # Usamos CPU para asegurar compatibilidad total
    embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    
    # Crear y guardar el índice FAISS
    db = FAISS.from_texts(
        texts=chunks,
        embedding=embeddings,
        metadatas=[{"source": FILE_PATH, "chunk_id": i} for i in range(len(chunks))]
    )
    db.save_local(FAISS_PATH)
    print(f"FAISS index saved in '{FAISS_PATH}'")

if __name__ == "__main__":
    ingest()
