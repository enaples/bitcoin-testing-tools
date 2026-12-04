# syntax=docker/dockerfile:1
# Blockstream Esplora explorer, built and served at container start.
#
# The source is fetched from ESPLORA_REPO at ESPLORA_REF. The ref is re-checked on
# every build, so new commits on a branch are picked up; set a commit SHA to pin it.
ARG NODE_VERSION=26

FROM node:${NODE_VERSION}-alpine
ARG ESPLORA_REPO=https://github.com/Blockstream/esplora.git
ARG ESPLORA_REF=master

# bash: build.sh is a bash script. Esplora pins its Node version in .nvmrc
# (26.12.1 on master); keep NODE_VERSION's major in step with it.
RUN apk add --no-cache bash curl

ADD ${ESPLORA_REPO}#${ESPLORA_REF} /app
WORKDIR /app

# Set default environment variables
ENV FLAVOR="bitcoin-signet"
ENV PORT=8000
ENV BASE_HREF="/"

# Install dependencies (postinstall also installs client/ and prerender-server/)
RUN npm install

# Install serve globally for serving the built files
RUN npm install -g serve

# Make build script executable
RUN chmod +x build.sh

# Expose port
EXPOSE $PORT

# Build and serve at runtime with proper environment variables.
# API_URL defaults to ${BASE_HREF}api (i.e. /api), a path the browser resolves
# against whatever host it reached the explorer on. nginx serves the explorer
# and the electrs API on the same origin, so this works from any network.
CMD sh -c "npm run dist -- ${FLAVOR} && serve dist -l ${PORT} -s"
