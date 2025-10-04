from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List, Dict, Any
from app.deps.database import get_neo4j_session
from app.schemas.graph import IdeaCreate, TagAdd, LinkIdeas

router = APIRouter(prefix="/graph", tags=["graph"])

@router.post("/idea")
async def create_idea(data: IdeaCreate, session = Depends(get_neo4j_session)):
    q = '''
    MERGE (i:Idea {id:$id})
    SET i.title = $title
    RETURN i.id AS id
    '''
    try:
        result = await session.run(q, id=data.id, title=data.title)
        rec = await result.single()
        return {"id": rec["id"]}
    except Exception as e:
        raise HTTPException(500, f"Error creating idea: {e}")

@router.post("/tag")
async def add_tag(data: TagAdd, session = Depends(get_neo4j_session)):
    q = '''
    MATCH (i:Idea {id:$id})
    MERGE (t:Tag {name:$tag})
    MERGE (i)-[:TAGGED_WITH]->(t)
    RETURN i.id AS id, t.name AS tag
    '''
    try:
        result = await session.run(q, id=data.idea_id, tag=data.tag)
        rec = await result.single()
        return {"id": rec["id"], "tag": rec["tag"]}
    except Exception as e:
        raise HTTPException(500, f"Error tagging idea: {e}")

@router.post("/link")
async def link_ideas(data: LinkIdeas, session = Depends(get_neo4j_session)):
    q = '''
    MATCH (a:Idea {id:$src}), (b:Idea {id:$dst})
    MERGE (a)-[:LINKED_TO]->(b)
    RETURN a.id AS src, b.id AS dst
    '''
    try:
        result = await session.run(q, src=data.src_id, dst=data.dst_id)
        rec = await result.single()
        return {"src": rec["src"], "dst": rec["dst"]}
    except Exception as e:
        raise HTTPException(500, f"Error linking ideas: {e}")

@router.get("/neighbors")
async def neighbors(idea_id: str, depth: int = Query(2, ge=1, le=4), session = Depends(get_neo4j_session)):
    q = f"""
    MATCH (i:Idea {{id:$id}})-[:LINKED_TO|TAGGED_WITH*1..{depth}]-(n)
    WITH DISTINCT n
    RETURN labels(n) AS labels, n.id AS id LIMIT 100
    """
    try:
        result = await session.run(q, id=idea_id)
        # Correct async consumption
        records = []
        async for record in result:
            records.append(dict(record))
        return {"count": len(records), "nodes": records}
    except Exception as e:
        raise HTTPException(500, f"Error reading neighbors: {e}")

@router.get("/shortest_path")
async def shortest_path(src_id: str, dst_id: str, session = Depends(get_neo4j_session)):
    q = '''
    MATCH (a:Idea {id:$src}), (b:Idea {id:$dst}),
          p = shortestPath((a)-[:LINKED_TO*..5]-(b))
    RETURN [n IN nodes(p) | n.id] AS path
    '''
    try:
        result = await session.run(q, src=src_id, dst=dst_id)
        rec = await result.single()
        return {"path": rec["path"] if rec and rec["path"] is not None else []}
    except Exception as e:
        raise HTTPException(500, f"Error computing shortest path: {e}")
