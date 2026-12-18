ARG BASE_IMAGE=grafana/grafana:13.4.0@sha256:0dcf4655bb133fe9f477dadc16c89b28d3da234b4598221ea693c391ac0d68b2
FROM ${BASE_IMAGE}
ARG TARGETARCH
USER root
COPY apk/ /build/apk/
RUN --network=none set -eu; \
    arch="$(apk --print-arch)"; \
    apk info -v > /build/base-os.txt; \
    apk verify /build/apk/${arch}/libssl3-3.5.10-r0.apk /build/apk/${arch}/libcrypto3-3.5.10-r0.apk; \
    apk --no-network add /build/apk/${arch}/libssl3-3.5.10-r0.apk /build/apk/${arch}/libcrypto3-3.5.10-r0.apk; \
    apk info -v > /build/effective-os.txt; \
    sed -e 's/^libcrypto3-3.5.9-r0$/libcrypto3-3.5.10-r0/' -e 's/^libssl3-3.5.9-r0$/libssl3-3.5.10-r0/' /build/base-os.txt > /build/expected-os.txt; \
    cmp /build/expected-os.txt /build/effective-os.txt; \
    apk info -v | grep -qx libssl3-3.5.10-r0; \
    apk info -v | grep -qx libcrypto3-3.5.10-r0; \
    rm -rf /usr/share/grafana/data/plugins-bundled/jaeger /usr/share/grafana/data/plugins-bundled/grafana-assistant-app /usr/share/grafana/data/plugins-bundled/grafana-postgresql-datasource
COPY plugin/${TARGETARCH}/ /usr/share/grafana/data/plugins-bundled/grafana-postgresql-datasource/
ENV GF_PLUGINS_DISABLE_PLUGINS=jaeger,grafana-assistant-app \
    GF_PLUGINS_PREINSTALL_DISABLED=true GF_PLUGINS_PREINSTALL_AUTO_UPDATE=false \
    GF_PLUGINS_PREINSTALL="" GF_PLUGINS_PREINSTALL_SYNC="" \
    GF_PLUGINS_PLUGIN_ADMIN_ENABLED=false GF_PLUGINS_PLUGIN_ADMIN_EXTERNAL_MANAGE_ENABLED=false \
    GF_PLUGINS_ALLOW_LOADING_UNSIGNED_PLUGINS="" \
    GF_ANALYTICS_REPORTING_ENABLED=false GF_ANALYTICS_CHECK_FOR_UPDATES=false \
    GF_ANALYTICS_CHECK_FOR_PLUGIN_UPDATES=false GF_CLOUD_MIGRATION_ENABLED=false \
    GF_ANALYTICS_FEEDBACK_LINKS_ENABLED=false GF_ANALYTICS_INSTRUMENTATION_ENABLED=false \
    GF_AUTH_ANONYMOUS_ENABLED=false GF_USERS_ALLOW_SIGN_UP=false GF_USERS_ALLOW_ORG_CREATE=false
USER grafana
ENTRYPOINT ["/bin/sh", "-c", "export PC_READER_PASSWORD=\"$(cat /run/secrets/reader_password)\"; exec /run.sh"]
