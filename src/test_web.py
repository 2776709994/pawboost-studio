import http.server, socketserver, threading, os, functools
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEB = os.path.join(ROOT, 'web')
ASSETS = os.path.join(ROOT, 'assets')
os.makedirs(ASSETS, exist_ok=True)

Handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=WEB)
class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=WEB, **kw)
    def log_message(self, *a):
        pass

httpd = socketserver.TCPServer(('127.0.0.1', 0), Quiet)
port = httpd.server_address[1]
t = threading.Thread(target=httpd.serve_forever, daemon=True)
t.start()
base = f'http://127.0.0.1:{port}/'

with sync_playwright() as p:
    browser = p.chromium.launch(channel='chrome', headless=True)
    page = browser.new_page(viewport={'width': 1360, 'height': 900}, device_scale_factor=1.5)
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(base, wait_until='networkidle')

    # Coach initial
    assert page.locator('#expSpeed').inner_text() not in ('–', '')
    sp0 = page.locator('#slowProb').inner_text()
    page.screenshot(path=os.path.join(ASSETS, 'web_coach.png'), full_page=True)

    # Preset switch and apply top edits
    page.get_by_role('button', name='Biscuit (Dog)').click()
    s_bis = page.locator('#slowProb').inner_text()
    page.click('#applyBestBtn')
    s_after = page.locator('#slowProb').inner_text()
    print('Biscuit slowProb before/after edits:', s_bis, '->', s_after)

    # Supporter flow
    page.click('#toSupporterBtn')
    assert page.locator('#tab-supporter').is_visible()
    page.click('.chip[data-amt="25"]')
    pool_before = float(page.locator('#poolLeft').inner_text())
    page.click('#donateBtn')
    pool_after = float(page.locator('#poolLeft').inner_text())
    assert pool_before - pool_after == 25, (pool_before, pool_after)
    # immediate second click should hit cooldown
    page.click('#donateBtn')
    cd = page.locator('#cooldownMsg').inner_text()
    assert 'Rate-limit' in cd, cd
    # honeypot check (after bypassing cooldown by JS reset of lastGiftAt? just test honeypot on fresh state via evaluate is internal; set input value)
    page.fill('#website_url', 'http://bot.example')
    # cooldown fires before honeypot in handler order? check handler: honeypot is first -> good
    page.click('#donateBtn')
    cd2 = page.locator('#cooldownMsg').inner_text()
    assert 'Honeypot' in cd2, cd2
    page.fill('#website_url', '')
    page.screenshot(path=os.path.join(ASSETS, 'web_supporter.png'), full_page=True)
    print('Supporter pool:', pool_before, '->', pool_after, '| cooldown & honeypot verified')

    # Cost tab
    page.click('.tab[data-tab="cost"]')
    page.click('#mauPills .chip[data-mau="1000000"]')
    txt = page.locator('#costTableWrap').inner_text()
    assert '$0.00' in txt
    page.screenshot(path=os.path.join(ASSETS, 'web_cost.png'), full_page=True)

    # Mobile 360px check
    mp = browser.new_page(viewport={'width': 360, 'height': 780}, device_scale_factor=2)
    mp.goto(base, wait_until='networkidle')
    overflow = mp.evaluate('document.documentElement.scrollWidth > window.innerWidth')
    print('Mobile 360px horizontal overflow:', overflow)
    assert not overflow, 'Mobile horizontal overflow detected'
    mp.screenshot(path=os.path.join(ASSETS, 'web_mobile.png'), full_page=False)

    # Cover slide HTML
    cover_html = """<!DOCTYPE html><html><body style="margin:0;font-family:Segoe UI,Arial,sans-serif;background:linear-gradient(135deg,#1e2f29 0%,#24553f 100%);color:#fff;width:1280px;height:640px;display:flex;flex-direction:column;justify-content:center;padding:64px 80px;box-sizing:border-box;">
      <div style="font-size:22px;color:#7ee2b8;font-weight:700;letter-spacing:2px;">PETFINDER.MY · AI FUR GOOD · BUDGET DEPLOYMENT</div>
      <div style="font-size:76px;font-weight:800;margin:14px 0 8px;letter-spacing:-2px;">PawBoost Studio</div>
      <div style="font-size:30px;color:#e6f3ec;font-weight:500;max-width:1000px;">Adoption Listing Coach &amp; Budget-Capped Matching Widget that runs 100% in the browser</div>
      <div style="display:flex;gap:24px;margin-top:42px;">
        <div style="background:rgba(255,255,255,0.1);border:1px solid rgba(255,255,255,0.2);border-radius:16px;padding:20px 26px;min-width:210px;"><div style="font-size:36px;font-weight:800;color:#7ee2b8;">$0.00</div><div style="font-size:18px;color:#dcebe2;">Inference cost / 1,000 users</div></div>
        <div style="background:rgba(255,255,255,0.1);border:1px solid rgba(255,255,255,0.2);border-radius:16px;padding:20px 26px;min-width:210px;"><div style="font-size:36px;font-weight:800;color:#7ee2b8;">140 trees</div><div style="font-size:18px;color:#dcebe2;">GBDT JSON, 0.12 MB</div></div>
        <div style="background:rgba(255,255,255,0.1);border:1px solid rgba(255,255,255,0.2);border-radius:16px;padding:20px 26px;min-width:210px;"><div style="font-size:36px;font-weight:800;color:#7ee2b8;">RM 0 cap</div><div style="font-size:18px;color:#dcebe2;">Hard-stop match pool</div></div>
      </div>
    </body></html>"""
    cp = browser.new_page(viewport={'width': 1280, 'height': 640})
    cp.set_content(cover_html)
    cp.screenshot(path=os.path.join(ASSETS, 'cover.png'))
    browser.close()
    httpd.shutdown()
    print('JS page errors:', errors)
    assert not errors
    print('ALL WEB TESTS PASSED')
