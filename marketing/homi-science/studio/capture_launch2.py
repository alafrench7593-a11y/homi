import os, sys
sys.argv = [sys.argv[0], 'NONE']
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import capture_homi as H
OUT = os.path.join(H.OUT, 'LAUNCH')
PP = "s => { const me = s.session.userId; s.tables.user_journeys = s.tables.user_journeys || []; s.tables.user_journeys.push({ id: 'pp-video', user_id: me, type: 'postpartum', status: 'active', started_at: '2026-11-20T00:00:00Z', created_at: '2026-11-20T00:00:00Z' }); }"
with sync_playwright() as p:
    b, pg, cid = H.session(p, 10, 30, PP)
    for name, path in [('diversification', f'/child/{cid}/discoveries'), ('breastfeed', '/track/breastfeed'), ('postpartum', '/postpartum')]:
        H.go(pg, path, 4000); pg.screenshot(path=f'{OUT}/{name}.png'); print(name, pg.url.replace(H.B, ''))
    b.close()
