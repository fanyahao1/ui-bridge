# UI Bridge Test Guide

## Purpose

This document records the current regression and functional test workflow for the standalone Isaac Lab UI bridge so later sessions can reliably validate behavior without rediscovering commands.

## Environment

- Backend test environment: `Project_instinct/ui_bridge/backend/.venv`
- Backend working directory: `Project_instinct/ui_bridge/backend`
- Do not rely on the shared `InstinctLab` conda env for bridge tests unless all bridge web dependencies are confirmed present.

## Current Regression Coverage

### Backend smoke and registry tests

Run from `Project_instinct/ui_bridge/backend`:

```bash
.venv/bin/python -m pytest tests/test_app_boot.py tests/test_models.py tests/test_registry_service.py tests/test_task_api.py tests/test_override_service.py -v
```

Expected result:
- all tests pass
- `/api/health` returns 200
- `/api/tasks` returns the registered Project Instinct task
- `/api/tasks/{task_id}/schema` returns editable fields including `gpu_id`
- override resolution produces env vars, CLI args, and temp-file payloads
- runtime artifact generation writes `job.json`, `launch.sh`, and `command.txt`
- tmux service can build the detached session command for launch scripts

## Manual API Checks

Start backend:

```bash
cd /home/fan/dev3/project-instinct/Project_instinct/ui_bridge/backend
.venv/bin/python -m uvicorn app.main:app --reload
```

Validate endpoints:

```bash
curl -s http://127.0.0.1:8000/api/health
curl -s http://127.0.0.1:8000/api/tasks
curl -s http://127.0.0.1:8000/api/tasks/Instinct-Shadowing-WholeBody-Plane-G1-Play-v0/schema
```

Expected behavior:
- health returns `{\"status\":\"ok\"}`
- tasks endpoint returns at least one task
- schema endpoint returns runtime fields mapped to explicit CLI/env overrides

## Planned Expansion

When later tasks land, extend this document with:
- override resolution tests
- runtime artifact generation tests
- tmux launcher tests
- job API tests
- frontend component tests
- end-to-end manual smoke checklist
