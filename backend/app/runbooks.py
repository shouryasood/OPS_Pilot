import json
import os
from datetime import datetime, UTC
from typing import List, Dict, Any, Optional
from uuid import UUID

import structlog
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import SessionLocal
from app.models import Runbook

from backend.runbooks import schema as runbook_schema
from backend.runbooks.schema import RunbookSchema

logger = structlog.get_logger(__name__)

RUNBOOKS_DIR = "backend/runbooks"

def load_all_runbooks() -> List[RunbookSchema]:
    """Load all runbooks from the filesystem into memory"""
    runbooks: List[RunbookSchema] = []
    for filename in os.listdir(RUNBOOKS_DIR):
        if filename.endswith(".json"):
            try:
                with open(os.path.join(RUNBOOKS_DIR, filename), "r") as f:
                    data = json.load(f)
                    runbook = RunbookSchema(**data)
                    runbooks.append(runbook)
            except Exception as e:
                logger.error("failed to load runbook", filename=filename, error=str(e))
    return runbooks

def find_runbook_by_id(id: str) -> Optional[RunbookSchema]:
    """Find a runbook by its ID"""
    try:
        with open(os.path.join(RUNBOOKS_DIR, f"{id}.json"), "r") as f:
            data = json.load(f)
            return RunbookSchema(**data)
    except FileNotFoundError:
        return None
    except Exception as e:
        logger.error("failed to read runbook", id=id, error=str(e))
        return None

async def ingest_runbook(runbook: RunbookSchema, session: AsyncSession) -> Runbook:
    """Persist a runbook to the database"""
    existing = await session.scalar(select(Runbook).where(Runbook.id == runbook.id))
    if existing:
        existing.title = runbook.title
        existing.service = runbook.service
        existing.severity = runbook.severity
        existing.content = runbook.content.model_dump() if runbook.content else {}
        existing.metadata = runbook.metadata.model_dump() if runbook.metadata else {}
        existing.version = runbook.version
        existing.updated_at = datetime.now(UTC)
        await session.flush()
        return existing
    else:
        runbook_record = Runbook(
            id=runbook.id,
            title=runbook.title,
            service=runbook.service,
            severity=runbook.severity,
            content=runbook.content.model_dump() if runbook.content else {},
            metadata=runbook.metadata.model_dump() if runbook.metadata else {},
            version=runbook.version,
            created_at=datetime.now(UTC),
            updated_at=datetime.now(UTC),
        )
        session.add(runbook_record)
        await session.flush()
        return runbook_record

async def get_runbooks_by_service(service: str, session: AsyncSession) -> List[Runbook]:
    """Retrieve runbooks for a specific service"""
    result = await session.scalars(
        select(Runbook).where(Runbook.service == service).order_by(Runbook.title)
    )
    return list(result)

async def get_runbooks_by_symptom(symptom: str, session: AsyncSession) -> List[Runbook]:
    """Retrieve runbooks matching a symptom (simple text search)"""
    pattern = f"%{symptom.lower()}%"
    result = await session.scalars(
        select(Runbook).where(Runbook.title.ilike(pattern) | Runbook.content.cast(str).ilike(pattern))
    )
    return list(result)

async def semantic_search_runbooks(query: str, session: AsyncSession, limit: int = 10) -> List[Runbook]:
    """Perform semantic search on runbook content using pgvector if available"""
    try:
        result = await session.scalars(
            text(
                """
                SELECT r.* FROM runbooks r
                ORDER BY r.embedding <-> $1
                LIMIT $2
                """
            ),
            [query, limit]
        )
        runbooks = list(result)
        if runbooks:
            return runbooks
    except Exception:
        logger.warning("pgvector search unavailable, falling back to text search")
    pattern = f"%{query.lower()}%"
    result = await session.scalars(
        select(Runbook).where(Runbook.title.ilike(pattern) | Runbook.content.cast(str).ilike(pattern))
    )
    return list(result)

async def update_runbook_metadata(runbook_id: str, metadata_update: Dict[str, Any], session: AsyncSession) -> Optional[Runbook]:
    """Update runbook metadata fields"""
    runbook = await session.get(Runbook, runbook_id)
    if not runbook:
        return None
    current_meta = runbook.metadata or {}
    current_meta.update(metadata_update)
    runbook.metadata = current_meta
    runbook.updated_at = datetime.now(UTC)
    await session.flush()
    return runbook

async def get_runbook_versions(runbook_id: str, session: AsyncSession) -> List[Runbook]:
    """Retrieve all versions of a runbook"""
    result = await session.scalars(
        select(Runbook).where(Runbook.id == runbook_id).order_by(Runbook.created_at.desc())
    )
    return list(result)

"""Runbook management module.

Provides CRUD operations for runbooks stored as JSON files in the backend/runbooks/ directory.
Supports semantic search using pgvector when available.
"""

