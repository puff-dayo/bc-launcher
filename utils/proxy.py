import os
from typing import Dict


def apply_proxy_settings_from_config(cfg: Dict):
    proxy = cfg.get("proxy") or {"enabled": False, "host": "", "port": ""}
    enabled = bool(proxy.get("enabled"))
    host = (proxy.get("host") or "").strip()
    port = str(proxy.get("port") or "").strip()
    if enabled and host and port:
        proxy_url = f"http://{host}:{port}"
        os.environ['http_proxy'] = proxy_url
        os.environ['https_proxy'] = proxy_url
        os.environ['WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS'] = f'--proxy-server={host}:{port}'
        os.environ['HTTP_PROXY'] = proxy_url
        os.environ['HTTPS_PROXY'] = proxy_url
        os.environ.setdefault("BCL_ACTIVE_PROXY", proxy_url)
    else:
        for k in ['http_proxy', 'https_proxy', 'HTTP_PROXY', 'HTTPS_PROXY', 'WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS',
                  'BCL_ACTIVE_PROXY']:
            os.environ.pop(k, None)


def get_proxies():
    http = os.environ.get('http_proxy') or os.environ.get('HTTP_PROXY')
    https = os.environ.get('https_proxy') or os.environ.get('HTTPS_PROXY')
    proxies = {}
    if http:
        proxies['http'] = http
    if https:
        proxies['https'] = https
    return proxies if proxies else None

