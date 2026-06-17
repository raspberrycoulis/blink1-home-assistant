FROM ghcr.io/home-assistant/base:latest

ARG BUILD_VERSION
ARG BUILD_ARCH

LABEL \
  io.hass.version="${BUILD_VERSION}" \
  io.hass.type="app" \
  io.hass.arch="${BUILD_ARCH}"

RUN apk add --no-cache \
    python3 \
    py3-paho-mqtt \
    git \
    build-base \
    eudev-dev \
    linux-headers \
    pkgconf \
    bash

RUN git clone https://github.com/todbot/blink1-tool.git /tmp/blink1-tool \
    && cd /tmp/blink1-tool \
    && make \
    && cp blink1-tool /usr/local/bin/blink1-tool \
    && chmod +x /usr/local/bin/blink1-tool \
    && rm -rf /tmp/blink1-tool

COPY run.sh /
COPY blink1_mqtt.py /

RUN chmod a+x /run.sh

CMD [ "/run.sh" ]
