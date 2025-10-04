import asyncpg
import uuid
from typing import List, Optional
from sentence_transformers import SentenceTransformer
import json
from app.schemas.notes import NoteCreate, NoteUpdate, NoteResponse

# Load embedding model
embedding_model = SentenceTransformer('all-MiniLM-L6-v2')

class NotesService:
    @staticmethod
    async def create_note(conn: asyncpg.Connection, user_id: uuid.UUID, note_data: NoteCreate) -> NoteResponse:
        # Generate embedding
        embedding = embedding_model.encode(note_data.content)
        # Format as PostgreSQL vector
        embedding_str = '[' + ','.join(map(str, embedding.tolist())) + ']'
        
        # Simpler query without type casting
        query = '''
            INSERT INTO notes (user_id, content, tags, embedding)
            VALUES ($1, $2, $3, $4)
            RETURNING id, user_id, content, tags, created_at
        '''
        row = await conn.fetchrow(
            query, 
            user_id, 
            note_data.content, 
            note_data.tags,
            embedding_str
        )
        
        return NoteResponse(
            id=row['id'],
            user_id=row['user_id'],
            content=row['content'],
            tags=row['tags'],
            created_at=row['created_at']
        )
    
    @staticmethod
    async def search_notes(conn: asyncpg.Connection, query_text: str, user_id: uuid.UUID, limit: int = 10) -> List[NoteResponse]:
        # Generate query embedding  
        query_embedding = embedding_model.encode(query_text)
        embedding_str = '[' + ','.join(map(str, query_embedding.tolist())) + ']'
        
        # Search with cosine distance
        search_query = '''
            SELECT id, user_id, content, tags, created_at,
                   1 - (embedding <=> $1) as similarity_score
            FROM notes 
            WHERE user_id = $2
            ORDER BY embedding <=> $1
            LIMIT $3
        '''
        rows = await conn.fetch(search_query, embedding_str, user_id, limit)
        
        return [
            NoteResponse(
                id=row['id'],
                user_id=row['user_id'],
                content=row['content'],
                tags=row['tags'],
                created_at=row['created_at'],
                similarity_score=float(row['similarity_score']) if row['similarity_score'] else None
            )
            for row in rows
        ]
    
    @staticmethod
    async def get_all_notes(conn: asyncpg.Connection, user_id: uuid.UUID, limit: int = 50) -> List[NoteResponse]:
        query = '''
            SELECT id, user_id, content, tags, created_at
            FROM notes 
            WHERE user_id = $1
            ORDER BY created_at DESC
            LIMIT $2
        '''
        rows = await conn.fetch(query, user_id, limit)
        
        return [
            NoteResponse(
                id=row['id'],
                user_id=row['user_id'],
                content=row['content'],
                tags=row['tags'],
                created_at=row['created_at']
            )
            for row in rows
        ]
