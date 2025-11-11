import datetime

import requests

from utils.proxy import get_proxies


def fallback_servers():
    now = datetime.datetime.utcnow()
    year = now.year
    month = now.month
    day = now.day
    v_number = int((year - 2025) * 12 + (month - 1)) + 111 + (1 if day >= 16 else 0)
    version = f"R{v_number}"
    return [
        {"version": version, "url": f"https://www.bondageprojects.elementfx.com/{version}/BondageClub/"},
        {"version": version, "url": f"https://www.bondage-europe.com/{version}/BondageClub/"},
        {"version": version, "url": f"https://www.bondageprojects.elementfx.com/{version}/BondageClub/"},
    ]


def fetch_latest_bc():
    url = "https://bondageprojects.com/club_game/"
    try:
        resp = requests.get(url, headers={"Cache-Control": "no-store"}, timeout=10, proxies=get_proxies())
        resp.raise_for_status()
        html = resp.text
        import re
        matches = re.findall(r"onclick=\"window\.location='(https:\/\/www\.bondage[^']+)'", html)
        versions = []
        for m in matches:
            vm = re.search(r"R\d+", m)
            if vm:
                versions.append({"version": vm.group(0), "url": m})
        if versions:
            return versions
    except Exception:
        pass
    return fallback_servers()
