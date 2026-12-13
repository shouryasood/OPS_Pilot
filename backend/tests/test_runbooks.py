import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from app.runbooks import ingest_runbook, find_runbook_by_id, get_runbooks_by_service, get_runbooks_by_symptom, semantic_search_runbooks, update_runbook_metadata
from app.models import Runbook
from backend.runbooks.schema import RunbookSchema

@pytest.fixture
async def runbook_data():
    return RunbookSchema(
        id="test-runbook",
        title="Test Runbook",
        version="1.0.0",
        service="payment-service",
        severity="medium",
        content={
            "description": "Test description",
            "steps": [{"id": "step1", "title": "Step 1", "action": "check"}],
        },
        metadata={
            "author": "Test Author",
            "created_at": "2024-01-01T00:00:00Z",
            "source": "https://example.com",
        },
    )

@pytest.mark.asyncio
aasync def test_runbook_workflow(session: AsyncSession, runbook_data: RunbookSchema):
    # Ingest new runbook
    result = await ingest_runbook(runbook_data, session)
    assert result.id == runbook_data.id
    assert result.title == runbook_data.title
    
    # Find by ID
    found = find_runbook_by_id(runbook_data.id)
    assert found is not None
    assert found.id == runbook_data.id
    
    # Service-based retrieval
    results = await get_runbooks_by_service("payment-service", session)
    assert len(results) >= 1
    
    # Symptom-based search
    results = await get_runbooks_by_symptom("cpu", session)
    assert isinstance(results, list)
    
    # Semantic search
    results = await semantic_search_runbooks("CPU performance", session)
    assert isinstance(results, list)
    
    # Update metadata
    updated = await update_runbook_metadata(runbook_data.id, {"tags": ["test"], "estimated_resolution_mins": 30}, session)
    assert updated is not None
    assert "test" in updated.metadata.get("tags", [])
    assert updated.metadata.get("estimated_resolution_mins") == 30

@pytest.mark.asyncio
aasync def test_runbook_versions(session: AsyncSession, runbook_data: RunbookSchema):
    # Create initial version
    v1 = await ingest_runbook(runbook_data, session)
    
    # Update to new version
    v2_data = runbook_data.model_copy()
    v2_data.version = "1.1.0"
    v2_data.title = "Updated Title"
    v2 = await ingest_runbook(v2_data, session)
    
    # Get all versions
    versions = await app.runbooks.get_runbook_versions(runbook_data.id, session)
    assert len(versions) == 2
    assert versions[0].version == "1.1.0"
    assert versions[1].version == "1.0.0"

import asyncio
import os
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.pool import NullPool
from app.database import get_db
from app.runbooks import ingest_runbook, find_runbook_by_id, get_runbooks_by_service, get_runbooks_by_symptom, semantic_search_runbooks
from backend.runbooks.schema import RunbookSchema

async def test_runbooks():
    engine = create_async_engine('sqlite+aiosqlite:///:memory:', poolclass=NullPool)
    async with engine.begin() as conn:
        await conn.run_sync(lambda: __import__('app.models').Base.metadata.create_all(conn))
    async with get_db() as session:
        # Test ingest
        runbook = RunbookSchema(
            id='test-runbook',
            title='Test Runbook',
            version='1.0.0',
            service='payment-service',
            severity='medium',
            content={'description': 'Test description', 'steps': [{'id': 'step1', 'title': 'Step 1', 'action': 'check'}]},
            metadata={'author': 'Test Author', 'created_at': '2024-01-01T00:00:00Z', 'source': 'https://example.com'}
        )
        result = await ingest_runbook(runbook, session)
        assert result.id == 'test-runbook'
        
        # Test find by ID
        found = find_runbook_by_id('test-runbook')
        assert found is not None
        assert found.id == 'test-runbook'
        
        # Test service filter
        results = await get_runbooks_by_service('payment-service', session)
        assert len(results) >= 1
        
        # Test symptom search
        results = await get_runbooks_by_symptom('cpu', session)
        assert isinstance(results, list)
        
        # Test semantic search
        results = await semantic_search_runbooks('CPU performance', session)
        assert isinstance(results, list)
        
        print('All runbook tests passed')

if __name__ == '__main__':
    asyncio.run(test_runbooks())

