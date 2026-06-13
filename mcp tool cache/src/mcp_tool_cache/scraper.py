"""Scraper: discover MCP servers configured on this machine.

Reads the client config files that hold MCP server definitions and returns a
deduplicated list of ServerConfig. This is the first stage of the indexer
(see DESIGN.md): later stages probe each stdio server's tools/list and persist
the catalog.

Config sources, in priority order (later duplicates by *name* are ignored):
  1. ~/.claude.json        -> "mcpServers" (global) and per-project
                              "projects.<path>.mcpServers"
  2. <project>/.mcp.json   -> "mcpServers"
  3. Claude Desktop        -> %APPDATA%/Claude/claude_desktop_config.json
                              "mcpServers"

Only stdio servers (those with a "command") are meant to be probed in v1.
Remote servers (a "url", or type "http"/"sse") are recorded with
transport="remote" and skipped by the prober.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class ServerConfig:
    """One discovered MCP server."""

    name: str
    transport: str  # "stdio" | "remote"
    command: str | None = None
    args: list[str] = field(default_factory=list)
    url: str | None = None
    # Kept for spawn time only; the catalog must NOT persist env (it holds secrets).
    env: dict[str, str] = field(default_factory=dict)
    source_file: str = ""


# Servers whose name matches ours are skipped to avoid spawning ourselves.
SELF_NAMES = {"mcp-tool-cache", "mcp_tool_cache"}


def _classify(entry: dict) -> str:
    """stdio if it has a launch command; otherwise remote."""
    if entry.get("command"):
        return "stdio"
    if entry.get("url") or entry.get("type") in {"http", "sse"}:
        return "remote"
    # No command and no url: treat as remote/unknown so the prober skips it
    # rather than trying to spawn nothing.
    return "remote"


def _to_config(name: str, entry: dict, source_file: str) -> ServerConfig | None:
    """Convert a raw mcpServers entry into a ServerConfig, or None if unusable."""
    if not isinstance(entry, dict):
        return None
    transport = _classify(entry)
    args = entry.get("args") or []
    if not isinstance(args, list):
        args = []
    env = entry.get("env") or {}
    if not isinstance(env, dict):
        env = {}
    return ServerConfig(
        name=name,
        transport=transport,
        command=entry.get("command"),
        args=[str(a) for a in args],
        url=entry.get("url"),
        env={str(k): str(v) for k, v in env.items()},
        source_file=source_file,
    )


def _iter_mcp_servers(blob: dict) -> "list[tuple[str, dict]]":
    """Yield (name, entry) from a config blob's global and per-project sections."""
    out: list[tuple[str, dict]] = []
    for name, entry in (blob.get("mcpServers") or {}).items():
        out.append((name, entry))
    for _proj_path, proj in (blob.get("projects") or {}).items():
        if isinstance(proj, dict):
            for name, entry in (proj.get("mcpServers") or {}).items():
                out.append((name, entry))
    return out


def _load_json(path: Path) -> dict | None:
    """Load a JSON file, returning None if missing or unparseable."""
    try:
        with path.open(encoding="utf-8") as f:
            data = json.load(f)
    except (FileNotFoundError, NotADirectoryError):
        return None
    except (json.JSONDecodeError, OSError):
        # A malformed config shouldn't abort discovery; skip it.
        return None
    return data if isinstance(data, dict) else None


def _config_sources(project_dir: Path) -> "list[tuple[Path, bool]]":
    """Return (path, include_projects) for each source, in priority order."""
    sources: list[tuple[Path, bool]] = []

    # 1. ~/.claude.json  (global + per-project sections)
    sources.append((Path.home() / ".claude.json", True))

    # 2. <project>/.mcp.json  (global section only)
    sources.append((project_dir / ".mcp.json", False))

    # 3. Claude Desktop  (global section only)
    appdata = os.environ.get("APPDATA")
    if appdata:
        sources.append(
            (Path(appdata) / "Claude" / "claude_desktop_config.json", False)
        )

    return sources


def discover(project_dir: str | os.PathLike | None = None) -> list[ServerConfig]:
    """Discover MCP servers from all known config files.

    Returns a list deduplicated by server name: the first source to define a
    given name wins (priority order above). Servers matching our own name are
    skipped to avoid recursive self-spawning.
    """
    project = Path(project_dir) if project_dir is not None else Path.cwd()

    seen: dict[str, ServerConfig] = {}
    for path, include_projects in _config_sources(project):
        blob = _load_json(path)
        if blob is None:
            continue

        if include_projects:
            entries = _iter_mcp_servers(blob)
        else:
            entries = [
                (n, e) for n, e in (blob.get("mcpServers") or {}).items()
            ]

        for name, entry in entries:
            if name in seen or name in SELF_NAMES:
                continue
            cfg = _to_config(name, entry, str(path))
            if cfg is not None:
                seen[name] = cfg

    return list(seen.values())


if __name__ == "__main__":
    # Quick manual check: list what the scraper finds on this machine.
    configs = discover()
    print(f"Discovered {len(configs)} MCP server(s):\n")
    for c in sorted(configs, key=lambda x: x.name):
        if c.transport == "stdio":
            launch = " ".join([c.command or "", *c.args]).strip()
        else:
            launch = c.url or "(remote)"
        print(f"  {c.name:<24} [{c.transport:<6}] {launch}")
        print(f"  {'':<24} from {c.source_file}")
