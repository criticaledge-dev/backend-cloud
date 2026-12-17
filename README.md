# backend-cloud

EE 471 Mini Project 4 starts with a Django health endpoint. `GET /health/` returns HTTP 200 and `{"status":"ok"}`.

## Windows PowerShell

Run these commands from the repository root with Python 3.13 installed.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py test
.\.venv\Scripts\ruff.exe check .
.\.venv\Scripts\ruff.exe format --check .
.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

From another PowerShell window, run `curl.exe -i http://127.0.0.1:8000/health/`.

## Image resolution

Send a multipart POST to `/get/resolution` with the file in the `image` field. The path has no trailing slash. The response is HTTP 200 with the source image dimensions in pixels, for example `{"width":640,"height":480}`. A missing file or unreadable image returns HTTP 400 with an `error` field. Other HTTP methods return 405. The upload needs no CSRF cookie and is processed without permanent storage.

With the development server running, send a local image from PowerShell:

```powershell
curl.exe -i -F "image=@C:\Images\sample.png" http://127.0.0.1:8000/get/resolution
```

## Grayscale conversion

Send a multipart POST to `/convert/grayscale` with the file in the `image` field. The route has no trailing slash. A successful response is HTTP 200 with `Content-Type: image/png` and an 8-bit grayscale PNG at the original pixel dimensions. A missing file or unreadable image returns HTTP 400 with a JSON `error` field. Other HTTP methods return 405. The server processes the image without permanent storage.

Save the response PNG using PowerShell with the local server running.

```powershell
curl.exe --fail --show-error -F "image=@C:\Images\sample.png" --output grayscale.png http://127.0.0.1:8000/convert/grayscale
```

## Docker

Run these commands with Docker Desktop using Linux containers.

```powershell
docker build -t backend-cloud .
docker run --rm -d --name backend-cloud-local -p 127.0.0.1:8080:8000 backend-cloud
curl.exe -i http://127.0.0.1:8080/health/
docker stop backend-cloud-local
```

The container serves Django with Gunicorn. The fallback Django key is for local development. Configure `DJANGO_SECRET_KEY` and `DJANGO_ALLOWED_HOSTS` for a deployment.

## Release to GHCR and deploy to a Linux VM

The **Release and deploy** workflow runs for pushed release tags such as `v0.1.0`. It runs Ruff and Django tests, builds a Linux amd64 image, checks the running container, and publishes that image to `ghcr.io/<owner>/<repository>:<tag>`. The Deploy job uses the published digest. The PR workflow continues to run independently.

### VM prerequisites

- Use an amd64 Linux VM with Docker Engine, Bash and curl. Install the deploy user's SSH public key and ensure that user can run Docker without an interactive sudo prompt.
- Allow SSH on the configured SSH port. Allow the app port from the demo client in both the VM firewall and cloud firewall.
- A public GHCR image can be pulled anonymously. New GHCR packages start private. Before the first tag, sign in on the VM as the Linux deploy user with a GitHub account that can read the package and a classic PAT with `read:packages`. The workflow does not transfer its token to the VM.

  ```bash
  read -rsp 'GHCR token: ' ghcr_pat
  printf '\n'
  printf '%s' "$ghcr_pat" | docker login ghcr.io --username YOUR_GITHUB_USER --password-stdin
  unset ghcr_pat
  ```
- Reserve the container name `backend-cloud` for this workflow. It pulls the new digest before stopping the previous container. If the new container fails to start or pass its health check, the job reports its logs and attempts to restore the previous container.

### GitHub repository settings

Set these under **Settings → Secrets and variables → Actions**. The publishing job uses the built-in `GITHUB_TOKEN` with `packages: write`. If the package already exists, grant this repository Actions access to it.

| Type | Name | Value |
| --- | --- | --- |
| Variable | `VM_HOST` | VM address or DNS name |
| Variable | `VM_USER` | Linux SSH deploy user |
| Variable | `VM_SSH_PORT` | SSH port, defaults to `22` |
| Variable | `VM_APP_PORT` | Published HTTP port, defaults to `8000` |
| Variable | `DJANGO_ALLOWED_HOSTS` | Comma-separated hosts without ports. Include the external VM address or DNS name and `127.0.0.1` for the health probe |
| Secret | `VM_SSH_PRIVATE_KEY` | Private key for the deploy user that can be used non-interactively |
| Secret | `VM_SSH_KNOWN_HOSTS` | Trusted known_hosts entry. Verify the fingerprint out of band and use `[host]:port` syntax for a nondefault SSH port |
| Secret | `DJANGO_SECRET_KEY` | Unique Django secret key for this deployment |

### First release and demo

After the CI/CD PR is merged and VM registry access is configured, tag the updated `main` in PowerShell.

```powershell
git switch main
git pull --ff-only origin main
git tag -a v0.1.0 -m "Release v0.1.0"
git push origin refs/tags/v0.1.0
```

The second release will use `v0.2.0` after the grayscale work is merged. After deployment, replace `VM_HOST` and the sample path before testing externally.

```powershell
curl.exe -i http://VM_HOST:8000/health/
curl.exe -i -F "image=@C:\Images\sample.png" http://VM_HOST:8000/get/resolution
```

On the VM, run `docker logs --tail 100 -f backend-cloud` to see Gunicorn access logs, including the resolution request's path and status.
