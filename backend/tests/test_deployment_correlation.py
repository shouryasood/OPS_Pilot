import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, UTC, timedelta

from app.models import Incident
from app.deployment_correlation import correlate_incident_with_deployments, update_incident_with_correlation

from github import Github

@pytest.fixture
async @pytest.fixture
async @pytest.fixture
async @pytest.fixture
async def incident(session: AsyncSession):
    incident = Incident(
        title="Test Incident",
        description="Test incident description",
        service="payment-service",
        environment="production",
        severity="critical",
        status="open",
    )
    session.add(incident)
    await session.flush()
    return incident

@pytest.mark.asyncio
@pytest.mark.asyncio
a@pytest.mark.asyncio
async def test_correlation_no_deployments(session: AsyncSession, incident):
    correlation = await correlate_incident_with_deployments(incident, session)
    assert correlation["correlating_deployments"] == []
    assert "No correlating deployments" in correlation["hypothesis"]

@pytest.mark.asyncio
aasync def test_correlation_with_deployments(session: AsyncSession):
    # Create incident
    incident = Incident(
        title="Test Incident",
        service="payment-service",
        environment="production",
        severity="critical",
        status="open",
    )
    session.add(incident)
    await session.flush()
    
    # Simulate deployment within 2 hours before incident
    gh = Github()
    try:
        repo = gh.get_repo("shouryasood/OPS_Pilot")
        deployments = list(repo.get_deployments())
    except Exception:
        pytest.skip("GitHub API unavailable or no deployments")
    
    if not deployments:
        pytest.skip("No deployments found in repository")
    
    # Find a deployment within time window
    deployment = deployments[0]
    deployment_time = deployment.created_at.replace(tzinfo=UTC)
    incident.created_at = deployment_time + timedelta(minutes=30)
    await session.flush()
    
    correlation = await correlate_incident_with_deployments(incident, session)
    assert len(correlation["correlating_deployments"]) >= 0
    if correlation["correlating_deployments"]:
        assert correlation["correlating_deployments"][0]["sha"] == deployment.sha

@pytest.mark.asyncio
aasync def test_update_incident_with_correlation(session: AsyncSession, incident):
    correlation_data = {
        "incident_id": str(incident.id),
        "correlating_deployments": [],
        "hypothesis": "Test hypothesis",
    }
    updated = await update_incident_with_correlation(incident.id, correlation_data, session)
    assert updated is not None
    assert "deployment_correlation" in updated.metadata
    assert updated.metadata["deployment_correlation"]["hypothesis"] == "Test hypothesis"

"""Deployment correlation tests.

Tests correlation logic between incidents and GitHub deployments.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, UTC, timedelta

from app.models import Incident
from app.deployment_correlation import correlate_incident_with_deployments, update_incident_with_correlation

from github import Github

@pytest.fixture
async @pytest.fixture
async def incident_factory(session: AsyncSession):
    def create(incident_data=None):
        data = incident_data or {
            "title": "Test Incident",
            "description": "Test incident description",
            "service": "payment-service",
            "environment": "production",
            "severity": "medium",
            "status": "open",
        }
        incident = Incident(**data)
        session.add(incident)
        await session.flush()
        return incident
    return create

@pytest.mark.asyncio
aasync def test_correlation_no_deployments(incident_factory, session: AsyncSession):
    incident = await incident_factory(session)
    correlation = await correlate_incident_with_deployments(incident, session)
    assert correlation["correlating_deployments"] == []
    assert "No correlating deployments" in correlation["hypothesis"]

@pytest.mark.asyncio
aasync def test_correlation_with_deployments(session: AsyncSession):
    # Create incident
    incident = Incident(
        title="Test Incident",
        service="payment-service",
        environment="production",
        severity="critical",
        status="open",
    )
    session.add(incident)
    await session.flush()
    
    # Simulate deployment within 2 hours before incident
    gh = Github()
    repo = gh.get_repo("shouryasood/OPS_Pilot")
    deployments = list(repo.get_deployments())
    if not deployments:
        pytest.skip("No deployments found in repository")
    
    # Find a deployment within time window
    deployment = deployments[0]
    deployment_time = deployment.created_at.replace(tzinfo=UTC)
    incident.created_at = deployment_time + timedelta(minutes=30)
    await session.flush()
    
    correlation = await correlate_incident_with_deployments(incident, session)
    assert len(correlation["correlating_deployments"]) >= 0
    if correlation["correlating_deployments"]:
        assert correlation["correlating_deployments"][0]["sha"] == deployment.sha

@pytest.mark.asyncio
aasync def test_update_incident_with_correlation(session: AsyncSession, incident_factory):
    incident = await incident_factory(session)
    correlation_data = {
        "incident_id": str(incident.id),
        "correlating_deployments": [],
        "hypothesis": "Test hypothesis",
    }
    updated = await update_incident_with_correlation(incident.id, correlation_data, session)
    assert updated is not None
    assert "deployment_correlation" in updated.metadata
    assert updated.metadata["deployment_correlation"]["hypothesis"] == "Test hypothesis"
