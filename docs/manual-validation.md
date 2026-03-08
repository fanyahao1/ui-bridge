# UI Bridge Manual Validation Checklist

## Startup

- [ ] Backend starts from `Project_instinct/ui_bridge/backend`
- [ ] `GET /api/health` returns `{"status":"ok"}`
- [ ] Frontend starts from `Project_instinct/ui_bridge/frontend`
- [ ] Frontend can reach the configured backend via `NEXT_PUBLIC_API_BASE_URL`

## Task Catalog

- [ ] `/tasks` loads the registered Project Instinct task list
- [ ] `/tasks/Instinct-Shadowing-WholeBody-Plane-G1-Play-v0` renders the editable schema
- [ ] Runtime section shows the expected safe v1 fields only (`gpu_id`, `headless`, `seed`, `num_envs`, `max_iterations`, `logroot`, `run_name`)
- [ ] Command preview updates when a field value changes

## Runtime / GPUs

- [ ] `GET /api/gpus` responds successfully
- [ ] GPU list can be inspected before launch

## Job Lifecycle

- [ ] Creating a job materializes `runtime/jobs/<job_id>/job.json`, `command.txt`, `launch.sh`, and `overrides.json`
- [ ] Generated `launch.sh` contains `cd /home/fan/dev3/project-instinct/InstinctLab` before the training command
- [ ] A tmux session is created for the launched job
- [ ] `/jobs` shows the created job in history
- [ ] `/jobs/{jobId}` shows status, task id, tmux session name, and logs
- [ ] `Stop Training` sends the soft-stop request successfully
- [ ] `Force Kill` sends the force-kill request successfully

## Clone / Relaunch

- [ ] `Clone Config` creates a new draft job with `source_job_id` set to the source job
- [ ] Cloned job preserves the source workdir and override snapshot
- [ ] History continues to show previous jobs after clone/relaunch

## Local Verification Commands

### Backend

```bash
cd /home/fan/dev3/project-instinct/Project_instinct/ui_bridge/backend
.venv/bin/python -m uvicorn app.main:app --port 8011
```

### Frontend

```bash
cd /home/fan/dev3/project-instinct/Project_instinct/ui_bridge/frontend
NEXT_PUBLIC_API_BASE_URL="http://127.0.0.1:8011" npm run dev -- --hostname 127.0.0.1 --port 3011
```

### Smoke Checks

```bash
curl -s http://127.0.0.1:8011/api/health
curl -s http://127.0.0.1:8011/api/tasks
curl -s http://127.0.0.1:8011/api/gpus
```

If a real training run is too heavy in the current environment, validate through tmux session creation and runtime artifact generation only.
