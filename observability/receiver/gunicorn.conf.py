"""Frozen sync occupancy profile; safe logging never forwards arbitrary messages."""
import logging
import resource

from gunicorn.glogging import Logger

bind = "0.0.0.0:4318"  # Container only; host publication is explicitly127.0.0.1.
worker_class = "sync"
workers = 2
threads = 1
timeout = 5
graceful_timeout = 5
backlog = 8
keepalive = 0
limit_request_line = 2048
limit_request_fields = 16
limit_request_field_size = 2048
forwarded_allow_ips = ""
accesslog = None
disable_redirect_access_to_syslog = True
preload_app = False


class SafeSink(logging.Handler):
    def emit(self, record):
        # Intentionally do not stringify message, args or exc_info. Even parser
        # diagnostics may contain untrusted header/body fragments.
        import sys
        sys.stderr.write("receiver_event\n")


class SafeLogger(Logger):
    def setup(self, cfg):
        self.error_log.handlers = [SafeSink()]
        self.error_log.propagate = False
        self.error_log.setLevel(logging.INFO)
        self.access_log.handlers = [logging.NullHandler()]
        self.access_log.propagate = False


logger_class = SafeLogger


def post_fork(server, worker):
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
