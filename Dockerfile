# Stage 1: build the Python dependencies
FROM python:3.12-slim AS builder
RUN python -m venv /venv
COPY requirements.txt /tmp/requirements.txt
RUN /venv/bin/pip install --no-cache-dir -r /tmp/requirements.txt

# Stage 2: minimal runtime, non-root, no secrets, no Git history
FROM python:3.12-slim AS runtime
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PATH="/venv/bin:$PATH"
RUN groupadd --gid 10001 app && useradd --uid 10001 --gid app --no-create-home app
WORKDIR /srv
COPY --from=builder /venv /venv
# Explicit copies only: nothing else from the project enters the image.
COPY app ./app
COPY wsgi.py ./
COPY --chmod=0755 docker/entrypoint.sh /usr/local/bin/entrypoint.sh
USER 10001:10001
EXPOSE 5000
HEALTHCHECK --interval=30s --timeout=3s --start-period=15s \
  CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:5000/login', timeout=2)"]
ENTRYPOINT ["entrypoint.sh"]
