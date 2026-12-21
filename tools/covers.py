# Renders project covers (1200x750) in the site's cover style with headless Chrome.
# Usage: python3 -I tools/covers.py NAME...   (run from the repo root; writes img/covers/NAME.webp)
# Each cover is an HTML snippet below; screenshots in img/ are embedded as file:// URLs.
import os, subprocess, sys, tempfile
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
W, H = 1200, 750

CSS = '''*{box-sizing:border-box;margin:0;padding:0}
html,body{width:1200px;height:750px;overflow:hidden}
body{font-family:Inter,"Segoe UI",system-ui,sans-serif;color:#e6edf6;position:relative;
 background:radial-gradient(900px 600px at var(--gx,75%) var(--gy,20%), var(--glow), transparent 70%),
            radial-gradient(700px 500px at 0% 100%, rgba(129,140,248,.10), transparent 70%), #0a0f1a}
body::before{content:"";position:absolute;inset:0;
 background-image:linear-gradient(rgba(148,163,184,.06) 1px,transparent 1px),linear-gradient(90deg,rgba(148,163,184,.06) 1px,transparent 1px);
 background-size:40px 40px;mask-image:radial-gradient(circle at 50% 50%,#000 40%,transparent 85%)}
.mono{font-family:"JetBrains Mono","Fira Code",ui-monospace,monospace}
.win{position:absolute;border-radius:14px;overflow:hidden;background:#0f1522;border:1px solid rgba(148,163,184,.22);
 box-shadow:0 40px 80px -20px rgba(0,0,0,.7)}
.bar{height:34px;display:flex;align-items:center;gap:7px;padding:0 14px;background:#141b2b;border-bottom:1px solid rgba(148,163,184,.14)}
.bar i{width:11px;height:11px;border-radius:50%;background:#f87171}.bar i:nth-child(2){background:#fbbf24}.bar i:nth-child(3){background:#34d399}
.bar span{margin-left:10px;font:500 13px ui-monospace,monospace;color:#8090a8}
.url{margin-left:14px;flex:1;height:22px;border-radius:6px;background:#0b1120;color:#9fb0c8;font:500 12.5px ui-monospace,monospace;display:flex;align-items:center;padding:0 10px}
.win img{display:block;width:100%}
.chip{position:absolute;padding:12px 16px;border-radius:12px;background:rgba(10,15,26,.9);border:1px solid rgba(148,163,184,.25);
 box-shadow:0 20px 40px -12px rgba(0,0,0,.6);font-size:14px;color:#cbd5e1}
.chip b{color:var(--accent)}
.tag{position:absolute;left:44px;top:38px;font:600 13px ui-monospace,monospace;letter-spacing:.12em;text-transform:uppercase;color:var(--accent)}'''

def img(n):
    return 'file://' + os.path.join(ROOT, 'img', n)

def layers(rows, col):
    return ''.join(f'<div style="padding:13px 16px;border-radius:11px;border:1px solid {col}55;background:{col}12;margin-bottom:11px">'
                   f'<div class="mono" style="color:{col};font-weight:700;font-size:15px">{a}</div>'
                   f'<div style="color:#9fb0c8;font-size:13px;margin-top:3px">{b}</div></div>' for a, b in rows)

COVERS = {
    'eclass-desktop': ('#34d399', 'rgba(52,211,153,.14)', f'''
<div class="tag">e-class desktop · C++ · Qt 6</div>
<div class="win" style="left:44px;top:96px;width:720px"><div class="bar"><i></i><i></i><i></i><span>E-Class — Tableau de bord professeur</span></div>
<img src="{img('eclass-desktop.webp')}"></div>
<div style="position:absolute;right:40px;top:110px;width:350px">
<div class="mono" style="color:#64748b;font-size:12.5px;margin-bottom:10px">adapted MVC</div>
{layers([('View · Qt Widgets + QSS', 'professor and student dashboards'), ('Model · C++ classes', 'Classe, Devoir, Document… keep only IDs'), ('Db · one controller', 'all SQL in one class; swap SQLite in one place')], '#34d399')}
</div>
<div class="chip mono" style="left:44px;bottom:44px"><b>lazy loading</b> by ID · <b>WA_DeleteOnClose</b> on every window</div>'''),
    'eclass-web': ('#818cf8', 'rgba(129,140,248,.16)', f'''
<div class="tag">e-class web · PHP · MySQL</div>
<div class="win" style="left:44px;top:96px;width:740px"><div class="bar"><i></i><i></i><i></i><div class="url">localhost/e-class-web</div></div>
<img src="{img('eclass-web.webp')}"></div>
<div style="position:absolute;right:40px;top:110px;width:340px">
<div class="mono" style="color:#64748b;font-size:12.5px;margin-bottom:10px">MySQL schema</div>
{layers([('users', 'professors and students, by role'), ('classes ⟷ classe_etudiants', 'junction table, many-to-many'), ('documents · devoirs · annonces · questions · demandes', 'foreign keys to classes')], '#818cf8')}
</div>
<div class="chip mono" style="left:44px;bottom:44px"><b>native PHP</b> sessions · CRUD scripts · no framework</div>'''),
}

def render(name):
    accent, glow, body = COVERS[name]
    page = f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body style="--accent:{accent};--glow:{glow}">{body}</body></html>'
    with tempfile.TemporaryDirectory() as d:
        hp, png = os.path.join(d, 'c.html'), os.path.join(d, 'c.png')
        open(hp, 'w').write(page)
        subprocess.run(['google-chrome', '--headless=new', '--disable-gpu', '--no-sandbox', '--hide-scrollbars',
                        '--allow-file-access-from-files', f'--window-size={W},{H}', '--virtual-time-budget=2000',
                        f'--screenshot={png}', 'file://' + hp], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        out = os.path.join(ROOT, 'img', 'covers', name + '.webp')
        Image.open(png).convert('RGB').save(out, 'WEBP', quality=82, method=6)
        print('wrote', out)

for n in sys.argv[1:] or COVERS:
    render(n)
