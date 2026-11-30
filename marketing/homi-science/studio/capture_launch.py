"""Captures RÉELLES de HOMI pour les vidéos de lancement (viewport iPhone 390×790 sous la barre d'état)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import capture_homi as H
OUT = os.path.join(H.OUT, 'LAUNCH'); os.makedirs(OUT, exist_ok=True)
ROUTES = [('welcome', '/welcome', False), ('home', '/', True), ('pregnancy', '/pregnancy', True), ('baby', '/baby', True),
  ('bottle', '/bottle/{cid}', True), ('sleep', '/sleep/{cid}', True), ('feeding', '/feeding', True), ('postpartum', '/postpartum', True),
  ('cycle', '/cycle', True), ('agenda', '/agenda', True), ('missions', '/family/missions', True), ('household', '/household', True),
  ('load', '/family/load', True), ('nights', '/family/nights', True), ('community', '/community', True), ('partner', '/partner', True),
  ('aura', '/ask', True), ('family', '/family', True), ('track', '/track', True)]
with sync_playwright() as p:
    b, pg, cid = H.session(p, 10, 30)
    for name, path, _ in ROUTES:
        try:
            if name == 'welcome':
                pg2 = b.new_context(viewport={'width': 390, 'height': 790}, device_scale_factor=3, locale='fr-FR').new_page()
                pg2.goto(H.B + '/welcome'); pg2.wait_for_timeout(3500); pg2.screenshot(path=f'{OUT}/{name}.png'); continue
            H.go(pg, path.format(cid=cid), 4000)
            if H.has(pg, 'aura-intro-later'): H.tid(pg, 'aura-intro-later').click(); pg.wait_for_timeout(600)
            pg.screenshot(path=f'{OUT}/{name}.png'); print('ok', name, pg.url.replace(H.B, ''))
        except Exception as e: print('ERR', name, str(e)[:120])
    b.close()