import json
import os
from datetime import datetime, UTC
from typing import List, Dict, Any, Optional
from uuid import UUID

import structlog
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import SessionLocal
from app.models import Runbook, RunbookMetadata

from backend.runbooks import schema as runbook_schema
from backend.runbooks.schema import RunbookSchema

logger = structlog.get_logger(__name__)

RUNBOOKS_DIR = "backend/runbooks"

def load_all_runbooks() -> List[RunbookSchema]:
    """Load all runbooks from the filesystem into memory"""
    runbooks: List[RunbookSchema] = []
    for filename in os.listdir(RUNBOOKS_DIR):
        if filename.endswith(".json"):
            try:
                with open(os.path.join(RUNBOOKS_DIR, filename), "r") as f:
                    data = json.load(f)
                    runbook = RunbookSchema(**data)
                    runbooks.append(runbook)
            except Exception as e:
                logger.error("failed to load runbook", filename=filename, error=str(e))
    return runbooks

def find_runbook_by_id(id: str) -> Optional[RunbookSchema]:
    """Find a runbook by its ID"""
    try:
        with open(os.path.join(RUNBOOKS_DIR, f"{id}.json"), "r") as f:
            data = json.load(f)
            return RunbookSchema(**data)
    except FileNotFoundError:
        return None
    except Exception as e:
        logger.error("failed to read runbook", id=id, error=str(e))
        return None

async def ingest_runbook(runbook: RunbookSchema, session: AsyncSession) -> Runbook:
    """Persist a runbook to the database"""
    # First check if runbook already exists by ID
    existing = await session.scalar(select(Runbook).where(Runbook.id == runbook.id))
    if existing:
        # Update existing runbook
        existing.title = runbook.title
        existing.service = runbook.service
        existing.severity = runbook.severity
        existing.content = runbook.content.model_dump() if runbook.content else {}
        existing.metadata = runbook.metadata.model_dump() if runbook.metadata else {}
        existing.version = runbook.version
        existing.updated_at = datetime.now(UTC)
        await session.flush()
        return existing
    else:
        # Create new runbook
        runbook_record = Runbook(
            id=runbook.id,
            title=runbook.title,
            service=runbook.service,
            severity=runbook.severity,
            content=runbook.content.model_dump() if runbook.content else {},
            metadata=runbook.metadata.model_dump() if runbook.metadata else {},
            version=runbook.version,
            created_at=datetime.now(UTC),
            updated_at=datetime.now(UTC),
        )
        session.add(runbook_record)
        await session.flush()
        return runbook_record

async def get_runbooks_by_service(service: str, session: AsyncSession) -> List[Runbook]:
    """Retrieve runbooks for a specific service"""
    result = await session.scalars(
        select(Runbook).where(Runbook.service == service).order_by(Runbook.title)
    )
    return list(result)

async def get_runbooks_by_symptom(symptom: str, session: AsyncSession) -> List[Runbook]:
    """Retrieve runbooks matching a symptom (simple text search)"""
    # Convert symptom to lowercase for case-insensitive matching
    pattern = f"%{symptom.lower()}%"
    result = await session.scalars(
        select(Runbook).where(Runbook.title.ilike(pattern) | Runbook.content.cast(str).ilike(pattern))
    )
    return list(result)

async def semantic_search_runbooks(query: str, session: AsyncSession, limit: int = 10) -> List[Runbook]:
    """Perform semantic search on runbook content using pgvector if available"""
    try:
        # Try pgvector search first
        result = await session.scalars(
            text(
                """
                SELECT r.* FROM runbooks r
                ORDER BY r.embedding <-> $1
                LIMIT $2
                """
            ),
            [query, limit]
        )
        runbooks = list(result)
        if runbooks:
            return runbooks
    except Exception:
        # pgvector not available or failed, fall back to text search
        logger.warning("pgvector search unavailable, falling back to text search")
    # Fallback to text search
    pattern = f"%{query.lower()}%"
    result = await session.scalars(
        select(Runbook).where(Runbook.title.ilike(pattern) | Runbook.content.cast(str).ilike(pattern))
    )
    return list(result)

async def update_runbook_metadata(
    runbook_id: str,
    metadata_update: Dict[str, Any],
    session: AsyncSession,
) -> Optional[Runbook]:
    """Update runbook metadata fields"""
    runbook = await session.get(Runbook, runbook_id)
    if not runbook:
        return None
    # Merge metadata
    current_meta = runbook.metadata or {}
    current_meta.update(metadata_update)
    runbook.metadata = current_meta
    runbook.updated_at = datetime.now(UTC)
    await session.flush()
    return runbook

async def get_runbook_versions(runbook_id: str, session: AsyncSession) -> List[Runbook]:
    """Retrieve all versions of a runbook"""
    result = await session.scalars(
        select(Runbook).where(Runbook.id == runbook_id).order_by(Runbook.created_at.desc())
    )
    return list(result)
