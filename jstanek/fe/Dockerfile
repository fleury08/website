###########
#BUILD ENV#
###########
#
# Multi-architecture note: node:current ships linux/amd64 and linux/arm64, and
# pnpm installs the architecture-specific native packages (@tailwindcss/oxide,
# @parcel/watcher) per platform inside this stage, so one
# `docker buildx build --platform linux/amd64,linux/arm64` produces a manifest
# list. The build is pinned to pnpm-lock.yaml so both architectures resolve the
# identical dependency tree that `pnpm audit` reports.
#
# NOTE ON THIS HOST: the booted kernel (7.2.9-1-MANJARO) has no matching
# /lib/modules/<version> tree, so Docker cannot load the `veth` module and
# every bridge sandbox fails with
#   "failed to add the host <=> sandbox pair interfaces: operation not supported"
# Build therefore needs host networking, which docker-compose.yml already sets
# (`build.network: host`). From the CLI use:  docker build --network=host .
# Once the machine is rebooted into an installed kernel (7.3.4-3-MANJARO) the
# host-network workaround can be removed and plain `docker build .` works again.

FROM node:current AS build

ARG ENV_FRONTEND_API_PATH=/api
ENV ENV_FRONTEND_API_PATH=${ENV_FRONTEND_API_PATH}

ARG ENV_FRONTEND_WS_PATH=/ws
ENV ENV_FRONTEND_WS_PATH=${ENV_FRONTEND_WS_PATH}

# Same pnpm major/minor as the repository lockfile was written with.
ARG PNPM_VERSION=12.8.1
RUN npm install --global --no-audit --no-fund pnpm@${PNPM_VERSION}

WORKDIR /build
# Dependency manifests first: this layer only rebuilds when they change.
COPY ./package.json ./pnpm-lock.yaml ./pnpm-workspace.yaml ./
RUN pnpm install --frozen-lockfile

COPY ./src ./src
COPY ./components.json .
COPY ./tsconfig.json .
# SvelteKit 3 no longer reads svelte.config.js - config lives in vite.config.ts
COPY ./vite.config.ts .

RUN echo "ENV_FRONTEND_API_PATH=${ENV_FRONTEND_API_PATH}" >> .env
RUN echo "ENV_FRONTEND_WS_PATH=${ENV_FRONTEND_WS_PATH}" >> .env

RUN pnpm run build

###############
#BUILD TO PROD#
###############
FROM node:current-slim

WORKDIR /app
COPY --from=build /build/build .
COPY --from=build /build/package.json .
# adapter-node's server output imports @sveltejs/kit at runtime and every
# dependency of this project is declared as a devDependency, so node_modules
# (pnpm's symlink farm, all inside this directory) has to be copied.
COPY --from=build /build/node_modules ./node_modules
COPY --from=build /build/.env ./.env

CMD [ "node", "/app/index.js" ]
