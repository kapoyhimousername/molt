"""Answers of the phone engine for the pictures: the demo tablet, without a device."""
import json
import os
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "android/app/src/main/python")]
from molt.gui import demo
from molt import engine, core, helptext
import molt_phone
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
def put(n,d): json.dump(d,open('%s/%s.json' % (OUT, n), 'w'),ensure_ascii=False)
env=demo.workspace()
e=engine.Engine(lambda *a:None,root=env.root,watch=False)
put('doctor',e.do_doctor())
d=e.do_device()
d['connection']='phone'
c=e.do_check()
put('check',c)
rv=e.do_review({"com.heytap.browser":"disable","com.heytap.market":"mute"})
put('review',rv)
e.do_apply(rv['run'])
put('history',e.do_history())
put('repair_check',e.do_repair_check())
put('tweaks',e.do_tweaks())
put('tweak_sets',e.do_tweak_sets())
put('official',e.do_official())
put('keyboards',e.do_keyboards())
d=e.do_device()
put('device',d)
put('help',helptext.load('phone'))
put('option',False)
pe = molt_phone.PhoneEngine.__new__(molt_phone.PhoneEngine)
pe.__dict__ = e.__dict__
s = pe.do_setup('oplus',36,'en-US')
put('setup',s)
put('boot',{"version":core.TOOL_VERSION,"connection":{"state":"usb"},"device":d,"pictures":core.read_json(os.path.join(core.DATA_DIR,"device_pictures.json")),"unfinished":None})
