# scenari-mcp-server

> 🇬🇧 **English** | 🇫🇷 [Version française](README.md)

Universal multi-model **MCP (Model Context Protocol)** server for **SCENARI** editorial chains (**Canoprof**, **Opale**, **Dokiel**, **Topaze**, and any installed model), running over local `stdio` via `uv` and the official `scenaripy-api` / `scsuitestarter-6-5` SDK.

> **Version**: `2026.12-1` (PEP 440 package version: `2026.12.1`) · **License**: MIT (fork of [`forensicxlab/scenari-mcp`](https://github.com/forensicxlab/scenari-mcp) — see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)).

---

## Features (V1 Scope)

- **Multi-model discovery**: `check_connection`, `list_workspaces` (filterable by model), `list_item_types` (filterable by prefix `cp_`, `op_`, `dk_`, `tz_`), `list_items`, `get_workspace_tree`, `search_items` (title / full-text).
- **Reading & Link Graph**:
  - `read_item`: intact XML, `sha256` digest, `sc:refUri` references and SCENARI validation status (`itSt`).
  - `get_link_graph`: recursive outgoing reference traversal (`nodes`, `edges`, `broken_references`, `cycles`, `truncated`).
  - `get_backlinks`: incoming reference lookup (`ELinkAxis.LinkParents`).
- **Safe universal XML authoring** (`SCENARI_ENABLE_WRITES=true`):
  - `preview_item`, `create_item`, `update_item` with `kind="xml"` for any installed SCENARI model (+ optional structured Dokiel builders).
  - Hardened with `defusedxml` (no DTD/XXE), `expected_sha256` preflight conflict check, strict API allowlist without `delete`, and read-back verification without automatic retries.
- **Bundled guidance**: `scenari://authoring/*` resources and `get_authoring_guidance` tool backed by [skills/scenari-authoring/SKILL.md](skills/scenari-authoring/SKILL.md).
- *Deferred to V2*: document generation/publishing and binary resource uploads.

---

## Quick Start (`uv`)

Requirements: Python `>=3.12` and [`uv`](https://docs.astral.sh/uv/).

```sh
git clone https://github.com/MilesTEG1/scenari-mcp-server.git
cd scenari-mcp-server
uv sync --locked
```

Exposed CLI commands: `scenari-mcp-server` and alias `scenari-mcp` (or `uv run scenari-mcp-server`).

### Configuration

Copy `.env.example` to `.env` and set your SCENARI credentials (HTTP is allowed only on loopback; HTTPS is required elsewhere):

```dotenv
SCENARI_URL=https://scenari.example.org/scenari
SCENARI_USERNAME=your-username
SCENARI_PASSWORD=your-password
SCENARI_EXEC_FRAME=script
SCENARI_ENABLE_WRITES=false
```

Verify connectivity without starting the MCP loop:

```sh
uv run scenari-mcp-server --env-file .env --check
```

### Example MCP Client Configuration (`stdio`)

See [examples/mcp-client.json](examples/mcp-client.json):

```json
{
  "mcpServers": {
    "scenari": {
      "command": "uv",
      "args": ["run", "--directory", "/path/to/scenari-mcp-server", "scenari-mcp-server"],
      "env": {
        "SCENARI_URL": "https://scenari.example.org/scenari",
        "SCENARI_USERNAME": "your-username",
        "SCENARI_PASSWORD": "your-password",
        "SCENARI_EXEC_FRAME": "script",
        "SCENARI_ENABLE_WRITES": "false"
      }
    }
  }
}
```

---

## Testing, Lint & Security

```sh
uv run pytest -q
uv run ruff check src tests scripts
uv run ruff format --check src tests scripts
gitleaks detect --source=. -v
```

See also [SECURITY.md](SECURITY.md), [CONTRIBUTING.md](CONTRIBUTING.md), and [docs/releasing.md](docs/releasing.md).
