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

    def open_popup(self, url):
        try:
            popup = webview.create_window("Popup", url if url else "<html><body></body></html>",
                                          width=900, height=700, resizable=True)
            return {"ok": True}
        except Exception as e:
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
            popup_shim_js = r"""
            (function(){
              if (window._patched_window_open) return;
              window._patched_window_open = true;

              function createModalIframe(url, name, specs) {
                try {
                  var overlay = document.createElement('div');
                  overlay.style.position = 'fixed';
                  overlay.style.left = '0';
                  overlay.style.top = '0';
                  overlay.style.width = '100%';
                  overlay.style.height = '100%';
                  overlay.style.zIndex = String(2147483647);
                  overlay.style.background = 'rgba(0,0,0,0.6)';
                  overlay.style.display = 'flex';
                  overlay.style.alignItems = 'center';
                  overlay.style.justifyContent = 'center';

                  var container = document.createElement('div');
                  container.style.position = 'relative';
                  container.style.width = '90%';
                  container.style.height = '90%';
                  container.style.background = 'white';
                  container.style.borderRadius = '6px';
                  container.style.overflow = 'hidden';
                  container.style.boxShadow = '0 0 12px rgba(0,0,0,0.5)';
                  container.addEventListener('click', function(e){ e.stopPropagation(); });

                  var closeBtn = document.createElement('button');
                  closeBtn.textContent = '×';
                  closeBtn.style.position = 'absolute';
                  closeBtn.style.right = '12px';
                  closeBtn.style.top = '8px';
                  closeBtn.style.zIndex = '10000000';
                  closeBtn.style.fontSize = '22px';
                  closeBtn.style.background = 'transparent';
                  closeBtn.style.border = 'none';
                  closeBtn.style.cursor = 'pointer';
                  closeBtn.addEventListener('click', function(ev){ ev.stopPropagation(); try{ document.body.removeChild(overlay); }catch(e){} });

                  var iframe = document.createElement('iframe');
                  iframe.style.width = '100%';
                  iframe.style.height = '100%';
                  iframe.style.border = 'none';
                  iframe.style.display = 'block';

                  if (!url || String(url).indexOf('about:') === 0) {
                    try { iframe.src = 'about:blank'; } catch(e){ console.warn('set iframe.src failed', e); }
                  } else {
                    try { iframe.src = url; } catch (e) { console.warn('set iframe src failed', e); }
                  }

                  container.appendChild(closeBtn);
                  container.appendChild(iframe);
                  overlay.appendChild(container);

                  overlay.addEventListener('click', function(){ try { document.body.removeChild(overlay); } catch(e){} });

                  document.body.appendChild(overlay);

                  var proxy = {
                    _closed: false,
                    close: function(){
                      if (this._closed) return;
                      this._closed = true;
                      try{ document.body.removeChild(overlay); }catch(e){}
                    },
                    focus: function(){
                      try { iframe.contentWindow && iframe.contentWindow.focus && iframe.contentWindow.focus(); }catch(e){}
                    },
                    postMessage: function(msg, targetOrigin){
                      try { iframe.contentWindow && iframe.contentWindow.postMessage(msg, targetOrigin || '*'); }catch(e){}
                    },
                    document: undefined
                  };

                  function tryExposeDocument() {
                    try {
                      var doc = iframe.contentDocument || (iframe.contentWindow && iframe.contentWindow.document);
                      if (!doc) return false;

                      proxy.document = {
                        open: function(){ try { if (doc.open) doc.open(); }catch(e){console.error(e);} },
                        write: function(s){
                          try {
                            if (doc.open) doc.open();
                            doc.write(s);
                            if (doc.close) doc.close();
                          } catch(e) {
                            console.error('proxy.document.write failed', e);
                          }
                        },
                        close: function(){ try { if (doc.close) doc.close(); }catch(e){console.error(e);} }
                      };

                      try { if (iframe.contentWindow) iframe.contentWindow.opener = window; } catch(e) {}

                      return true;
                    } catch (ex) {
                      return false;
                    }
                  }

                  var exposed = tryExposeDocument();
                  if (!exposed) {
                    iframe.addEventListener('load', function(){
                      tryExposeDocument();
                    }, { once: true });
                  }

                  return proxy;
                } catch (ex) {
                  console.error('createModalIframe exception', ex);
                  return null;
                }
              }

              var originalOpen = window.open.bind(window);

              window.open = function(url, name, specs) {
                try {
                  if (!url || String(url).indexOf('about:') === 0) {
                    return createModalIframe('', name, specs);
                  }
                  if (/^https?:\/\//i.test(url)) {
                    return createModalIframe(url, name, specs);
                  }
                } catch (e) {
                  console.warn('window.open shim error', e);
                }
                try { return originalOpen(url, name, specs); } catch(e) { return null; }
              };

              document.addEventListener('click', function(e){
                try {
                  var el = e.target;
                  while (el && el !== document) {
                    if (el.tagName && el.tagName.toLowerCase() === 'a' && el.target === '_blank' && el.href) {
                      e.preventDefault();
                      window.open(el.href, '_blank');
                      return;
                    }
                    el = el.parentNode;
                  }
                } catch (ex) { /* noop */ }
              }, true);

            })();
            """

            try:
                game_win.evaluate_js(popup_shim_js)
            except Exception as e:
                print("[inject shim] failed:", e)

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
                    try:
                        game_win.evaluate_js(f'alert("[inject] failed {mod_url}: {e}")')
                    except Exception:
                        pass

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
    webview.settings['OPEN_EXTERNAL_LINKS_IN_BROWSER'] = True
    webview.settings['ALLOW_DOWNLOADS'] = True

    webview.start(gui='edgechromium', debug=True, ssl=True,
                  storage_path=str(CACHE_DIR), private_mode=False)


if __name__ == "__main__":
    _ = read_config()
    start_main_ui()
