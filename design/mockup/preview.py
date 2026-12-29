"""Renders the mockup without the canvas, for pictures at any size. Usage: python preview.py OUT.png WIDTHxHEIGHT THEME "js to run" ["js" ...]
The pictures belong to their makers and are not in the repository. Put them into a folder, named as in assets.json,
and set MOCKUP_PICTURES to that folder. Needs: playwright."""
import json
import os
import re
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE = Path(__file__).parent
RT = r"""
class DCLogic{constructor(p){this.props=p;this.state={}}setState(o){Object.assign(this.state,typeof o==='function'?o(this.state):o);clearTimeout(this._r);this._r=setTimeout(()=>redraw__(),0)}}
const get=(p,s)=>{p=p.trim();if(p==='true')return true;if(p==='false')return false;return p.split('.').reduce((o,k)=>o==null?o:o[k],s)};
const fill=(t,s)=>{const m=t.match(/^\{\{([^}]+)\}\}$/);if(m)return get(m[1],s);return t.replace(/\{\{([^}]+)\}\}/g,(_,p)=>get(p,s)??'')};
const NS='http://www.w3.org/2000/svg';
function build(n,s,out){if(n.nodeType===3){out.append(document.createTextNode(String(fill(n.data,s)??'')));return}if(n.nodeType!==1)return;
const tag=n.localName;if(tag==='sc-if'){if(fill(n.getAttribute('value'),s))n.childNodes.forEach(c=>build(c,s,out));return}
if(tag==='sc-for'){(fill(n.getAttribute('list'),s)||[]).forEach((x,i)=>{const z={...s,[n.getAttribute('as')]:x,$index:i};n.childNodes.forEach(c=>build(c,z,out))});return}
const e=n.namespaceURI===NS?document.createElementNS(NS,tag):document.createElement(tag);
for(const a of n.attributes){const v=fill(a.value,s);if(a.name==='ref'){if(v)v.current=e;continue}if(/^on/.test(a.name)){e.addEventListener(a.name==='onchange'?'input':a.name.slice(2),v);continue}if(typeof v==='boolean'){if(/^aria/.test(a.name))e.setAttribute(a.name,v);else if(v)e.setAttribute(a.name,'');continue}
if(a.name==='src'&&/_blob/.test(v)){e.setAttribute('src',ASSETS[v.split('/').pop()]||'');continue}e.setAttribute(a.name,v)}
n.childNodes.forEach(c=>build(c,s,e));out.append(e)}
let C;const T=document.getElementById('tpl').content;function redraw__(){const h=document.getElementById('host'),f=document.createDocumentFragment(),keep=[...h.querySelectorAll('main')].map(x=>x.scrollTop)[0]||0;T.childNodes.forEach(c=>build(c,C.renderVals(),f));h.replaceChildren(f);const m=h.querySelector('main');if(m&&!C._top)m.scrollTop=keep;C._top=false}
"""

def main():
    out, size, theme, *steps = sys.argv[1:]
    w, h = map(int, size.split('x'))
    ids = json.loads((HERE / 'assets.json').read_text())
    assets = {k: (Path(os.environ.get('MOCKUP_PICTURES', HERE / 'pictures')) / v).resolve().as_uri() for k, v in ids.items()}
    fonts = re.search(r'FONTS = "([^"]+)"', (HERE / 'build.py').read_text()).group(1)
    page = f"""<!doctype html><meta charset=utf-8><link rel=stylesheet href="{fonts}"><style>{(HERE/'style.css').read_text()}</style><div id=host></div><template id=tpl>{(HERE/'markup.html').read_text()}</template>
<script>const ASSETS={json.dumps(assets)};{RT}{(HERE/'logic.js').read_text()};C=new Component({{startTheme:'{theme}'}});redraw__();</script>"""
    f = Path(out).with_suffix('.html').resolve()
    f.write_text(page, encoding='utf-8')
    with sync_playwright() as p:
        b = p.chromium.launch()
        g = b.new_page(viewport={'width': w, 'height': h})
        err = []
        g.on('pageerror', lambda e: err.append(str(e)[:200]))
        g.goto(f.as_uri())
        g.wait_for_timeout(700)
        g.evaluate('document.fonts.ready')
        for s in steps:
            g.evaluate(s)
            g.wait_for_timeout(750)
        g.screenshot(path=out)
        bad = g.evaluate("""()=>{const o=[];document.querySelectorAll('#host *').forEach(e=>{if(e.childElementCount===0&&e.textContent.trim()&&e.scrollWidth>e.clientWidth+1&&e.clientWidth>0&&getComputedStyle(e).display!=='inline')o.push([e.textContent.trim().slice(0,40),e.scrollWidth,e.clientWidth])});return o.slice(0,12)}""")
        print(out, 'errors', err, 'cut', bad)
        b.close()


if __name__ == '__main__':
    main()
