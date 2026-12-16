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

## Docker

Run these commands with Docker Desktop using Linux containers.

```powershell
docker build -t backend-cloud .
docker run --rm -d --name backend-cloud-local -p 127.0.0.1:8080:8000 backend-cloud
curl.exe -i http://127.0.0.1:8080/health/
docker stop backend-cloud-local
```

The container serves Django with Gunicorn. The fallback Django key is for local development. Configure `DJANGO_SECRET_KEY` and `DJANGO_ALLOWED_HOSTS` for a deployment.
