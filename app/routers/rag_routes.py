from fastapi import APIRouter, UploadFile, File, Depends, BackgroundTasks, HTTPException
from app.services.rag_services import process_pdf_service, query_knowledge_base
from app.dependencies.auth_dep import get_current_user
from app.models.auth_models import User
import os
import uuid

router = APIRouter(prefix="/rag", tags=["RAG - KnowledgeBase"])


@router.post("/upload")
async def upload_pdf(background_tasks: BackgroundTasks, file: UploadFile = File(...), current_user: User = Depends(get_current_user)):
   pass
@router.post("/query")
async def ask_question(query: str, current_user: User = Depends(get_current_user)):
   pass