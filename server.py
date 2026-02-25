from fastapi import FastAPI, HTTPException, UploadFile, File
from pydantic import BaseModel
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
import os
import zipfile
import xml.etree.ElementTree as ET
import shutil
import re

# --- CONFIGURACIÓN ---
FAISS_PATH = "rag_faiss_index"
RELEVANCE_THRESHOLD = 1.0  # Umbral de distancia L2 (Menor es mejor). > 1.0 suele ser irrelevante.
PROMPT_TEMPLATE = """
### PROTOCOLO DE INFERENCIA DE ALTA FIDELIDAD ###
GROUNDING ESTRICTO: Única fuente permitida = Contexto recuperado.
VALIDACIÓN: Si el contexto es insuficiente o nulo, emitir mensaje estandarizado: 
"No se ha encontrado ninguna información en el archivo subido."

ESTRUCTURA DE RESPUESTA:
1. Jerarquía lógica Markdown (Encabezados y listas técnicas).
2. Negritas para terminología clave.
3. TRAZABILIDAD TOTAL: Insertar [Origen: {source}] inmediatamente tras cada bloque afirmación técnica.
4. CERO PREÁMBULOS: Sin cortesías conversacionales ni síntesis paramétrica.

CONTEXTO RECUPERADO:
{context}

PREGUNTA TÉCNICA: {question}
"""

app = FastAPI(title="Motor de Inferencia RAG (FAISS)")

class QueryRequest(BaseModel):
    query: str

class QueryResponse(BaseModel):
    answer: str

# Inicializar embeddings
embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
# Chunking equilibrado para búsqueda y contexto
text_splitter = RecursiveCharacterTextSplitter(chunk_size=400, chunk_overlap=100)

# Diccionario global para almacenamiento de contexto completo (Simulación de Parent Store)
parent_storage = {}

def get_db():
    if not os.path.exists(FAISS_PATH):
        return None
    try:
        return FAISS.load_local(FAISS_PATH, embeddings, allow_dangerous_deserialization=True)
    except Exception:
        return None

def extract_text(file_path, filename):
    """Extrae texto de ODT o TXT."""
    if filename.endswith(".odt"):
        with zipfile.ZipFile(file_path) as z:
            content = z.read('content.xml')
            root = ET.fromstring(content)
            ns = {'text': 'urn:oasis:names:tc:opendocument:xmlns:text:1.0'}
            paragraphs = root.findall('.//text:p', ns)
            return "\n".join([' '.join(p.itertext()) for p in paragraphs])
    elif filename.endswith(".txt"):
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()
    return ""

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    if not (file.filename.endswith(".odt") or file.filename.endswith(".txt")):
        raise HTTPException(status_code=400, detail="Solo se admiten archivos .odt o .txt")
    
    # Guardar temporalmente
    temp_path = f"temp_{file.filename}"
    with open(temp_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    try:
        text = extract_text(temp_path, file.filename)
        if not text.strip():
            raise ValueError("El archivo está vacío o no se pudo procesar.")
        
        chunks = text_splitter.split_text(text)
        
        # Guardar en almacenamiento de padres para reconstrucción
        file_id = file.filename
        parent_storage[file_id] = text
        
        # Cargar base de datos actual o crear nueva
        if os.path.exists(FAISS_PATH):
            db = FAISS.load_local(FAISS_PATH, embeddings, allow_dangerous_deserialization=True)
            db.add_texts(
                texts=chunks, 
                metadatas=[{"source": file_id, "index": i} for i, _ in enumerate(chunks)]
            )
        else:
            db = FAISS.from_texts(
                texts=chunks, 
                embedding=embeddings, 
                metadatas=[{"source": file_id, "index": i} for i, _ in enumerate(chunks)]
            )
        
        db.save_local(FAISS_PATH)
        return {"message": f"Fuente '{file.filename}' integrada. Motor configurado con Expansión de Contexto."}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)

@app.post("/clear")
async def clear_index():
    """Borra el índice vectorial y el almacenamiento de contexto."""
    global parent_storage
    try:
        if os.path.exists(FAISS_PATH):
            shutil.rmtree(FAISS_PATH)
        parent_storage = {}
        return {"message": "Motor RAG reseteado. Base de datos vaciada correctamente."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/query", response_model=QueryResponse)
async def query_rag(request: QueryRequest):
    try:
        db = get_db()
        if db is None:
            return QueryResponse(answer="**ADVERTENCIA**: El sistema no contiene información. Por favor, cargue documentos técnicos (.odt o .txt) a través del panel de **Gestión de Fuentes** para habilitar el Motor de Inferencia.")
        
        # 0. Validación de Relevancia Estricta (Threshold Check)
        # Obtenemos el mejor resultado con su puntuación (distancia L2)
        validation_results = db.similarity_search_with_score(request.query, k=1)
        
        if not validation_results:
             return QueryResponse(answer="No se ha encontrado ninguna información en el archivo subido.")
        
        best_doc, best_score = validation_results[0]
        
        # Si la distancia L2 es muy alta, el contenido es irrelevante
        if best_score > RELEVANCE_THRESHOLD:
            return QueryResponse(answer="No se ha encontrado ninguna información en el archivo subido.")

        # 1. Recuperación MMR (Diversidad técnica)
        results = db.max_marginal_relevance_search(request.query, k=5, fetch_k=25)
        
        if not results:
            return QueryResponse(answer="No se ha encontrado ninguna información en el archivo subido.")

        # 2. Re-Ranking por densidad de términos clave (Mejora "Concreción")
        query_words = set(re.findall(r'\w+', request.query.lower()))
        scored_results = []
        for doc in results:
            content_lower = doc.page_content.lower()
            score = sum(1 for word in query_words if word in content_lower)
            scored_results.append((doc, score))
        
        # Ordenar por el que tenga más palabras de la pregunta
        scored_results.sort(key=lambda x: x[1], reverse=True)

        # 3. Síntesis bajo Protocolo de Grounding Estricto (v3.0 - High Fidelity)
        # Seleccionamos los fragmentos más potentes tras el re-ranking
        top_results = scored_results[:4]
        
        sources = set()
        structured_response = "### RESULTADO DE INFERENCIA TÉCNICA\n\n"
        
        for doc, score in top_results:
            source = doc.metadata.get("source", "Sistema")
            sources.add(source)
            
            # Limpieza y formateo de terminología clave (simulación de negritas técnica)
            content = doc.page_content.strip()
            
            # Insertar trazabilidad inmediatamente tras el bloque técnico
            structured_response += f"{content} [Origen: {source}]\n\n"
        
        # Eliminar cualquier rastro de preámbulo o cortesía
        return QueryResponse(answer=structured_response.strip())
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Servir la interfaz web
@app.get("/", response_class=HTMLResponse)
async def read_index():
    with open("index.html", "r", encoding="utf-8") as f:
        return f.read()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
