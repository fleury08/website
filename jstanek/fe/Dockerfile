###########
#BUILD ENV#
###########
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


WORKDIR /build
COPY ./src ./src
COPY ./components.json .
COPY ./package.json .
COPY ./tsconfig.json .
# SvelteKit 3 no longer reads svelte.config.js - config lives in vite.config.ts
COPY ./vite.config.ts .

RUN echo "ENV_FRONTEND_API_PATH=${ENV_FRONTEND_API_PATH}" >> .env
RUN echo "ENV_FRONTEND_WS_PATH=${ENV_FRONTEND_WS_PATH}" >> .env

RUN npm install --verbose
RUN npm run build

###############
#BUILD TO PROD#
###############
FROM node:current-slim

WORKDIR /app
COPY --from=build /build/build .
COPY --from=build /build/package.json .
COPY --from=build /build/node_modules ./node_modules
COPY --from=build /build/.env ./.env

CMD [ "node", "/app/index.js" ]
