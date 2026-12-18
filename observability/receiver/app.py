"""Authenticated, bounded WSGI endpoint. Never log/refelect request material."""
import hashlib
import hmac
import os
import re
from pathlib import Path

from observation_contract import ContractError, MAX_BYTES, canonical, now_utc, parse_json
import otlp
import store

STATUS = {200: "OK", 400: "Bad Request", 401: "Unauthorized", 403: "Forbidden",
          404: "Not Found", 405: "Method Not Allowed", 413: "Content Too Large",
          415: "Unsupported Media Type", 503: "Service Unavailable", 500: "Internal Server Error"}


def reply(start_response, status, value):
    body = canonical(value).encode("utf-8")
    headers = [("Content-Type", "application/json"), ("Content-Length", str(len(body))),
               ("Cache-Control", "no-store")]
    if status == 503:
        headers.append(("Retry-After", "1"))
    start_response(str(status) + " " + STATUS[status], headers)
    return [body]


def read_body(environ, maximum):
    length = environ.get("CONTENT_LENGTH", "")
    if environ.get("HTTP_TRANSFER_ENCODING") or not re.fullmatch("[0-9]{1,6}", length):
        raise ValueError("invalid_request")
    count = int(length)
    if count > maximum:
        raise ValueError("payload_too_large")
    if count < 1:
        raise ValueError("invalid_request")
    output = bytearray()
    while len(output) < count:
        chunk = environ["wsgi.input"].read(min(8192, count - len(output)))
        if not chunk:
            raise ValueError("invalid_request")
        output.extend(chunk)
    return bytes(output)


def application(environ, start_response):
    try:
        instance = os.environ["PC_INSTANCE_ID"]
        definition = os.environ["PC_DEFINITION_ID"]
        path, method = environ.get("PATH_INFO"), environ.get("REQUEST_METHOD")
        if environ.get("HTTP_ORIGIN") is not None:
            return reply(start_response, 403, {"message": "forbidden_origin"})
        if environ.get("HTTP_HOST") != os.environ["PC_EXPECTED_HOST"] or environ.get("QUERY_STRING"):
            return reply(start_response, 400, {"message": "invalid_request"})
        if path not in ("/healthz", "/pc/challenge", "/v1/logs"):
            return reply(start_response, 404, {"message": "not_found"})
        if method != ("GET" if path == "/healthz" else "POST"):
            return reply(start_response, 405, {"message": "method_not_allowed"})
        if path == "/healthz":
            persistent = store.ready(instance, definition)
            return reply(start_response, 200 if persistent else 503, {
                "instance_id": instance, "contract": "pc-ingest.v1",
                "schemas": ["pc_observation.v1"], "ingestion_path": "/v1/logs",
                "persistent_ready": persistent, "observed_at": now_utc()})
        if path == "/v1/logs":
            key = Path("/run/secrets/ingest_key").read_text().strip()
            if not hmac.compare_digest(environ.get("HTTP_AUTHORIZATION", ""), "Bearer " + key):
                return reply(start_response, 401, {"message": "unauthorized"})
        if environ.get("CONTENT_TYPE", "").lower() != "application/json":
            return reply(start_response, 415, {"message": "unsupported_media"})
        encoding = environ.get("HTTP_CONTENT_ENCODING", "identity").lower()
        if encoding not in ("identity", "gzip") or (path == "/pc/challenge" and encoding != "identity"):
            return reply(start_response, 415, {"message": "unsupported_media"})
        raw = read_body(environ, 256 if path == "/pc/challenge" else MAX_BYTES)
        if path == "/pc/challenge":
            value = parse_json(raw)
            if not isinstance(value, dict) or set(value) != {"nonce"} or \
                    not isinstance(value["nonce"], str) or not re.fullmatch("[a-f0-9]{64}", value["nonce"]):
                raise ValueError("invalid_request")
            proof = Path("/run/secrets/proof_key").read_bytes()
            mac = hmac.new(proof, canonical([
                "pc-server-proof.v1", value["nonce"], instance, definition, "pc-ingest.v1"
            ]).encode(), hashlib.sha256).hexdigest()
            return reply(start_response, 200, {
                "nonce": value["nonce"], "instance_id": instance, "definition_id": definition,
                "contract": "pc-ingest.v1", "mac": mac})
        records = otlp.observations(raw, encoding)
        store.commit(records)
        return reply(start_response, 200, {})
    except store.StoreUnavailable:
        return reply(start_response, 503, {"message": "store_unavailable"})
    except (ValueError, ContractError) as error:
        code = str(error)
        status = 413 if code == "payload_too_large" else 400
        message = code if code in ("payload_too_large", "record_conflict") else "invalid_request"
        return reply(start_response, status, {"message": message})
    except Exception:
        return reply(start_response, 500, {"message": "internal_error"})
