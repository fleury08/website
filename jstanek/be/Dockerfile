# Multi-architecture note: ubuntu:rolling and every dependency wheel used here
# ships for linux/amd64 and linux/arm64, so a single `docker buildx build
# --platform linux/amd64,linux/arm64` produces a manifest list.
#
# NOTE ON THIS HOST: the booted kernel has no matching /lib/modules/<version>
# tree, so Docker cannot load `veth` and bridge sandboxes fail with
#   "failed to add the host <=> sandbox pair interfaces: operation not supported"
# From the CLI use:  docker build --network=host .   (docker-compose.yml sets
# build.network: host for the same reason).

######
# BUILD: resolve and install dependencies exactly from the committed lock file
######
FROM ubuntu:rolling AS build

RUN apt-get update \
 && apt-get install -y --no-install-recommends python3-pip python3-venv \
 && rm -rf /var/lib/apt/lists/*
# Ubuntu's python3-poetry lags upstream, and pip cannot modify Ubuntu's system
# packages (no RECORD file for `packaging`), so poetry goes into its own venv and
# never reaches the prod stage. Poetry 2.5 no longer bundles the `export` command,
# so poetry-plugin-export is installed explicitly.
RUN python3 -m venv /opt/poetry \
 && /opt/poetry/bin/pip3 install --no-cache-dir poetry poetry-plugin-export

WORKDIR /app
# Manifests first: this layer only rebuilds when dependencies change.
COPY pyproject.toml poetry.lock ./
RUN /opt/poetry/bin/poetry export --format requirements.txt \
      --output requirements.txt --without-hashes \
 && python3 -m venv /app/venv \
 && /app/venv/bin/pip3 install --no-cache-dir --upgrade pip \
 && /app/venv/bin/pip3 install --no-cache-dir --requirement requirements.txt

COPY . /app
RUN /opt/poetry/bin/poetry build


######
# PROD BUILD: venv + installed wheel only
# (no rustc/cargo: Pillow, uvloop, httptools and watchfiles all ship amd64 and
#  arm64 wheels, so nothing has to be compiled, on either architecture)
######
FROM ubuntu:rolling

RUN apt-get update \
 && apt-get install -y --no-install-recommends python3 \
 && rm -rf /var/lib/apt/lists/*

COPY --from=build /app/venv /app/venv
COPY --from=build /app/dist/*.whl /tmp/
RUN /app/venv/bin/pip3 install --no-cache-dir --no-deps /tmp/*.whl \
 && rm -f /tmp/*.whl

CMD ["/app/venv/bin/uvicorn", "jstanek_backend:app", "--host", "0.0.0.0"]
