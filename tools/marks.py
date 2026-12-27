"""Write js/marks.js: when each shot of the two endings begins, in milliseconds, for the bar under them.

    python tools/marks.py       # watches both, voices included, at three times the speed: about three minutes

Run it after changing an ending or its recordings. Needs playwright, like the tests.
"""
import json, pathlib, sys
from concurrent.futures import ThreadPoolExecutor
from playwright.sync_api import sync_playwright
R = pathlib.Path(__file__).parents[1]
FAST = """const st=setTimeout;window.setTimeout=(f,t,...a)=>st(f,(t||0)/3,...a);const rf=requestAnimationFrame;window.requestAnimationFrame=f=>rf(t=>f(t*3));
const pl=HTMLMediaElement.prototype.play;HTMLMediaElement.prototype.play=function(){this.playbackRate=3;this.volume=0;return pl.call(this)}"""
def watch(name, call):
    with sync_playwright() as p:
        try: b = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
        except Exception: b = p.chromium.launch(channel='chrome', args=['--autoplay-policy=no-user-gesture-required'])
        pg = b.new_page(); pg.route('**/fonts.g*/**', lambda r: r.abort()); pg.add_init_script(FAST); pg.goto((R / 'index.html').as_uri())
        pg.evaluate("S.act=3;S.end=true;S.gave=false;go('claim')"); pg.evaluate(f"showReel('{name}',()=>{call})")
        pg.wait_for_function('reel?.over', timeout=400000)
        m = pg.evaluate('[...reel.seen,lastT].map(t=>Math.round(t-reel.seen[0]))'); b.close(); return m
with ThreadPoolExecutor() as ex: got = dict(zip(('interlude', 'replay'), ex.map(lambda a: watch(*a), (('interlude', 'interlude(false)'), ('replay', 'replay()')))))
(R / 'js/marks.js').write_text('/* When each shot of the endings begins, in milliseconds, and how long each ending is. Made by tools/marks.py */\nconst MARKS=' + json.dumps(got, separators=(',', ':')).replace('"', '') + ';\n')
print({k: (len(v) - 1, round(v[-1] / 1000)) for k, v in got.items()})
