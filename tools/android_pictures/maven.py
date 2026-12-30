"""A small Maven client: resolves libraries with their dependencies and unpacks AAR files. Used by run.sh only.

    python maven.py LIST_FILE group:artifact:version ...     # writes a class path into LIST_FILE
"""
import concurrent.futures as cf
import os
import re
import sys
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
import zipfile

R=["https://dl.google.com/dl/android/maven2/","https://repo1.maven.org/maven2/","https://jitpack.io/"]
C='cache/'
def get(rel):
    p=C+rel
    if os.path.exists(p): return p
    if os.path.exists(p+'.no'): return None
    g=rel.startswith(('androidx/','com/android/','com/google/android/'))
    for r in (R if g else [R[1],R[0],R[2]] ):
        for t in range(6):
            try:
                d=urllib.request.urlopen(r+rel,timeout=120).read(); os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'wb').write(d); return p
            except urllib.error.HTTPError as e:
                if e.code==429: time.sleep(3+3*t); continue
                break
            except Exception: time.sleep(1)
    os.makedirs(os.path.dirname(p),exist_ok=True); open(p+'.no','w'); return None
def path(g,a,v,ext): return f"{g.replace('.','/')}/{a}/{v}/{a}-{v}.{ext}"
poms={}
def pom(g,a,v):
    k=(g,a,v)
    if k in poms: return poms[k]
    f=get(path(g,a,v,'pom'))
    if not f: poms[k]=None; return None
    x=re.sub(r'\sxmlns(:\w+)?="[^"]+"','',open(f,encoding='utf-8').read(),flags=0); x=re.sub(r'xsi:\w+="[^"]*"','',x); t=ET.fromstring(x)
    props={'project.groupId':g,'project.version':v,'project.artifactId':a,'version':v,'pom.version':v}; man={}
    par=t.find('parent')
    if par is not None:
        q=pom(*[par.findtext(n).strip() for n in('groupId','artifactId','version')])
        if q: props={**q['props'],**props}; man.update(q['man'])
    for e in t.findall('properties/*'): props[e.tag]=(e.text or '').strip()
    def sub(s):
        s=(s or '').strip()
        for _ in range(5): s=re.sub(r'\$\{([^}]+)\}',lambda m:props.get(m.group(1),m.group(0)),s)
        return s
    for d in t.findall('dependencyManagement/dependencies/dependency'):
        G,A,V=[sub(d.findtext(n)) for n in('groupId','artifactId','version')]
        if d.findtext('scope')=='import':
            q=pom(G,A,V); 
            if q: man={**q['man'],**man}
        else: man[G,A]=V
    deps=[]
    for d in t.findall('dependencies/dependency'):
        if (d.findtext('scope') or 'compile').strip() not in('compile','runtime') or (d.findtext('optional') or '')=='true': continue
        G,A,V=[sub(d.findtext(n)) for n in('groupId','artifactId','version')]; V=V or man.get((G,A),''); V=V.strip('[]').split(',')[0]
        deps.append((G,A,V,{(e.findtext('groupId'),e.findtext('artifactId')) for e in d.findall('exclusions/exclusion')}))
    poms[k]={'props':props,'man':man,'deps':deps,'pack':sub(t.findtext('packaging')) or 'jar'}; return poms[k]
def key(v): return [int(x) if x.isdigit() else -1 for x in re.split(r'[.\-]',v)]
def resolve(roots):
    best={}; q=[tuple(r.split(':')) for r in roots]
    while q:
        g,a,v=q.pop(0)
        if (g,a) in best and key(best[g,a])>=key(v): continue
        best[g,a]=v; p=pom(g,a,v)
        if not p: print('no pom',g,a,v,file=sys.stderr); continue
        for G,A,V,_ in p['deps']:
            if V: q.append((G,A,V))
    return best
def fetch(best):
    def one(i):
        (g,a),v=i; p=pom(g,a,v)
        for e in (['aar','jar'] if p and p['pack']=='aar' or g.startswith('androidx') else ['jar','aar']):
            f=get(path(g,a,v,e))
            if f: return f
        return None
    with cf.ThreadPoolExecutor(6) as ex: fs=[f for f in ex.map(one,best.items()) if f]
    out=[]
    for f in fs:
        if f.endswith('.aar'):
            d=f[:-4]
            if not os.path.isdir(d): zipfile.ZipFile(f).extractall(d)
            if os.path.exists(d+'/classes.jar'): out.append(os.path.abspath(d+'/classes.jar'))
            for l in (os.listdir(d+'/libs') if os.path.isdir(d+'/libs') else []): out.append(os.path.abspath(d+'/libs/'+l))
        else: out.append(os.path.abspath(f))
    return out
if __name__=='__main__':
    b=resolve(sys.argv[2:]); print(len(b),'modules'); f=fetch(b); open(sys.argv[1],'w').write(':'.join(f)); print(len(f),'files')
