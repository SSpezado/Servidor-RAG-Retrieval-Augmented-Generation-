# 🚀 Motor de Inferencia RAG (FAISS & FastAPI)

[![Python](https://img.shields.io/badge/Python-3.14+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Framework-green.svg)](https://fastapi.tiangolo.com/)
[![FAISS](https://img.shields.io/badge/FAISS-VectorStore-orange.svg)](https://github.com/facebookresearch/faiss)
[![LangChain](https://img.shields.io/badge/LangChain-Integration-red.svg)](https://www.langchain.com/)

Un motor de búsqueda semántica avanzado diseñado para la recuperación y aumento de generación (RAG) de alta fidelidad. Este sistema permite ingerir documentos técnicos (.odt, .txt), vectorizarlos y realizar consultas semánticas precisas con trazabilidad total de fuentes.

---

## 🌟 Características Principales

- **Búsqueda Semántica**: Utiliza `all-MiniLM-L6-v2` para representaciones vectoriales densas.
- **Protocolo de Inferencia de Alta Fidelidad**: Respuestas estructuradas con "Grounding Estricto" para evitar alucinaciones.
- **Trazabilidad Total**: Cada fragmento de información indica su fuente original.
- **Interfaz Cyberpunk**: Frontend moderno con estética de terminal técnica, glassmorphism y animaciones fluidas.
- **Gestión Dinámica**: Capacidad para añadir, limpiar y consultar fuentes en tiempo real.

## 🛠️ Stack Tecnológico

- **Backend**: Python 3.14+, FastAPI, Uvicorn.
- **AI Core**: LangChain, HuggingFace Embeddings.
- **Base de Datos Vectorial**: FAISS (Facebook AI Similarity Search).
- **Frontend**: HTML5, CSS3 (Vanilla), JavaScript (ES6+).

---

## 🚀 Instalación y Uso

### 1. Clonar el repositorio
```bash
git clone https://github.com/SSpezado/Servidor-RAG-Retrieval-Augmented-Generation-
cd Servidor-RAG-Retrieval-Augmented-Generation-
```

### 2. Instalar dependencias
Se recomienda el uso de un entorno virtual:
```bash
py -m pip install -r requirements.txt
```

### 3. Ejecutar el Servidor
```bash
py server.py
```
El motor estará disponible en `http://localhost:8000`.

---

## 📂 Estructura del Proyecto

- `server.py`: Servidor API principal con FastAPI.
- `ingest.py`: Script para la ingesta inicial de documentos.
- `index.html`: Interfaz web interactiva.
- `requirements.txt`: Dependencias del sistema.
- `.gitignore`: Configuración para evitar subir archivos temporales e índices locales.

---

## 🌐 GitHub Pages (Showcase)

Este repositorio utiliza **GitHub Pages** como una vitrina estática de la interfaz. 
- **Demo Visual**: Puedes explorar el diseño de la interfaz directamente desde la web.
- **Nota**: Al ser un hosting estático, las funciones de búsqueda y carga requieren un backend activo ejecutándose localmente o en un servidor cloud.

---

## ✒️ Autor

Desarrollado por [SSpezado](https://github.com/SSpezado).
