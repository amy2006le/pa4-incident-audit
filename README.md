# linkwatch

A small service of the Bytown NetOps team. It reads `data/links.log` and reports the state of the network links.

- `GET /health` answers `{"status": "ok", "seed": 27}`.
- `GET /summary` answers the summary as JSON: 200 when every device is up, 503 when a device is down.

Run the tests:

    python3 -m venv .venv && source .venv/bin/activate && pip install pytest
    pytest -q

The service listens on port 8827. CI: `.github/workflows/ci.yml` and `Jenkinsfile`. Deployment: `Dockerfile`, `compose.yaml`, and the playbook in `ansible/`.
