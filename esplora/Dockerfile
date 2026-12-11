# syntax=docker/dockerfile:1
# Blockstream Esplora explorer, built and served at container start.
#
# The source is fetched from ESPLORA_REPO at ESPLORA_REF. The ref is re-checked on
# every build, so new commits on a branch are picked up; set a commit SHA to pin it.
ARG NODE_VERSION=26

FROM node:${NODE_VERSION}-alpine
ARG ESPLORA_REPO=https://github.com/Blockstream/esplora.git
ARG ESPLORA_REF=esplora_v3.0.0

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

# liquid-signet flavor: liquid-testnet without its hardcoded NATIVE_ASSET_ID (the
# public testnet's tLBTC), so the value comes from the container env instead. Set 
# NATIVE_ASSET_ID to the federation's pegged asset: elements-cli getsidechaininfo | jq -r .pegged_asset
# If unset, esplora falls back to the Liquid mainnet L-BTC id.
RUN cp -R flavors/liquid-testnet flavors/liquid-signet && \
    sed -i '/NATIVE_ASSET_ID=/d' flavors/liquid-signet/config.env

# Expose port
EXPOSE $PORT

# Build and serve at runtime with proper environment variables.
# 1 defaults to ${BASE_HREF}api (i.e. /api), a path the browser resolves
# against whatever host it reached the explorer on. nginx serves the explorer
# and the electrs API on the same origin, so this works from any network.
CMD sh -c "npm run dist -- ${FLAVOR} && serve dist -l ${PORT} -s"
