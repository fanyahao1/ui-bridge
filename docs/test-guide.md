# UI Bridge Test Guide

## Purpose

This document records the current regression and functional test workflow for the standalone Isaac Lab UI bridge so later sessions can reliably validate behavior without rediscovering commands.

## Environment

- Backend test environment: `Project_instinct/ui_bridge/backend/.venv`
- Backend working directory: `Project_instinct/ui_bridge/backend`
- Frontend working directory: `Project_instinct/ui_bridge/frontend`
- Do not rely on the shared `InstinctLab` conda env for bridge tests unless all bridge web dependencies are confirmed present.

---

## Current Regression Coverage (Task 1-15)

### Backend - Full Regression Test

Run from `Project_instinct/ui_bridge/backend`:

```bash
cd /home/fan/dev3/project-instinct/Project_instinct/ui_bridge/backend
.venv/bin/python -m pytest tests/ -v
```

**Expected:** 25 passed

### Backend - Individual Task Tests

| Task | Test File | Command |
|------|-----------|---------|
| Task 1-3 | test_app_boot.py, test_models.py, test_registry_service.py, test_task_api.py | `.venv/bin/python -m pytest tests/test_app_boot.py tests/test_models.py tests/test_registry_service.py tests/test_task_api.py -v` |
| Task 4 | test_override_service.py | `.venv/bin/python -m pytest tests/test_override_service.py -v` |
| Task 5 | test_runtime_service.py | `.venv/bin/python -m pytest tests/test_runtime_service.py -v` |
| Task 6 | test_tmux_service.py | `.venv/bin/python -m pytest tests/test_tmux_service.py -v` |
| Task 7 | test_gpu_service.py | `.venv/bin/python -m pytest tests/test_gpu_service.py -v` |
| Task 8 | test_job_api.py | `.venv/bin/python -m pytest tests/test_job_api.py -v` |
| Task 9 | test_log_service.py, test_recovery_service.py | `.venv/bin/python -m pytest tests/test_log_service.py tests/test_recovery_service.py -v` |
| Task 10 | test_clone_job_api.py | `.venv/bin/python -m pytest tests/test_clone_job_api.py -v` |
| Task 13 | test_project_instinct_integration.py | `.venv/bin/python -m pytest tests/test_project_instinct_integration.py -v` |

### Frontend - Build & Tests

Run from `Project_instinct/ui_bridge/frontend`:

```bash
# Unit tests
npm test -- lib/api.test.ts components/task-config-form.test.tsx components/job-detail.test.tsx

# Build
npm run build
```

**Expected:** All tests pass, build succeeds

---

## Manual API Checks

### Start Backend

```bash
cd /home/fan/dev3/project-instinct/Project_instinct/ui_bridge/backend
.venv/bin/python -m uvicorn app.main:app --reload --port 8000
```

### Validate Endpoints

```bash
# Health
curl -s http://127.0.0.1:8000/api/health
# Expected: {"status":"ok"}

# GPUs
curl -s http://127.0.0.1:8000/api/gpus
# Expected: {"gpus":[...]}

# Tasks List
curl -s http://127.0.0.1:8000/api/tasks
# Expected: {"tasks":[...]}

# Task Schema
curl -s http://127.0.0.1:8000/api/tasks/Instinct-Shadowing-WholeBody-Plane-G1-Play-v0/schema
# Expected: {"sections":[...]}

# Create Job
curl -s -X POST http://127.0.0.1:8000/api/jobs \
  -H "Content-Type: application/json" \
  -d '{"task_id":"Instinct-Shadowing-WholeBody-Plane-G1-Play-v0","gpu_id":"0","values":{"runtime.execution.seed":42}}'
# Expected: {"job_id":"...","status":"running",...}

# Jobs List
curl -s http://127.0.0.1:8000/api/jobs
# Expected: {"jobs":[...]}

# Job Logs
curl -s "http://127.0.0.1:8000/api/jobs/{job_id}/logs?lines=10"
# Expected: {"lines":[...]}

# Clone Job
curl -s -X POST http://127.0.0.1:8000/api/jobs/{job_id}/clone
# Expected: {"job_id":"...","status":"draft","source_job_id":"..."}
```

### Start Frontend

```bash
cd /home/fan/dev3/project-instinct/Project_instinct/ui_bridge/frontend
npm run dev
```

Open browser at http://localhost:3000

**Expected pages:**
- `/` - Home page with navigation to /tasks and /jobs
- `/tasks` - Task catalog list
- `/tasks/{taskId}` - Task configuration form
- `/jobs` - Job history list
- `/jobs/{jobId}` - Job detail with logs

---

## Test Coverage Summary by Task

| Task | Coverage |
|------|----------|
| Task 1 (Skeleton) | test_app_boot.py - health endpoint |
| Task 2 (Models) | test_models.py - pydantic models |
| Task 3 (Registry/Schema) | test_registry_service.py, test_task_api.py |
| Task 4 (Override) | test_override_service.py |
| Task 5 (Runtime) | test_runtime_service.py |
| Task 6 (Tmux) | test_tmux_service.py |
| Task 7 (GPU) | test_gpu_service.py |
| Task 8 (Job API) | test_job_api.py |
| Task 9 (Log/Recovery) | test_log_service.py, test_recovery_service.py |
| Task 10 (Clone) | test_clone_job_api.py |
| Task 11 (Frontend Tasks) | task-config-form.test.tsx, build |
| Task 12 (Frontend Jobs) | job-detail.test.tsx, build |
| Task 13 (Integration) | test_project_instinct_integration.py |
| Task 14 (Frontend-Backend) | api.test.ts, job-detail.test.tsx, build |
| Task 15 (Manual Validation) | docs/manual-validation.md |

---

## Manual Validation

See `docs/manual-validation.md` for comprehensive manual testing checklist.
