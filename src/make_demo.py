import os
import subprocess
import threading
import http.server
import socketserver
import wave
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r'D:\money2\PetFinder-AI-Fur-Good')
WEB = ROOT / 'web'
WORK = Path(os.environ.get('TEMP', '/tmp')) / 'pawboost-demo-work'
WORK.mkdir(parents=True, exist_ok=True)
OUT = ROOT / 'PawBoost-Demo.mp4'
FONT_B = r'C:\Windows\Fonts\arialbd.ttf'

SEGMENTS = [
    {
        'kind': 'slide',
        'kicker': 'PETFINDER.MY · AI FUR GOOD · BUDGET DEPLOYMENT',
        'title': 'PawBoost Studio',
        'lead': 'An adoption listing coach and budget-safe matching widget that runs 100% in the browser.',
        'cards': [
            ('Zero backend', 'Pure static HTML, CSS and JavaScript on GitHub Pages'),
            ('On-device GBDT', '140 exported trees run locally in milliseconds'),
            ('Budget safe', 'Hard-stop matching pool with 0% commission'),
        ],
        'cap': 'PawBoost Studio — zero-backend adoption coach and budget-capped matching widget',
        'tts': 'PawBoost Studio is a zero-backend adoption listing coach and donation matching widget built for PetFinder AI Fur Good. It runs one hundred percent in the browser, with no inference servers and no paid model APIs.',
        'weights': [1],
    },
    {
        'kind': 'shots',
        'files': ['coach_start.png', 'coach_after.png', 'coach_drivers.png'],
        'caps': [
            'Shelter Coach: synthetic pet Biscuit scores a 79.0% slow-adoption probability.',
            'Clicking Apply top recommended edits recomputes GBDT trees live and updates the risk estimate.',
            'Transparent top model drivers and explicit correlation-not-causation framing.',
        ],
        'tts': 'In the Shelter Coach, staff can edit a listing or load a synthetic pet profile. Here Biscuit starts with a seventy nine percent slow adoption probability. Each lever delta is computed by re-running the model after changing only that attribute. Applying the recommended edits updates the score immediately. We show global feature drivers and remind users these are statistical associations, not causal guarantees.',
        'weights': [0.30, 0.36, 0.34],
    },
    {
        'kind': 'shots',
        'files': ['sup_start.png', 'sup_gift.png', 'sup_guard.png'],
        'caps': [
            'Supporter view: sandbox gift plus 1:1 match from a pre-funded daily pool (RM 500 cap).',
            'A simulated RM 25 gift draws a RM 25 match, leaving RM 475; receipts are local sandbox records.',
            'Hard budget stop verified: a RM 30 pool cannot overspend; honeypot, cooldown and per-pet caps also active.',
        ],
        'tts': 'For supporters, PawBoost shows a budget capped one to one matching pool. Donors would pay the shelter own payment link, and sponsors pre-fund the pool directly with the charity, so PawBoost never holds funds and takes zero commission. Our demo uses sandbox checkout only. A twenty five ringgit gift draws a twenty five ringgit match. Hard budget stops, a per pet cap, a cooldown timer, and a hidden honeypot field guard the budget.',
        'weights': [0.30, 0.33, 0.37],
    },
    {
        'kind': 'shots',
        'files': ['arch.png', 'metrics.png'],
        'caps': [
            'Architecture: offline Kaggle notebook exports JSON trees; browser app serves pure static files.',
            '5-fold CV MAE drops from 1.041 (mean baseline) to 0.928 (deployed GBDT); slow-tier AUC reaches 0.690.',
        ],
        'tts': 'The model is trained offline on fourteen thousand nine hundred ninety three starter listings. In five fold cross validation, speed mean absolute error falls from one point zero four to zero point nine three, and slow adoption A U C reaches zero point six nine.',
        'weights': [0.42, 0.58],
    },
    {
        'kind': 'neg_slide',
        'cap': 'Honest negative result: Pawpularity 12 composition tags fail to beat the mean baseline, so we do not use them.',
        'tts': 'Crucially, we also tested Pawpularity twelve composition tags and found they cannot beat predicting the mean. So we document that negative result instead of selling a fake photo appeal score.',
        'weights': [1],
    },
    {
        'kind': 'shots',
        'files': ['cost_tab.png'],
        'caps': ['Cost per 1,000 users is $0.00 on free static tiers; paid CDN stress cost is about $0.017 per 1k fresh downloads.'],
        'tts': 'Because inference runs on the visitor device and files are static, cost per thousand users is zero dollars on free static tiers. The cost tab measures our actual build payload and computes bandwidth stress tests up to a million users.',
        'weights': [1],
    },
    {
        'kind': 'slide',
        'kicker': 'OPEN SOURCE · APACHE-2.0 · KAGGLE WRITEUP',
        'title': 'Try PawBoost Studio',
        'lead': 'Explore the live static demo, model notebook, and repository.',
        'cards': [
            ('Live demo', 'https://2776709994.github.io/pawboost-studio/'),
            ('Source code', 'https://github.com/2776709994/pawboost-studio'),
            ('Reproducible notebook', 'Runs end-to-end on Kaggle CPU with starter CSVs'),
        ],
        'cap': 'Live on GitHub Pages · Apache 2.0 open source · Sandbox checkout, no real charges',
        'tts': 'PawBoost is open source under Apache 2.0. Try the live demo and public notebook at the links shown.',
        'weights': [1],
    },
]

