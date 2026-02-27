# caldera-mcp

Created by [@felixbillieres](https://github.com/felixbillieres)

MCP server for [MITRE Caldera](https://caldera.mitre.org/) — the adversary emulation platform.

Fully async, typed, zero-config defaults. Works with any MCP-compatible client (Claude Desktop, Claude Code, custom agents).

## Features

- **15 tools** — agents, abilities, adversaries, operations, payloads, health check
- **Async-native** — built on `httpx` with retry and exponential backoff
- **Dynamic discovery** — tactics, planners, and sources are fetched from your Caldera instance, not hardcoded
- **Typed models** — Pydantic v2 with `extra="allow"` so new API fields never break parsing
- **Dual transport** — stdio (default) and streamable-http
- **Configurable** — all settings via environment variables (`CALDERA_` prefix) or `.env` file

## Quick Start

```bash
pip install git+https://github.com/felixbillieres/caldera-mcp.git
```

Set your API key:

```bash
export CALDERA_API_KEY=your-key-here
export CALDERA_URL=http://localhost:8888  # default
```

Run:

```bash
caldera-mcp                    # stdio transport (for Claude Desktop / Claude Code)
CALDERA_MCP_TRANSPORT=streamable-http caldera-mcp  # HTTP transport
```

## Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `CALDERA_URL` | `http://localhost:8888` | Caldera server base URL |
| `CALDERA_API_KEY` | *(required)* | REST API key |
| `CALDERA_TIMEOUT` | `30` | HTTP timeout in seconds |
| `CALDERA_VERIFY_SSL` | `true` | Verify TLS certificates |
| `CALDERA_MAX_RETRIES` | `3` | Retry attempts on connection failure |
| `CALDERA_MCP_TRANSPORT` | `stdio` | `stdio` or `streamable-http` |
| `CALDERA_MCP_HOST` | `0.0.0.0` | HTTP transport bind host |
| `CALDERA_MCP_PORT` | `8000` | HTTP transport bind port |

## Tools

### Discovery
| Tool | Description |
|------|-------------|
| `health_check` | Check Caldera API connectivity |
| `server_info` | Server version, agent count, available tactics and planners |

### Agents
| Tool | Description |
|------|-------------|
| `list_agents` | List all agents (optional: alive_only filter) |
| `get_agent` | Get agent details by PAW |

### Abilities
| Tool | Description |
|------|-------------|
| `list_abilities` | List abilities with optional tactic/technique/plugin filters |
| `get_ability` | Get full ability details by ID |
| `search_abilities` | Free-text search across all abilities |

### Adversaries
| Tool | Description |
|------|-------------|
| `list_adversaries` | List all adversary profiles |
| `get_adversary` | Get adversary details by ID |
| `find_adversary` | Find adversaries by name or ability ID |
| `create_adversary` | Create a new adversary profile |

### Operations
| Tool | Description |
|------|-------------|
| `list_operations` | List all operations |
| `get_operation` | Get operation details (optional: include decoded link output) |
| `create_operation` | Create a new operation |
| `update_operation_state` | Change operation state (running/paused/finished) |
| `get_link_result` | Get base64-decoded output of a specific link |
| `add_link_to_operation` | Manually add an ability execution to an operation |

### Payloads
| Tool | Description |
|------|-------------|
| `list_payloads` | List all available payloads |

## Claude Desktop Integration

Add to `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "caldera": {
      "command": "caldera-mcp",
      "env": {
        "CALDERA_URL": "http://localhost:8888",
        "CALDERA_API_KEY": "your-key-here"
      }
    }
  }
}
```

## Development

```bash
git clone https://github.com/felixbillieres/caldera-mcp.git
cd caldera-mcp
pip install -e ".[dev]"
pytest
```

## Architecture

```
src/caldera_mcp/
├── config.py       # pydantic-settings (CALDERA_ prefix)
├── exceptions.py   # Typed exception hierarchy
├── models.py       # Pydantic v2 models (Agent, Ability, Adversary, Operation, Link)
├── client.py       # Async httpx client with retry
├── server.py       # FastMCP lifespan + tool registration
└── tools/          # One module per resource type
```

## License

MIT
