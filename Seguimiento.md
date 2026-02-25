# Retrospectiva Técnica Integral: Motor de Inferencia RAG
**Documento de Seguimiento y Auditoría de Arquitectura**
**Rol:** Senior Solutions Architect

---

## 1. Análisis de Trazabilidad Cronológica

El desarrollo del proyecto se ha segmentado en fases evolutivas para transformar un documento estático en un motor de inferencia dinámico de alta fidelidad.

| Hito | Fase | Descripción Técnica |
| :--- | :--- | :--- |
| **H01** | Ingesta Inicial | Extracción de `Documentacion.odt` y normalización a `UTF-8`. |
| **H02** | Base de Datos | Configuración inicial de almacenamiento vectorial y embeddings. |
| **H03** | Pivot de Stack | Transición crítica de ChromaDB a **FAISS** debido a incompatibilidades de runtime. |
| **H04** | Capa de API | Despliegue de **FastAPI** con endpoints de consulta y carga dinámica (`/upload`). |
| **H05** | UI Evolution | Diseño de interfaz futurista con panel de gestión de fuentes lateral. |
| **H06** | Optimización | Implementación de **MMR (Max Marginal Relevance)** y re-ranking por términos. |
| **H07** | Blindaje Final | Inclusión de **Threshold Check (L2)** y Protocolo de Grounding Estricto v3.1. |

---

## 2. Root Cause Analysis (RCA) de Puntos de Fricción

### F01: Incompatibilidad de Librerías en Python 3.14
- **Síntoma**: Fallo crítico en la inicialización de ChromaDB.
- **Root Cause**: Desajuste entre Pydantic v1 (requerido por versiones antiguas de ChromaDB) y las nuevas restricciones de tipos de Python 3.14.
- **Mitigación**: Sustitución de la dependencia de ChromaDB por **FAISS-CPU**, eliminando la capa de gestión de metadatos pesada a favor de una solución más ligera y compatible con el runtime actual.

### F02: Relevancia Semántica Insuficiente (Alucinaciones)
- **Síntoma**: El motor respondía a preguntas fuera de contexto con fragmentos irrelevantes.
- **Root Cause**: La búsqueda por similitud de coseno pura siempre devuelve el "mejor resultado", aunque este no tenga relación real con la consulta.
- **Mitigación**: Implementación de un **Umbral de Distancia L2 Estricto (Threshold = 1.0)**. Si la distancia vectorial excede el límite, el sistema aborta la inferencia y activa el mensaje de error estandarizado.

### F03: Error de Dependencia en Caliente
- **Síntoma**: Error 500 al realizar consultas tras la optimización avanzada.
- **Root Cause**: Falta del módulo `re` en las importaciones tras una edición rápida del código.
- **Mitigación**: Hot-fix inmediato añadiendo la importación y validando el reinicio del servidor mediante el sistema de carga dinámica de Uvicorn.

---

## 3. Deuda Técnica y Gestión de la Escalabilidad

### Deuda Técncica Generada
- **Persistencia de Padres**: El almacenamiento de los párrafos originales (`parent_storage`) reside actualmente en la memoria RAM del proceso (diccionario global). En un entorno de producción con miles de usuarios, esto causaría un desbordamiento de memoria.
- **Ranking Lineal**: El re-ranking final se ejecuta en la CPU de forma secuencial. Para bases de datos con millones de fragmentos, se requeriría una capa de re-ranking paralela o un Cross-Encoder.

### Medidas de Mitigación Aplicadas
- **Limpieza Manual**: Se implementó el endpoint `/clear` para permitir al usuario gestionar el ciclo de vida de los datos y evitar el bloat de memoria en sesiones largas.
- **Re-indexing Dinámico**: Se optimizó la ingesta para que no sea necesario reiniciar el servicio al añadir conocimiento.

---

## 4. Evaluación del Estado Actual (As-Is vs To-Be)

| Objetivo Inicial | Estado As-Is | Evaluación |
| :--- | :--- | :--- |
| **Fidelidad Documental** | Grounding Estricto v3.1 | **Superado**: El sistema es más restrictivo que el diseño original. |
| **Trazabilidad** | Mapeo por Afirmación | **Completado**: Auditoría granular por cada bloque de datos. |
| **Usabilidad** | Web UI Premium | **Destacado**: Interfaz fluida con gestión de fuentes en tiempo real. |
| **Estabilidad** | Stack FAISS en Py 3.14 | **Estable**: Funcionamiento continuo bajo carga dinámica. |

### Conclusión Arquitectónica
El sistema ha alcanzado un estado de **madurez operativa alta**. La solución actual es **estable** y extremadamente **exacta**, cumpliendo con los requisitos de seguridad técnica más exigentes. La escalabilidad es adecuada para un entorno departamental, necesitando una transición a almacenamiento externo (Redis/PostgreSQL pgvector) únicamente en caso de crecimiento masivo de la base de documentos.

---
**Fdo:** *Senior Solutions Architect*
**Fecha:** 25 de febrero de 2026
