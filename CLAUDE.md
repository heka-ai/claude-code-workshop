
# CLAUDE.md

Factory Inventory Management System Demo with GitHub integration - Full-stack application with Vue 3 frontend, Python FastAPI backend, and in-memory mock data (no database).

## Maintaining This Document

**IMPORTANT**: Keep CLAUDE.md updated as the project evolves. When making significant changes:

### When to Document
- New architectural patterns or conventions emerge
- API endpoints are added, removed, or significantly changed
- Common issues/gotchas are discovered during development
- New tools, libraries, or dependencies are added
- Design system patterns change (colors, components, layouts)
- File structure or locations change
- Critical configuration or environment setup changes

### What to Document
- **API Changes**: Update the API Endpoints section with new routes, filters, or response formats
- **Common Issues**: Add recurring bugs, edge cases, or mistakes to prevent repetition
- **Patterns**: Document new architectural decisions, data flow patterns, or coding conventions
- **File Locations**: Update if directories are reorganized or new key files are added
- **Stack Changes**: Note if dependencies, frameworks, or major libraries are updated/replaced
- **Tool Rules**: Add guidelines when new MCP tools, skills, or subagent patterns are introduced

### How to Document
- Keep entries concise and actionable
- Use examples for clarity when describing patterns
- Organize related information together
- Remove outdated information rather than accumulating historical notes
- Prioritize information that saves future debugging time

### Change Log
**REQUIRED**: Maintain `CHANGES.log` to track all modifications chronologically.

**Format**: Each entry should include date, type, description, and files affected:
```
[2026-04-09] [FEATURE] Added user authentication system
- Files: server/auth.py, client/src/views/Login.vue
- Added JWT token validation and login UI component

[2026-04-09] [FIX] Fixed inventory filter not applying to dashboard
- Files: server/main.py:45, client/src/views/Dashboard.vue:120
- Issue: Warehouse filter was ignored in summary calculations

[2026-04-09] [REFACTOR] Consolidated API error handling
- Files: server/main.py, server/errors.py (new)
- Extracted error handlers into dedicated module
```

**Entry Types**: `[FEATURE]`, `[FIX]`, `[REFACTOR]`, `[DOCS]`, `[TEST]`, `[CONFIG]`, `[BREAKING]`

**When to Log**:
- Every commit should have a corresponding log entry
- Include file paths and line numbers for non-trivial changes
- Note breaking changes or migration steps required
- Reference related GitHub issues/PRs when applicable

**Keep It Current**: Log entries provide historical context that CLAUDE.md does not. Update the log before committing changes.

## Critical Tool Usage Rules

### Subagents
Use the Task tool with these specialized subagents for appropriate tasks:

- **vue-expert**: Use for Vue 3 frontend features, UI components, styling, and client-side functionality
  - Examples: Creating components, fixing reactivity issues, performance optimization, complex state management
  - **MANDATORY RULE: ANY time you need to create or significantly modify a .vue file, you MUST delegate to vue-expert**
- **code-reviewer**: Use after writing significant code to review quality and best practices
- **Explore**: Use for understanding codebase structure, searching for patterns, or answering questions about how components work
- **general-purpose**: Use for complex multi-step tasks or when other agents don't fit

### Skills
- **backend-api-test** skill: Use when writing or modifying tests in `tests/backend` directory with pytest and FastAPI TestClient

### MCP Tools
- **ALWAYS use GitHub MCP tools** (`mcp__github__*`) for ALL GitHub operations
  - Exception: Local branches only - use `git checkout -b` instead of `mcp__github__create_branch`
- **ALWAYS use Playwright MCP tools** (`mcp__playwright__*`) for browser testing
  - Test against: `http://localhost:3000` (frontend), `http://localhost:8001` (API)

## Stack
- **Frontend**: Vue 3 + Composition API + Vite (port 3000)
- **Backend**: Python FastAPI (port 8001)
- **Data**: JSON files in `server/data/` loaded via `server/mock_data.py`

## Quick Start

```bash
# Backend
cd server
uv run python main.py

# Frontend
cd client
npm install && npm run dev
```

## Key Patterns

**Filter System**: 4 filters (Time Period, Warehouse, Category, Order Status) apply to all data via query params
**Data Flow**: Vue filters → `client/src/api.js` → FastAPI → In-memory filtering → Pydantic validation → Computed properties
**Reactivity**: Raw data in refs (`allOrders`, `inventoryItems`), derived data in computed properties

## API Endpoints
- `GET /api/inventory` - Filters: warehouse, category
- `GET /api/orders` - Filters: warehouse, category, status, month
- `GET /api/dashboard/summary` - All filters
- `GET /api/demand`, `/api/backlog` - No filters
- `GET /api/spending/*` - Summary, monthly, categories, transactions

## Common Issues
1. Use unique keys in v-for (not `index`) - use `sku`, `month`, etc.
2. Validate dates before `.getMonth()` calls
3. Update Pydantic models when changing JSON data structure
4. Inventory filters don't support month (no time dimension)
5. Revenue goals: $800K/month single, $9.6M YTD all months

## File Locations
- Views: `client/src/views/*.vue`
- API Client: `client/src/api.js`
- Backend: `server/main.py`, `server/mock_data.py`
- Data: `server/data/*.json`
- Styles: `client/src/App.vue`

## Design System
- Colors: Slate/gray (#0f172a, #64748b, #e2e8f0)
- Status: green/blue/yellow/red
- Charts: Custom SVG, CSS Grid for layouts
- No emojis in UI
