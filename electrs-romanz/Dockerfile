ARG OS=ubuntu
ARG OS_VER=focal
FROM ${OS}:${OS_VER} as electrum-server
ARG DEBIAN_FRONTEND=noninteractive

# Set TimeZone
ENV TIMEZONE=Europe/Rome
RUN ln -snf /usr/share/zoneinfo/$TIMEZONE /etc/localtime && echo $TIMEZONE > /etc/timezone

# Install dependencies
RUN apt-get update -qq && apt-get install -qq -y \
    nano curl gpg jq openssl git build-essential clang cmake

# Install Rust via rustup (apt's cargo is too old to parse recent Cargo.lock files)
ARG RUST_VER=1.95
ENV PATH="/root/.cargo/bin:$PATH"
RUN curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | \
    sh -s -- -y --default-toolchain ${RUST_VER} --profile minimal

# 0.9.x can't parse Bitcoin Core 28's list-typed `warnings` RPC field;
# 0.12+ requires Bitcoin Core 31+, so stay on 0.11.x until bitcoind is upgraded.
ARG ELECTRS_VERSION="0.11.1"
ENV BTC_HOST="btc_sig_miner"
ENV BTC_P2P_PORT=38333
ENV BTC_RPC_PORT=38332
RUN mkdir -p /electrum

RUN cd /electrum && \
    git clone --depth=1 --branch v${ELECTRS_VERSION} https://github.com/romanz/electrs.git

# Verify signs
RUN cd /electrum/electrs && \
    curl https://romanzey.de/pgp.txt | gpg --import && \
    git verify-tag v${ELECTRS_VERSION}

# Build electrs
RUN cd /electrum/electrs && \
    cargo build --locked --release && \
    install -m 0755 -o root -g root -t /usr/local/bin /electrum/electrs/target/release/electrs

COPY electrs-entrypoint.sh /usr/local/bin
COPY create-conf.sh /usr/local/bin
COPY wait-for-bitcoind.sh /usr/local/bin
RUN chmod +x /usr/local/bin/electrs-entrypoint.sh
RUN chmod +x /usr/local/bin/create-conf.sh
RUN chmod +x /usr/local/bin/wait-for-bitcoind.sh

EXPOSE 60601
ENTRYPOINT ["/usr/local/bin/electrs-entrypoint.sh"]

WORKDIR /root/electrs
CMD ["electrs", "--conf", "/electrum/electrs.conf"]