"""Runbook management tests.

Tests runbook ingestion, retrieval, and search functionality.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.runbooks import (
    ingest_runbook,
    find_runbook_by_id,
    get_runbooks_by_service,
    get_runbooks_by_symptom,
    semantic_search_runbooks,
    update_runbook_metadata,
)
from app.models import Runbook
from backend.runbooks import schema as runbook_schema
from backend.runbooks.schema import RunbookSchema

@pytest.fixture
async def runbook_data():
    return RunbookSchema(
        id="test-runbook",
        title="Test Runbook",
        version="1.0.0",
        service="payment-service",
        severity="medium",
        content={
            "description": "Test description",
            "steps": [
                {"id": "step1", "title": "Step 1", "action": "check"}
            ],
        },
        metadata={
            "author": "Test Author",
            "created_at": "2024-01-01T00:00:00Z",
            "source": "https://example.com",
        },
    )

@pytest.mark.asyncio
async def test_ingest_runbook(session: AsyncSession, runbook_data: RunbookSchema):
    # Test creating a new runbook
    runbook = await ingest_runbook(runbook_data, session)
    assert runbook.id == runbook_data.id
    assert runbook.title == runbook_data.title
    assert runbook.service == runbook_data.service
    assert runbook.version == runbook_data.version
    # Test updating existing runbook
    updated_data = runbook_data.model_copy()
    updated_data.title = "Updated Title"
    updated_data.version = "1.1.0"
    updated_runbook = await ingest_runbook(updated_data, session)
    assert updated_runbook.title == "Updated Title"
    assert updated_runbook.version == "1.1.0"

@pytest.mark.asyncio
aasync def test_find_runbook_by_id(session: AsyncSession, runbook_data: RunbookSchema):
    await ingest_runbook(runbook_data, session)
    result = find_runbook_by_id(runbook_data.id)
    assert result is not None
    assert result.id == runbook_data.id
    # Test non-existent runbook
    assert find_runbook_by_id("nonexistent") is None

@pytest.mark.asyncio
aasync def test_get_runbooks_by_service(session: AsyncSession, runbook_data: RunbookSchema):
    await ingest_runbook(runbook_data, session)
    # Create another runbook for different service
    other_data = runbook_data.model_copy()
    other_data.id = "other-service"
    other_data.service = "other-service"
    await ingest_runbook(other_data, session)
    results = await get_runbooks_by_service("payment-service", session)
    assert len(results) == 1
    assert results[0].id == runbook_data.id

@pytest.mark.asyncio
aasync def test_get_runbooks_by_symptom(session: AsyncSession, runbook_data: RunbookSchema):
    await ingest_runbook(runbook_data, session)
    # Create runbook with matching symptom in title
    symptom_data = runbook_data.model_copy()
    symptom_data.id = "symptom-match"
    symptom_data.title = "High CPU troubleshooting"
    await ingest_runbook(symptom_data, session)
    # Create runbook with non-matching symptom
    non_match = runbook_data.model_copy()
    non_match.id = "no-match"
    non_match.title = "Memory pressure guide"
    await ingest_runbook(non_match, session)
    results = await get_runbooks_by_symptom("cpu", session)
    assert len(results) >= 1
    assert any(r.id == "symptom-match" for r in results)

@pytest.mark.asyncio
aasync def test_semantic_search_runbooks(session: AsyncSession, runbook_data: RunbookSchema):
    await ingest_runbook(runbook_data, session)
    # Create runbook with matching content
    content_data = runbook_data.model_copy()
    content_data.id = "content-match"
    content_data.content = {
        "description": "This runbook mentions CPU usage and performance issues",
        "steps": [],
    }
    await ingest_runbook(content_data, session)
    results = await semantic_search_runbooks("CPU performance", session)
    assert len(results) >= 1
    assert any(r.id == "content-match" for r in results)

@pytest.mark.asyncio
aasync def test_update_runbook_metadata(session: AsyncSession, runbook_data: RunbookSchema):
    await ingest_runbook(runbook_data, session)
    update_data = {"tags": ["test"], "estimated_resolution_mins": 30}
    updated = await update_runbook_metadata(runbook_data.id, update_data, session)
    assert updated is not None
    assert "test" in updated.metadata.get("tags", [])
    assert updated.metadata.get("estimated_resolution_mins") == 30
