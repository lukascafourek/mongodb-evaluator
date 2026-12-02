# This Dockerfile is used to build a multi-stage container image that includes Node.js, Go, Rust, and Python.
FROM node:22.23.5-bookworm AS node
FROM golang:1.27.4-bookworm AS go
FROM rust:1.100.0-bookworm AS rust
FROM python:3.12.16-bookworm
COPY --from=node /usr/local/bin/node /usr/local/bin/node
COPY --from=node /usr/local/lib/node_modules/ /usr/local/lib/node_modules/
COPY --from=go /usr/local/go/ /usr/local/go/
COPY --from=rust /usr/local/cargo/ /usr/local/cargo/
COPY --from=rust /usr/local/rustup/ /usr/local/rustup/
ENV CARGO_HOME=/usr/local/cargo \
    RUSTUP_HOME=/usr/local/rustup \
    GOPATH=/tmp/go \
    GOTOOLCHAIN=local \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    NPM_CONFIG_UPDATE_NOTIFIER=false \
    PATH=/usr/local/go/bin:/usr/local/cargo/bin:$PATH
RUN apt-get update \
    && apt-get install -y --no-install-recommends build-essential git patch pkg-config libssl-dev ca-certificates \
    && rm -rf /var/lib/apt/lists/* \
    && ln -s /usr/local/lib/node_modules/npm/bin/npm-cli.js /usr/local/bin/npm \
    && ln -s /usr/local/lib/node_modules/npm/bin/npx-cli.js /usr/local/bin/npx \
    && chmod -R a+rwX "$CARGO_HOME" "$RUSTUP_HOME" \
    && python3 --version \
    && python3 -m venv --help >/dev/null \
    && node --version \
    && npm --version \
    && go version \
    && rustc --version \
    && cargo --version
