# app/api/routes.py

import uuid
from typing import Optional

from fastapi import (
    APIRouter,
    File,
    HTTPException,
    UploadFile
)
from pydantic import BaseModel

from app.pipeline.chat_pipeline import ChatPipeline
from app.pipeline.study_pipeline import StudyPipeline
from app.dependencies.dependencies import (
    get_document_manager,
    get_ingestion_pipeline
)
from app.generation.factory import get_llm
from app.utils.document_manager import DocumentManager


router = APIRouter()
doc_manager = DocumentManager()

# =============================================================
# IN-MEMORY CONVERSATIONS
# =============================================================
conversations = {}


# =============================================================
# SCHEMAS
# =============================================================
class ChatRequest(BaseModel):
    conversation_id: Optional[str] = None
    question: str
    doc_ids: Optional[list] = []
    llm: str


class StudyRequest(BaseModel):
    conversation_id: Optional[str] = None
    topic: str
    doc_ids: Optional[list] = []
    llm: str


# =============================================================
# MODEL MAPPER
# =============================================================
def map_llm_provider(llm_name: str) -> str:
    llm_name = llm_name.strip().lower()

    mapping = {
        "qwen3-30b-a3b-thinking": "QWEN3-30B-A3B-THINKING",
        "mistralai/voxtral-mini-4b-realtime-2602":
            "MISTRALAI_VOXTRAL_MINI_4B_REALTIME_2602",
        "gpt-oss-120b": "GPT_OSS_120B",
        "google/gemma-4-31b": "GOOGLE_GEMMA_4_31B"
    }

    return mapping.get(
        llm_name,
        "QWEN3-30B-A3B-THINKING"
    )


# =============================================================
# HEALTH
# =============================================================
@router.get("/health")
def health():
    return {
        "status": "ok",
        "service": "NIO Backend"
    }


# =============================================================
# MODELS
# =============================================================
@router.get("/models")
def list_models():
    return {
        "models": [
            "Qwen3-30B-A3B-Thinking",
            "mistralai/Voxtral-Mini-4B-Realtime-2602",
            "gpt-oss-120b",
            "google/gemma-4-31B"
        ]
    }


# =============================================================
# CREATE CONVERSATION
# =============================================================
@router.post("/conversations")
def create_conversation():
    conv_id = str(uuid.uuid4())

    conversations[conv_id] = {
        "title": "Nouvelle discussion",
        "messages": []
    }

    return {
        "conversation_id": conv_id,
        "title": "Nouvelle discussion"
    }


# =============================================================
# GET ALL CONVERSATIONS
# =============================================================
@router.get("/conversations")
def get_conversations():
    return [
        {
            "conversation_id": cid,
            "title": data["title"]
        }
        for cid, data in conversations.items()
    ]


# =============================================================
# GET SINGLE CONVERSATION
# =============================================================
@router.get("/conversations/{conversation_id}")
def get_conversation(conversation_id: str):
    if conversation_id not in conversations:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found"
        )

    return conversations[conversation_id]["messages"]


# =============================================================
# DELETE CONVERSATION
# =============================================================
@router.delete("/conversations/{conversation_id}")
def delete_conversation(conversation_id: str):
    if conversation_id not in conversations:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found"
        )

    del conversations[conversation_id]

    return {
        "message": "Conversation deleted"
    }


# =============================================================
# CHAT
# =============================================================
@router.post("/chat")
async def chat(request: ChatRequest):

    conv_id = request.conversation_id

    if not conv_id or conv_id not in conversations:
        conv_id = str(uuid.uuid4())

        conversations[conv_id] = {
            "title": request.question[:40],
            "messages": []
        }

    conversations[conv_id]["messages"].append({
        "role": "user",
        "content": request.question
    })

    try:
        provider = map_llm_provider(request.llm)
        llm = get_llm(provider)

        pipeline = ChatPipeline(
            llm=llm
        )

        result = pipeline.run(
            question=request.question,
            doc_ids=request.doc_ids
        )

        answer = result["answer"]

    except Exception as e:
        print(f"❌ CHAT ERROR: {str(e)}")
        answer = f"Chat error: {str(e)}"
        result = {}

    conversations[conv_id]["messages"].append({
        "role": "assistant",
        "content": answer
    })

    return {
        "conversation_id": conv_id,
        "answer": answer,
        "sources": result.get("sources", [])
    }


# =============================================================
# STUDY
# =============================================================
@router.post("/study")
async def study(request: StudyRequest):

    conv_id = request.conversation_id

    if not conv_id or conv_id not in conversations:
        conv_id = str(uuid.uuid4())

        conversations[conv_id] = {
            "title": f"Study: {request.topic[:40]}",
            "messages": []
        }

    conversations[conv_id]["messages"].append({
        "role": "user",
        "content": f"[Study] {request.topic}"
    })

    try:
        if not request.doc_ids:
            raise HTTPException(
                status_code=400,
                detail="Study mode requires documents"
            )

        provider = map_llm_provider(request.llm)
        llm = get_llm(provider)

        pipeline = StudyPipeline(
            llm=llm
        )

        result = pipeline.run(
            doc_ids=request.doc_ids
        )

        answer = result.get(
            "study",
            "No study generated"
        )

    except Exception as e:
        print(f"❌ STUDY ERROR: {str(e)}")
        answer = f"Study error: {str(e)}"
        result = {}

    conversations[conv_id]["messages"].append({
        "role": "assistant",
        "content": answer
    })

    return {
        "conversation_id": conv_id,
        "answer": answer,
        "mode": result.get("mode", "study"),
        "laws_used": result.get("laws_used", []),
        "extracted_case": result.get(
            "extracted_case",
            {}
        )
    }


# =============================================================
# UPLOAD DOCUMENT
# =============================================================
@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...)
):
    try:
        doc = doc_manager.save_document(file)

        ingestion = get_ingestion_pipeline()

        processed_result = ingestion.ingest(
            doc["path"],
            doc["doc_id"]
        )

        return {
            "message": "Document uploaded successfully",
            "doc_id": doc["doc_id"],
            "processed": processed_result
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# =============================================================
# LIST DOCUMENTS
# =============================================================
@router.get("/documents")
def list_documents():
    return doc_manager.list_documents()


# =============================================================
# DELETE DOCUMENT
# =============================================================
@router.delete("/documents/{doc_id}")
def delete_document(doc_id: str):

    deleted = doc_manager.delete_document(
        doc_id
    )

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    return {
        "message": "Document deleted successfully"
    }