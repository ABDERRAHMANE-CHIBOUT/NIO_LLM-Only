# app/dependencies/dependencies.py

from app.utils.document_manager import DocumentManager
from app.pipeline.ingestion_pipeline import IngestionPipeline
from app.generation.llm import LLM


# -------------------------
# Singletons
# -------------------------
_doc_manager = None
_llm = None
_ingestion_pipeline = None


# -------------------------
# Document Manager
# -------------------------
def get_document_manager():
    global _doc_manager

    if _doc_manager is None:
        _doc_manager = DocumentManager()

    return _doc_manager


# -------------------------
# LLM
# -------------------------
def get_llm():
    global _llm

    if _llm is None:
        _llm = LLM(
            model_name="your_model_name"
        )

    return _llm


# -------------------------
# Ingestion Pipeline
# -------------------------
def get_ingestion_pipeline():
    global _ingestion_pipeline

    if _ingestion_pipeline is None:
        _ingestion_pipeline = IngestionPipeline()

    return _ingestion_pipeline