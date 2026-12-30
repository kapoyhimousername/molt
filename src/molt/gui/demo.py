"""A simulated tablet with the system apps of the catalog, to look at the window without a device."""
from __future__ import annotations

import os
import re

from molt import core, selftest


OTHER = re.compile(r"^com\.(vivo|bbk|iqoo|miui|xiaomi|mi|samsung|sec)\.")


def _names(catalog):
    # The first 340 entries come from a real OnePlus tablet. The rest belongs to other brands and versions, and would make the tests three times as slow.
    got = [e.get("match") or e.get("package") for e in catalog["entries"][:340] + catalog["core"]]
    return sorted({n for n in got if re.fullmatch(r"[A-Za-z0-9_.]+", n) and not OTHER.match(n)})


def state():
    """The simulated OnePlus tablet of the self-test, with every app of the catalog that belongs to its brand."""
    st = selftest.coloros_state()
    st["appops_blocked"] = False
    have, uid = st["packages"], 11000
    catalog = core.read_json(os.path.join(core.DATA_DIR, "catalog.json"))
    partners = {"com.ss.android.ugc.aweme": "Douyin", "com.taobao.taobao": "Taobao", "com.spotify.music": "Spotify"}
    names = _names(catalog)
    for name in names + list(partners):
        if name not in have:
            uid += 1
            own = name in partners
            have[name] = selftest.pkg("/data/app/~~x/%s/base.apk" % name if own else "/system/app/%s/%s.apk" % (name, name), system=not own, uid=uid)
    st["props"]["ro.build.characteristics"] = "tablet"
    st["screen"] = [2120, 3000, 420]
    return st


def workspace():
    env = selftest.Env()
    env.auto_setup = False
    env.use_device(state())
    return env
