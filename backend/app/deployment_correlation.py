import httpx
from datetime import datetime, UTC, timedelta
from typing import List, Dict, Any, Optional
from uuid import UUID

import structlog
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import SessionLocal
from app.models import Incident

from github import Github

logger = structlog.get_logger(__name__)

# GitHub authentication token - should be configurable
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "")

def get_github_client():
    """Get GitHub client with authentication"""
    if GITHUB_TOKEN:
        return Github(token=GITHUB_TOKEN)
    return Github()

async def get_recent_deployments(
    repository: str,
    environment: str,
    hours: int = 24,
    session: Optional[AsyncSession] = None,
) -> List[Dict[str, Any]]:
    """Fetch recent deployments from GitHub API"""
    if not session:
        session = SessionLocal()
    try:
        gh = get_github_client()
        repo = gh.get_repo(repository)
        deployments = list(repo.get_deployments())
        cutoff = datetime.now(UTC) - timedelta(hours=hours)

        recent_deployments = []
        for dep in deployments:
            deployment_time = dep.created_at.replace(tzinfo=UTC)
            if deployment_time > cutoff:
                deployment_info = {
                    "id": dep.id,
                    "sha": dep.sha,
                    "ref": dep.ref,
                    "environment": dep.environment,
                    "created_at": dep.created_at.isoformat(),
                }
                if not environment or deployment_info["environment"] == environment:
                    recent_deployments.append(deployment_info)
        return recent_deployments
    except Exception as e:
        logger.error("github_deployment_fetch_failed", repository=repository, error=str(e))
        return []

async def get_deployment_commits(
    repository: str,
    sha: str,
    session: Optional[AsyncSession] = None,
) -> List[Dict[str, Any]]:
    """Get commit details for a specific deployment SHA"""
    if not session:
        session = SessionLocal()
    try:
        gh = get_github_client()
        repo = gh.get_repo(repository)
        commits = list(repo.get_commits(sha=sha, per_page=50))
        commit_data = []
        for commit in commits:
            commit_info = {
                "sha": commit.sha,
                "message": commit.commit.message,
                "author": commit.commit.author.name if commit.commit.author else None,
                "date": commit.commit.author.date.isoformat() if commit.commit.author else None,
                "files_changed": len(commit.files),
            }
            commit_data.append(commit_info)
        return commit_data
    except Exception as e:
        logger.error("github_commit_fetch_failed", repository=repository, sha=sha, error=str(e))
        return []

async def get_deployment_release_metadata(
    repository: str,
    tag_name: str | None = None,
    session: Optional[AsyncSession] = None,
) -> Optional[Dict[str, Any]]:
    """Get release metadata for a deployment"""
    if not session:
        session = SessionLocal()
    try:
        gh = get_github_client()
        repo = gh.get_repo(repository)
        if tag_name:
            release = repo.get_release_by_tag_name(tag_name)
        else:
            releases = list(repo.get_releases())
            if releases:
                release = releases[0]
            else:
                return None
        release_info = {
            "tag_name": release.tag_name,
            "name": release.name,
            "draft": release.draft,
            "prerelease": release.prerelease,
            "published_at": release.published_at.isoformat() if release.published_at else None,
        }
        return release_info
    except Exception as e:
        logger.error("github_release_fetch_failed", repository=repository, error=str(e))
        return None

async def correlate_incident_with_deployments(
    incident: Incident,
    session: AsyncSession,
) -> Dict[str, Any]:
    """Generate deployment correlation hypothesis for an incident"""
    incident_time = incident.created_at.replace(tzinfo=UTC)
    cutoff = incident_time - timedelta(hours=2)
    recent_deployments = await get_recent_deployments(
        repository="shouryasood/OPS_Pilot",
        environment=incident.environment,
        hours=48,
        session=session,
    )

    correlated_deployments = []
    for dep in recent_deployments:
        dep_time = datetime.fromisoformat(dep["created_at"]).replace(tzinfo=UTC)
        if dep_time > cutoff and dep_time < incident_time:
            correlated_deployments.append({
                "id": dep["id"],
                "sha": dep["sha"],
                "environment": dep["environment"],
            })

    correlation_result = {
        "incident_id": str(incident.id),
        "incident_created": incident.created_at.isoformat(),
        "correlating_deployments": correlated_deployments,
        "correlation_strength": len(correlated_deployments),
        "hypothesis": f"Incident may be related to deployment {correlated_deployments[0]['sha'][:8]} if multiple deployments occurred within the incident window" if correlated_deployments else "No correlating deployments found within 2 hours of incident onset",
    }

    return correlation_result

async def update_incident_with_correlation(
    incident_id: UUID,
    correlation_data: Dict[str, Any],
    session: AsyncSession,
) -> Incident:
    """Update incident with deployment correlation metadata"""
    incident = await session.get(Incident, incident_id)
    if not incident:
        raise ValueError(f"Incident {incident_id} not found")
    incident_metadata = incident.metadata or {}
    incident_metadata["deployment_correlation"] = correlation_data
    incident.metadata = incident_metadata
    incident.updated_at = datetime.now(UTC)
    await session.flush()
    return incident

