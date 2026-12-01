"""Read-only MCP server for a local incident catalog."""

from collections import Counter
import json
import logging
from pathlib import Path
from typing import Literal

from mcp.server.fastmcp import FastMCP

logger = logging.getLogger("incident-catalog")
mcp = FastMCP("Incident Catalog")
CATALOG = Path(__file__).with_name("incidents.json")


def incidents():
    return json.loads(CATALOG.read_text(encoding="utf-8"))


@mcp.tool()
def list_incidents(
    service: str | None = None,
    status: Literal["investigating", "resolved"] | None = None,
    limit: int = 10,
) -> list[dict[str, str]]:
    """List incidents with optional service and status filters, up to 50 results."""
    if not 1 <= limit <= 50:
        raise ValueError("limit must be between 1 and 50")
    matches = [
        incident for incident in incidents()
        if (service is None or incident["service"].casefold() == service.casefold())
        and (status is None or incident["status"] == status)
    ][:limit]
    logger.info("list_incidents results=%d", len(matches))
    return matches


@mcp.tool()
def get_incident(incident_id: str) -> dict[str, str]:
    """Look up an incident by its catalog ID."""
    for incident in incidents():
        if incident["id"] == incident_id:
            logger.info("get_incident found=true")
            return incident
    logger.info("get_incident found=false")
    raise ValueError("Unknown incident ID")


@mcp.tool()
def summarize_incidents(
    group_by: Literal["service", "severity", "status"] = "status",
) -> dict[str, int]:
    """Count catalog incidents by service, severity, or status."""
    counts = Counter(incident[group_by] for incident in incidents())
    logger.info("summarize_incidents group_by=%s results=%d", group_by, sum(counts.values()))
    return dict(sorted(counts.items()))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    mcp.run(transport="stdio")