SLIDE_CSS = """
*{box-sizing:border-box}body{margin:0;width:1280px;height:720px;padding:44px 70px 120px;background:radial-gradient(circle at 80% 15%,#d8efe3,#f7f5ee 55%);color:#182622;font-family:Segoe UI,Arial,sans-serif}
.k{font:bold 17px Consolas,monospace;letter-spacing:2.5px;color:#237a5b;margin-bottom:16px}
h1{font:900 66px Georgia,serif;margin:0 0 14px;letter-spacing:-2px}
h2{font:900 38px Georgia,serif;margin:0 0 18px;letter-spacing:-1px}
.lead{font-size:28px;color:#2b4c3e;margin:0 0 28px}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:20px}
.c{background:#fffefa;border:1px solid #bfd4c7;border-radius:16px;padding:22px}
.c b{display:block;font-size:23px;color:#237a5b;margin-bottom:10px}
.c span{font-size:20px;line-height:1.4;color:#263b32}
code{font-family:Consolas,monospace;background:#e8f0eb;padding:2px 6px;border-radius:4px;font-size:18px}
"""

def compose_caption(shot_path, out_path, caption):
    shot = Image.open(shot_path).convert('RGB')
    canvas = Image.new('RGB', (1280, 720), (22, 47, 37))
    ratio = min(1230 / shot.width, 590 / shot.height, 1.6)
    nw, nh = int(shot.width * ratio), int(shot.height * ratio)
    canvas.paste(shot.resize((nw, nh), Image.LANCZOS), ((1280 - nw) // 2, max(0, (596 - nh) // 2)))
    d = ImageDraw.Draw(canvas)
    d.rectangle((0, 596, 1280, 600), fill=(47, 158, 119))
    font = ImageFont.truetype(FONT_B, 25)
    words = caption.split()
    lines, cur = [], ''
    for w in words:
        if len(cur) + len(w) + 1 > 76:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + ' ' + w).strip()
    if cur:
        lines.append(cur)
    y = 616 if len(lines) > 1 else 640
    for ln in lines[:2]:
        tw = d.textlength(ln, font=font)
        d.text(((1280 - tw) / 2, y), ln, font=font, fill=(242, 248, 244))
        y += 36
    canvas.save(out_path)

def render_visuals():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *a, **kw):
            super().__init__(*a, directory=str(WEB), **kw)
        def log_message(self, *a):
            pass
    httpd = socketserver.TCPServer(('127.0.0.1', 0), Quiet)
    port = httpd.server_address[1]
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    base = f'http://127.0.0.1:{port}/'

    with sync_playwright() as pw:
        b = pw.chromium.launch(channel='chrome')
        for i, s in enumerate(SEGMENTS):
            if s['kind'] == 'slide':
                cards = ''.join(f'<div class="c"><b>{a}</b><span>{c}</span></div>' for a, c in s['cards'])
                html = f'<!doctype html><meta charset="utf-8"><style>{SLIDE_CSS}</style><body><div class="k">{s["kicker"]}</div><h1>{s["title"]}</h1><p class="lead">{s["lead"]}</p><div class="grid">{cards}</div></body>'
                hp = WORK / f'slide_{i}.html'
                hp.write_text(html, encoding='utf-8')
                p = b.new_page(viewport={'width': 1280, 'height': 720})
                p.goto(hp.as_uri())
                raw = WORK / f'raw_{i}.png'
                p.screenshot(path=str(raw))
                compose_caption(raw, WORK / f'final_{i}_0.png', s['cap'])
                p.close()
            elif s['kind'] == 'neg_slide':
                html = f'''<!doctype html><meta charset="utf-8"><style>{SLIDE_CSS}</style><body>
                  <div class="k">DATA SCIENCE &amp; MODELING · HONEST VALIDATION</div>
                  <h2>We rejected a tempting fake signal</h2>
                  <p class="lead">Pawpularity 12 binary composition tags vs Pawpularity (1–100), 5-fold CV:</p>
                  <div class="grid">
                    <div class="c"><b>Dummy mean baseline</b><span>CV MAE = <code>15.427</code></span></div>
                    <div class="c"><b>Ridge / GBDT on 12 tags</b><span>CV MAE = <code>15.423 / 15.443</code>, R² &le; 0</span></div>
                    <div class="c"><b>PawBoost decision</b><span>Never show a photo-appeal score from tags with no predictive signal.</span></div>
                  </div></body>'''
                hp = WORK / f'neg_{i}.html'
                hp.write_text(html, encoding='utf-8')
                p = b.new_page(viewport={'width': 1280, 'height': 720})
                p.goto(hp.as_uri())
                raw = WORK / f'raw_{i}.png'
                p.screenshot(path=str(raw))
                compose_caption(raw, WORK / f'final_{i}_0.png', s['cap'])
                p.close()

        v = b.new_page(viewport={'width': 1280, 'height': 840})
        v.goto(base, wait_until='networkidle')
        v.wait_for_timeout(500)
        v.screenshot(path=str(WORK / 'coach_start.png'))
        v.click('#applyBestBtn')
        v.wait_for_timeout(300)
        v.screenshot(path=str(WORK / 'coach_after.png'))
        v.evaluate('document.querySelector("#driversList").scrollIntoView({block:"center"})')
        v.wait_for_timeout(200)
        v.screenshot(path=str(WORK / 'coach_drivers.png'))

        v.goto(base, wait_until='networkidle')
        v.click('.tab[data-tab="supporter"]')
        v.wait_for_timeout(200)
        v.screenshot(path=str(WORK / 'sup_start.png'))
        v.click('#donateBtn')
        v.wait_for_timeout(200)
        v.screenshot(path=str(WORK / 'sup_gift.png'))

        v.goto(base, wait_until='networkidle')
        v.click('.tab[data-tab="supporter"]')
        v.fill('#poolBudgetInput', '30')
        v.wait_for_timeout(100)
        v.click('#donateBtn')
        v.wait_for_timeout(200)
        v.screenshot(path=str(WORK / 'sup_guard.png'))

        v.click('.tab[data-tab="cost"]')
        v.wait_for_timeout(200)
        v.screenshot(path=str(WORK / 'cost_tab.png'))

        a = b.new_page(viewport={'width': 1400, 'height': 820})
        a.goto((ROOT / 'assets' / 'architecture.png').as_uri())
        a.screenshot(path=str(WORK / 'arch.png'))
        a.goto((ROOT / 'assets' / 'model_performance.png').as_uri())
        a.screenshot(path=str(WORK / 'metrics.png'))
        b.close()
    httpd.shutdown()

    for i, s in enumerate(SEGMENTS):
        for k, fn in enumerate(s.get('files', [])):
            compose_caption(WORK / fn, WORK / f'final_{i}_{k}.png', s['caps'][k])

