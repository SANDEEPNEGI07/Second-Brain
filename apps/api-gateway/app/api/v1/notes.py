from fastapi import APIRouter, Depends, HTTPException
import asyncpg
import uuid
from typing import List
from app.deps.database import get_db_connection
from app.schemas.notes import NoteCreate, NoteResponse
from app.services.notes import NotesService

router = APIRouter(prefix="/notes", tags=["notes"])

# Mock user ID for now (will be replaced with real auth later)
MOCK_USER_ID = uuid.UUID('550e8400-e29b-41d4-a716-446655440000')

@router.post("/", response_model=NoteResponse)
async def create_note(
    note_data: NoteCreate,
    conn: asyncpg.Connection = Depends(get_db_connection)
):
    try:
        return await NotesService.create_note(conn, MOCK_USER_ID, note_data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating note: {str(e)}")

@router.get("/", response_model=List[NoteResponse])
async def get_notes(
    conn: asyncpg.Connection = Depends(get_db_connection)
):
    try:
        return await NotesService.get_all_notes(conn, MOCK_USER_ID)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching notes: {str(e)}")

@router.get("/search", response_model=List[NoteResponse])
async def search_notes(
    q: str,
    limit: int = 10,
    conn: asyncpg.Connection = Depends(get_db_connection)
):
    try:
        return await NotesService.search_notes(conn, q, MOCK_USER_ID, limit)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error searching notes: {str(e)}")
