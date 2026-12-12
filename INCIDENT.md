cat > INCIDENT.md << 'EOF'
# Incident audit: linkwatch (seed 27)

## Fault 1: to_json does not sort the keys
Symptom: pytest failed `test_to_json_sorts_the_keys`: got `'{"b": 1, "a": 2}'` but expected `'{"a": 2, "b": 1}'`.
Cause: The docstring of `to_json` promises keys in alphabetical order, but the code called `json.dumps(summary)` without `sort_keys=True`. Python then writes the keys in the order they were inserted.
Fix: In `linkwatch.py`, changed `json.dumps(summary)` to `json.dumps(summary, sort_keys=True)`.
Prevent: Keep the test that checks the key order, and make CI fail the build when any test fails.

## Fault 2: server listens only on 127.0.0.1
Symptom: pytest failed `test_listens_on_every_interface`: `assert '127.0.0.1' == '0.0.0.0'`.
Cause: `HOST = "127.0.0.1"` in `server.py` is the loopback address, so the server only accepts connections from inside its own container. A request arriving through the published port 8827 comes from outside and cannot reach it.
Fix: In `server.py`, changed `HOST` to `"0.0.0.0"` so the server listens on every interface.
Prevent: After building the container, add a step that runs it and calls `/health` with curl from outside the container.

## Fault 3: Dockerfile base image name has no colon
Symptom: Noticed when reading the Dockerfile: the first line was `FROM python3.12-slim`.
Cause: Docker image references are written `name:tag`. Without the colon, Docker looks for an image called `python3.12-slim`, which does not exist, so `docker build` fails when it tries to pull the base image.
Fix: In `Dockerfile`, changed the line to `FROM python:3.12-slim`.
Prevent: Build the image on every push (the `package` job already does), so a bad `FROM` line fails early.

## Fault 4: compose build context points to a folder that does not exist
Symptom: Noticed when reading `compose.yaml`: `build: context: ./app`, but the repository has no `app/` folder. The Dockerfile, `linkwatch.py` and `server.py` are in the repository root.
Cause: Compose looks for the Dockerfile inside the context folder. With `./app` missing, `docker compose build` fails because it cannot find the context path.
Fix: In `compose.yaml`, changed `context: ./app` to `context: .`.
Prevent: Run `docker compose config` and `docker compose build` in CI so a wrong path is caught before anyone deploys.

## Fault 5: workflow reads a matrix key that does not exist
Symptom: Noticed when reading `.github/workflows/ci.yml`: the matrix key is `python-version`, and the step name uses `${{ matrix.python-version }}`, but the `with:` line uses `${{ matrix.python }}`.
Cause: `matrix.python` is not defined, so GitHub Actions turns it into an empty string. `setup-python` then does not install the versions 3.10 and 3.12 I listed in the matrix, so the tests do not run on the intended Python versions.
Fix: In `ci.yml`, changed `python-version: ${{ matrix.python }}` to `python-version: ${{ matrix.python-version }}`.
Prevent: Lint workflow files with `actionlint` (for example as a pre-commit hook), and check the Python version printed in the first push.

## Fault 6: Jenkinsfile pollSCM schedule has 4 fields
Symptom: Noticed when reading the `Jenkinsfile`: `pollSCM('* * * *')` has only four fields.
Cause: A cron schedule needs five fields: minute, hour, day of month, month and day of week. With four, Jenkins cannot read the schedule, so the polling trigger is invalid and the job does not poll the repository as intended.
Fix: In `Jenkinsfile`, changed `pollSCM('* * * *')` to `pollSCM('* * * * *')`.
Prevent: Use the Jenkins Pipeline Linter (or `jenkins-cli declarative-linter`) on the `Jenkinsfile` before committing it.

## Fault 7: Jenkinsfile Test stage runs pytest outside the virtual environment
Symptom: Noticed when reading the `Jenkinsfile`: the Install stage runs `python3 -m venv .venv && .venv/bin/pip install -q pytest`, but the Test stage runs plain `pytest -q`.
Cause: pytest is installed only inside `.venv`. Plain `pytest` is looked up on the agent's PATH, where it is not installed, so the Test stage would fail with `pytest: command not found`.
Fix: In `Jenkinsfile`, changed `sh 'pytest -q'` to `sh '.venv/bin/pytest -q'`.
Prevent: Run the pipeline on a clean agent whenever it changes, so a tool that was only available on one machine shows up.

## Fault 8: playbook targets a group the inventory does not define
Symptom: Noticed when reading `ansible/site.yml`: `hosts: webservers`, but `ansible/inventory.ini` only defines the group `[web]`.
Cause: Ansible only runs a play on hosts in the named group. `webservers` matches nothing, so Ansible reports that no hosts matched and does not deploy anything to `bytown-web1-27` or `bytown-web2-27`.
Fix: In `ansible/site.yml`, changed `hosts: webservers` to `hosts: web`.
Prevent: Run `ansible-playbook --list-hosts` (or `ansible-inventory --graph`) in Continuous integration (pushing then changing then pushing)  to check that the play matches at least one host.
EOF
grep -c "^## Fault" INCIDENT.md
