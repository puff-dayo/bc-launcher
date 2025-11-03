import json
import os
import platform
import subprocess
import sys
import threading
import traceback
from pathlib import Path
from typing import List, Dict

import requests

from utils.fetch_server import fetch_latest_bc, fallback_servers
from utils.main_ui import MAIN_HTML
from utils.proxy import apply_proxy_settings_from_config, get_proxies


def get_app_base_dir() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


BASE_DIR = get_app_base_dir()
CACHE_DIR = BASE_DIR / "BCL_Caches"
CACHE_DIR.mkdir(parents=True, exist_ok=True)

os.environ.setdefault("WEBVIEW2_USER_DATA_FOLDER", str(CACHE_DIR))

CONFIG_PATH = BASE_DIR / "config.js"


def read_config() -> Dict:
    if not CONFIG_PATH.exists():
        cfg = {"mods": [], "last_server": None, "proxy": {"enabled": False, "host": "", "port": ""}}
        write_config(cfg)
        return cfg
    try:
        text = CONFIG_PATH.read_text(encoding="utf-8")
        start = text.find("=")
        if start != -1:
            json_part = text[start + 1:].strip().rstrip(";")
            cfg = json.loads(json_part)
            cfg.setdefault("mods", [])
            cfg.setdefault("last_server", None)
            cfg.setdefault("proxy", {"enabled": False, "host": "", "port": ""})
            return cfg
    except Exception:
        traceback.print_exc()
    cfg = {"mods": [], "last_server": None, "proxy": {"enabled": False, "host": "", "port": ""}}
    write_config(cfg)
    return cfg


def write_config(cfg: Dict):
    content = "window.bctConfig = " + json.dumps(cfg, ensure_ascii=False, indent=2) + ";"
    CONFIG_PATH.write_text(content, encoding="utf-8")


class Api:
    def read_config(self):
        return read_config()

    def save_config(self, cfg):
        write_config(cfg)
        return {"ok": True}

    def get_servers(self, force_refresh=False):
        try:
            return fetch_latest_bc()
        except Exception:
            return fallback_servers()

    def start_game(self, server_url, mods: List[str]):
        t = threading.Thread(target=_open_game_window, args=(server_url, mods), daemon=True)
        t.start()
        return {"ok": True}

    def open_cache(self):
        try:
            p = str(CACHE_DIR)
            if platform.system() == "Windows":
                os.startfile(p)
            elif platform.system() == "Darwin":
                subprocess.Popen(["open", p])
            else:
                subprocess.Popen(["xdg-open", p])
            return {"ok": True}
        except Exception as e:
            print("open_cache failed:", e)
            return {"ok": False, "error": str(e)}


import webview


def _open_game_window(server_url: str, mods: List[str]):
    try:
        game_win = webview.create_window(
            'BondageClub',
            server_url,
            width=1280,
            height=800,
            resizable=True,
            background_color='#000000',
            text_select=True,
        )

        def on_loaded():
            for mod_url in mods:
                try:
                    r = requests.get(mod_url, timeout=10, proxies=get_proxies())
                    r.raise_for_status()
                    script_src = r.text
                    safe_js = json.dumps(script_src)
                    inject_code = f"""
                    (function(){{
                      try {{
                        var s = document.createElement('script');
                        s.type = 'text/javascript';
                        s.textContent = {safe_js};
                        document.head.appendChild(s);
                        console.info('Injected mod from {mod_url}');
                      }} catch(e){{console.error(e);}}
                    }})();
                    """
                    try:
                        game_win.evaluate_js(inject_code)
                    except Exception:
                        pass
                except Exception as e:
                    print(f"[inject] failed {mod_url}: {e}")
                    game_win.evaluate_js(f'alert("[inject] failed {mod_url}: {e}")')

        game_win.events.loaded += on_loaded
    except Exception as e:
        print("Failed to open game window:", e, traceback.format_exc())


def start_main_ui():
    cfg = read_config()
    apply_proxy_settings_from_config(cfg)

    api = Api()
    main_window = webview.create_window(
        'BC Launcher',
        html=MAIN_HTML,
        width=1280,
        height=800,
        resizable=True,
        background_color='#1e1e2e',
        text_select=True,
        js_api=api
    )
    webview.settings['OPEN_DEVTOOLS_IN_DEBUG'] = False
    webview.start(gui='edgechromium', debug=True, ssl=True,
                  storage_path=str(CACHE_DIR), private_mode=False)


if __name__ == "__main__":
    _ = read_config()
    start_main_ui()
