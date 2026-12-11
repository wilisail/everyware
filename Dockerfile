FROM python:3.12-slim-bookworm

ENV PYTHONUNBUFFERED=1 PIP_DISABLE_PIP_VERSION_CHECK=1
RUN apt-get update \
    && apt-get install -y --no-install-recommends gcc libc6-dev \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --create-home --uid 10001 everyware
WORKDIR /opt/everyware
COPY requirements.txt ./
RUN python -m venv .venv \
    && .venv/bin/python -m pip install --no-cache-dir -r requirements.txt
COPY app ./app
COPY src ./src
COPY tools ./tools
COPY web ./web
COPY scenarios ./scenarios
COPY third_party ./third_party
COPY LICENSE NOTICE ./
RUN .venv/bin/python tools/workbench.py build --target host \
    && chown -R everyware:everyware /opt/everyware
USER everyware
EXPOSE 10000
CMD ["sh","-c","exec /opt/everyware/.venv/bin/python /opt/everyware/tools/workbench.py serve --port \"${PORT:-10000}\""]