"""Deployment correlation module.

Correlates incident onset with recent GitHub deployments and other deployment events.
Provides hypothesis generation for deployment-related incidents.
"""

from datetime import datetime, UTC, timedelta
from typing import List, Dict, Any, Optional
from uuid import UUID

import structlog
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import SessionLocal
from app.models import Incident

from github import Github

logger = structlog.get_logger(__name__)

async def get_recent_deployments(
    repository: str,
    environment: str,
    hours: int = 24,
    session: Optional[AsyncSession] = None,
) -> List[Dict[str, Any]:
    """Fetch recent deployments from GitHub API"""
    if not session:
        session = SessionLocal()
    try:
        gh = Github()
        repo = gh.get_repo(repository)
        deployments = list(repo.get_deployments())
        cutoff = datetime.now(UTC) - timedelta(hours=hours)

        recent_deployments = []
        for dep in deployments:
            deployment_time = dep.created_at.replace(tzinfo=UTC)
            if deployment_time > cutoff:
                deployment_info = {
                    "id": dep.id,
                    "sha": dep.sha,
                    "ref": dep.ref,
                    "environment": dep.environment,
                    "created_at": dep.created_at.isoformat(),
                }
                if not environment or deployment_info["environment"] == environment:
                    recent_deployments.append(deployment_info)
        return recent_deployments
    except Exception as e:
        logger.error("github_deployment_fetch_failed", repository=repository, error=str(e))
        return []

async def get_deployment_commits(
    repository: str,
    sha: str,
    session: Optional[AsyncSession] = None,
) -> List[Dict[str, Any]:
    """Get commit details for a specific deployment SHA"""
    if not session:
        session = SessionLocal()
    try:
        gh = Github()
        repo = gh.get_repo(repository)
        commits = list(repo.get_commits(sha=sha, per_page=50))
        commit_data = []
        for commit in commits:
            commit_info = {
                "sha": commit.sha,
                "message": commit.commit.message,
                "author": commit.commit.author.name if commit.commit.author else None,
                "date": commit.commit.author.date.isoformat() if commit.commit.author else None,
                "files_changed": len(commit.files),
            }
            commit_data.append(commit_info)
        return commit_data
    except Exception as e:
        logger.error("github_commit_fetch_failed", repository=repository, sha=sha, error=str(e))
        return []

async def get_deployment_release_metadata(
    repository: str,
    tag_name: str | None = None,
    session: Optional[AsyncSession] = None,
) -> Optional[Dict[str, Any]:
    """Get release metadata for a deployment"""
    if not session:
        session = SessionLocal()
    try:
        gh = Github()
        repo = gh.get_repo(repository)
        if tag_name:
            release = repo.get_release_by_tag_name(tag_name)
        else:
            releases = list(repo.get_releases())
            if releases:
                release = releases[0]
            else:
                return None
        release_info = {
            "tag_name": release.tag_name,
            "name": release.name,
            "draft": release.draft,
            "prerelease": release.prerelease,
            "published_at": release.published_at.isoformat() if release.published_at else None,
        }
        return release_info
    except Exception as e:
        logger.error("github_release_fetch_failed", repository=repository, error=str(e))
        return None

async def correlate_incident_with_deployments(
    incident: Incident,
    session: AsyncSession,
) -> Dict[str, Any]:
    """Generate deployment correlation hypothesis for an incident"""
    incident_time = incident.created_at.replace(tzinfo=UTC)
    cutoff = incident_time - timedelta(hours=2)
    recent_deployments = await get_recent_deployments(
        repository="shouryasood/OPS_Pilot",
        environment=incident.environment,
        hours=48,
        session=session,
    )

    correlated_deployments = []
    for dep in recent_deployments:
        dep_time = datetime.fromisoformat(dep["created_at"]).replace(tzinfo=UTC)
        if dep_time > cutoff and dep_time < incident_time:
            correlated_deployments.append({
                "id": dep["id"],
                "sha": dep["sha"],
                "environment": dep["environment"],
            })

    correlation_result = {
        "incident_id": str(incident.id),
        "incident_created": incident.created_at.isoformat(),
        "correlating_deployments": correlated_deployments,
        "correlation_strength": len(correlated_deployments),
        "hypothesis": f"Incident may be related to deployment {correlated_deployments[0]['sha'][:8]} if multiple deployments occurred within the incident window" if correlated_deployments else "No correlating deployments found within 2 hours of incident onset",
    }

    return correlation_result

async def update_incident_with_correlation(
    incident_id: UUID,
    correlation_data: Dict[str, Any],
    session: AsyncSession,
) -> Incident:
    """Update incident with deployment correlation metadata"""
    incident = await session.get(Incident, incident_id)
    if not incident:
        raise ValueError(f"Incident {incident_id} not found")
    incident_metadata = incident.metadata or {}
    incident_metadata["deployment_correlation"] = correlation_data
    incident.metadata = incident_metadata
    incident.updated_at = datetime.now(UTC)
    await session.flush()
    return incident