def tts_all():
    lines = ["Add-Type -AssemblyName System.Speech", "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer", "$s.SelectVoice('Microsoft Zira Desktop')", "$s.Rate = 0", "$s.Volume = 100"]
    for i, s in enumerate(SEGMENTS):
        txt = WORK / f'tts_{i}.txt'
        txt.write_text(s['tts'], encoding='utf-8')
        lines.append(f"$s.SetOutputToWaveFile('{WORK / f'tts_{i}.wav'}')")
        lines.append(f"$s.Speak([System.IO.File]::ReadAllText('{txt}'))")
    lines.append('$s.Dispose()')
    ps1 = WORK / 'tts.ps1'
    ps1.write_text('\n'.join(lines), encoding='utf-8')
    subprocess.run(['powershell.exe', '-NoProfile', '-File', str(ps1)], check=True)

def wav_sec(i):
    with wave.open(str(WORK / f'tts_{i}.wav'), 'rb') as w:
        return w.getnframes() / w.getframerate()

def build_video():
    parts = []
    total = 0.0
    for i, s in enumerate(SEGMENTS):
        d = wav_sec(i) + 0.5
        total += d
        sub_clips = []
        for k, weight in enumerate(s['weights']):
            dt = d * weight
            img = WORK / f'final_{i}_{k}.png'
            sub = WORK / f'sub_{i}_{k}.mp4'
            subprocess.run(['ffmpeg', '-y', '-v', 'error', '-loop', '1', '-framerate', '25', '-i', str(img), '-t', f'{dt:.3f}', '-vf', 'scale=1280:720,format=yuv420p', '-r', '25', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', str(sub)], check=True)
            sub_clips.append(sub)
        clst = WORK / f'c_{i}.txt'
        clst.write_text('\n'.join("file '" + str(p).replace('\\', '/') + "'" for p in sub_clips), encoding='utf-8')
        vpart = WORK / f'v_{i}.mp4'
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', str(clst), '-c', 'copy', str(vpart)], check=True)
        seg = WORK / f'seg_{i}.mp4'
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(vpart), '-i', str(WORK / f'tts_{i}.wav'), '-t', f'{d:.3f}', '-c:v', 'libx264', '-preset', 'fast', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-af', 'apad', str(seg)], check=True)
        parts.append(seg)
        print(f'seg {i} {d:.2f}s built', flush=True)
    print(f'Total planned duration: {total:.2f}s', flush=True)
    assert total < 175, f'Too long: {total}'
    lst = WORK / 'all.txt'
    lst.write_text('\n'.join("file '" + str(p).replace('\\', '/') + "'" for p in parts), encoding='utf-8')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', str(lst), '-c:v', 'libx264', '-preset', 'fast', '-crf', '20', '-pix_fmt', 'yuv420p', '-r', '25', '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-movflags', '+faststart', str(OUT)], check=True)
    info = subprocess.run(['ffmpeg', '-i', str(OUT), '-hide_banner'], capture_output=True, text=True).stderr
    for l in info.splitlines():
        if 'Duration' in l:
            print(l.strip(), flush=True)
    print('WROTE', OUT, OUT.stat().st_size, flush=True)

if __name__ == '__main__':
    render_visuals()
    tts_all()
    build_video()
