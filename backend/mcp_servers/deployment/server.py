"""Read-only GitHub repository metadata. Owner and repository come only from config."""

import asyncio
import os
import re

import httpx
from mcp.server.fastmcp import FastMCP

from mcp_servers.policy import bounded_object

server = FastMCP("OpsPilot deployment metadata")
OWNER = os.getenv("OPSPILOT_MCP_GITHUB_OWNER", "")
REPOSITORY = os.getenv("OPSPILOT_MCP_GITHUB_REPOSITORY", "")
TOKEN = os.getenv("OPSPILOT_MCP_GITHUB_TOKEN", "")
API = os.getenv("OPSPILOT_MCP_GITHUB_API", "https://api.github.com").rstrip("/")
SLUG = re.compile(r"^[A-Za-z0-9_.-]{1,100}$")


def _repo_path() -> str:
    if not SLUG.fullmatch(OWNER) or not SLUG.fullmatch(REPOSITORY):
        raise ValueError("GitHub repository allowlist is not configured")
    return f"/repos/{OWNER}/{REPOSITORY}"


async def _get(path: str, params: dict | None = None) -> object:
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    async with httpx.AsyncClient(
        timeout=5, follow_redirects=False, headers=headers
    ) as http:
        for attempt in range(2):
            response = await asyncio.wait_for(
                http.get(f"{API}{path}", params=params), 6
            )
            if response.status_code in {403, 429} and attempt == 0:
                delay = min(int(response.headers.get("Retry-After", "1")), 2)
                await asyncio.sleep(max(delay, 0))
                continue
            response.raise_for_status()
            return response.json()
    raise ValueError("GitHub API rate limit prevented the request")


def _limit(limit: int) -> int:
    if not 1 <= limit <= 20:
        raise ValueError("limit must be from 1 through 20")
    return limit


@server.tool()
async def workflow_history(limit: int = 10) -> dict:
    """Return recent workflow run metadata for the configured repository."""
    limit = _limit(limit)
    data = await _get(_repo_path() + "/actions/runs", {"per_page": limit})
    runs = data.get("workflow_runs", []) if isinstance(data, dict) else []
    return bounded_object(
        {
            "repository": f"{OWNER}/{REPOSITORY}",
            "runs": [
                {
                    "id": row.get("id"),
                    "name": row.get("name"),
                    "status": row.get("status"),
                    "conclusion": row.get("conclusion"),
                    "branch": row.get("head_branch"),
                    "event": row.get("event"),
                    "html_url": row.get("html_url"),
                }
                for row in runs[:limit]
            ],
        }
    )


@server.tool()
async def release_metadata(limit: int = 10) -> dict:
    """Return release names, tags, and links for the configured repository."""
    limit = _limit(limit)
    data = await _get(_repo_path() + "/releases", {"per_page": limit})
    return bounded_object(
        {
            "repository": f"{OWNER}/{REPOSITORY}",
            "releases": [
                {
                    "name": row.get("name"),
                    "tag": row.get("tag_name"),
                    "draft": row.get("draft"),
                    "prerelease": row.get("prerelease"),
                    "html_url": row.get("html_url"),
                }
                for row in data[:limit]
                if isinstance(row, dict)
            ]
            if isinstance(data, list)
            else [],
        }
    )


@server.tool()
async def commit_metadata(limit: int = 10) -> dict:
    """Return recent commit hashes, authors, and bounded messages."""
    limit = _limit(limit)
    data = await _get(_repo_path() + "/commits", {"per_page": limit})
    return bounded_object(
        {
            "repository": f"{OWNER}/{REPOSITORY}",
            "commits": [
                {
                    "sha": row.get("sha"),
                    "author": (row.get("author") or {}).get("login"),
                    "message": (row.get("commit", {}).get("message") or "")[:500],
                    "html_url": row.get("html_url"),
                }
                for row in data[:limit]
                if isinstance(row, dict)
            ]
            if isinstance(data, list)
            else [],
        }
    )


if __name__ == "__main__":
    server.run(transport="stdio")
