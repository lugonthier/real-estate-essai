FROM python:3.12.16-slim
COPY --from=ghcr.io/astral-sh/uv:0.11.24 /uv /bin/uv
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev
COPY train.py api.py ./
# The model is not trained here: train.py must have written it before.
COPY model/ model/
# docker build --build-arg VERSION=... gives a name to this version of the application.
ARG VERSION=local
ENV VERSION=$VERSION
CMD ["uv", "run", "--no-sync", "uvicorn", "api:app", "--host", "0.0.0.0"]
