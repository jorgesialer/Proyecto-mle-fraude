FROM library/python:3.12.14-slim-bookworm@sha256:392307d22300de8b5986851a12d9176dfc0fc073e65bf6523ebd7dcbeb23564e
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PORT=8000 OMP_NUM_THREADS=4
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 && rm -rf /var/lib/apt/lists/*
COPY requirements-api.txt ./
RUN python -m pip install --no-cache-dir -r requirements-api.txt
RUN groupadd --gid 10001 fraud && useradd --uid 10001 --gid fraud --no-create-home fraud
COPY src/__init__.py ./src/__init__.py
COPY src/fraud/__init__.py src/fraud/schema.py src/fraud/modeling.py src/fraud/boosting.py src/fraud/decision.py ./src/fraud/
COPY app/ ./app/
ARG GIT_SHA=local
ARG APP_VERSION=2.0.0-dev
ENV GIT_SHA=$GIT_SHA APP_VERSION=$APP_VERSION
LABEL org.opencontainers.image.source="https://github.com/jorgesialer/Proyecto-mle-fraude" org.opencontainers.image.revision=$GIT_SHA
USER 10001:10001
EXPOSE 8000
HEALTHCHECK --interval=15s --timeout=5s --start-period=45s --retries=3 CMD python -c "import os,urllib.request; urllib.request.urlopen('http://127.0.0.1:'+os.getenv('PORT','8000')+'/health',timeout=4)"
CMD ["sh", "-c", "exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000} --workers 1 --no-access-log"]
