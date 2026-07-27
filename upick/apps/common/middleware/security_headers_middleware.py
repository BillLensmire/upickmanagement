import logging
import re
from django.conf import settings
from django.http import HttpResponseForbidden

logger = logging.getLogger(__name__)

class HostHeaderProtectionMiddleware:
    """
    Middleware that:
      • Blocks invalid/suspicious Host headers (uses ALLOWED_HOSTS from settings).
      • Blocks common exploit or scanner paths (WordPress, PHPUnit, CGI, ThinkPHP, Docker API, etc.).
      • Applies User-Agent filtering for known scanner UAs when combined with suspicious paths.
      • Logs details to help identify scanning activity.
    """

    BAD_USER_AGENTS = [
        "libredtail-http",
        "python-requests",
        "nikto",
        "sqlmap",
    ]

    def __init__(self, get_response):
        self.get_response = get_response
        self.allowed_hosts = set(settings.ALLOWED_HOSTS)

        # Combined/expanded block patterns based on your logs
        self.blocked_path_patterns = [
            # WordPress / generic
            r"^/wp-.*",
            r"^/xmlrpc\.php",
            # Admin panels / common scanners
            r"^/phpmyadmin.*",
            r"^/pma.*",
            r"^/config\.php",
            r"^/vendor/.*",
            r"^/\.env",
            r"^/cgi-bin/.*",
            r"^/HNAP1",
            r"^/shell.*",
            r"^/admin/.*php",
            r"^/luci/.*",                 # OpenWRT luci UI probes

            # PHPUnit / eval-stdin RCE patterns (many variants)
            r"^.*/phpunit.*eval-stdin\.php$",
            r"^.*/vendor/phpunit.*eval-stdin\.php$",
            r"^.*/lib/phpunit.*eval-stdin\.php$",
            r"^.*/laravel/vendor/phpunit.*eval-stdin\.php$",
            r"^.*/zend/vendor/phpunit.*eval-stdin\.php$",
            r"^.*/workspace/drupal/vendor/phpunit.*eval-stdin\.php$",
            r"^.*/(tests?|test|testing)/vendor/phpunit.*eval-stdin\.php$",
            r"^.*/(api|cms|crm|panel|backup|blog|public|apps?|ws|demo)/vendor/phpunit.*eval-stdin\.php$",

            # Malicious query-injection / php include attempts
            r".*allow_url_include.*php://input.*",
            r".*auto_prepend_file.*php://input.*",

            # ThinkPHP / remote-invocation / call_user_func_array / md5 probes
            r".*invokefunction.*",
            r".*call_user_func_array.*",
            r".*vars\[0\]=md5.*",
            r".*vars%5B0%5D=md5.*",       # URL-encoded variant
            r".*\\think\\app\\invokefunction.*",

            # Path traversal / lang / pearcmd / echo payloads
            r".*lang=.*\.\./.*",
            r".*config-create.*pearcmd.*",
            r".*/\?lang=.*\.\./.*",
            r".*\<\?echo\(md5\(\".*",    # crude match for php echo(md5("..."))

            # Docker API probe
            r"^/containers/json$",

            # Generic file / path patterns often probed
            r".*/(index|public)/.*\?s=.*",  # thinkphp-like / index.php?s=/...
        ]

        self.compiled_blocked_paths = [re.compile(p, re.IGNORECASE) for p in self.blocked_path_patterns]

    def __call__(self, request):
        host = request.META.get("HTTP_HOST", "")
        ip = request.META.get("REMOTE_ADDR", "unknown")
        path = request.path or ""
        query = request.META.get("QUERY_STRING", "") or ""
        ua = (request.META.get("HTTP_USER_AGENT") or "").lower()

        # 1) Host header validation
        if not self._is_allowed_host(host):
            logger.warning("🚫 Suspicious Host header: %s from IP %s path=%s?%s UA=%s",
                           host, ip, path, query, ua)
            return HttpResponseForbidden("Invalid host header.")

        # Build full path (path + query) for pattern checks
        full_path = path + ("?" + query if query else "")

        # 2) Path-based checks
        for pattern in self.compiled_blocked_paths:
            if pattern.search(full_path):
                logger.warning("🚫 Blocked suspicious path: %s from IP %s host=%s UA=%s",
                               full_path, ip, host, ua)
                return HttpResponseForbidden("Forbidden path.")

        # 3) UA-based heuristics: block known scanning UAs if they touch suspicious endpoints
        for bad_ua in self.BAD_USER_AGENTS:
            if bad_ua in ua:
                # if UA appears but the request is benign (e.g. GET /) allow; otherwise block
                if full_path != "/" and full_path != "":
                    logger.warning("🚫 Blocked request from suspicious UA: %s path=%s ip=%s host=%s",
                                   ua, full_path, ip, host)
                    return HttpResponseForbidden("Forbidden User-Agent.")
                # else: allow root health-check style requests from python-requests
                break

        # If everything looks OK, continue normal flow
        return self.get_response(request)

    def _is_allowed_host(self, host: str) -> bool:
        """Check host against settings.ALLOWED_HOSTS (covers subdomain matches)."""
        if not self.allowed_hosts:
            return host in ("localhost", "127.0.0.1", "[::1]")
        # Normalise host (remove port if present)
        host_only = host.split(":")[0].lower()
        return any(
            host_only == allowed.lower() or host_only.endswith("." + allowed.lower())
            for allowed in self.allowed_hosts
        )
