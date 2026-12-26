"""Plays the whole game in a real browser and fails if any step breaks.

    pip install playwright && playwright install chromium
    python tests/playthrough.py            # solve the case (about a minute)
    python tests/playthrough.py --film     # watch the opening film to the end, with voices
    python tests/playthrough.py --replay   # watch the closing replay to the end

The three do not depend on each other, so they can run at the same time.
"""
import pathlib, sys
from playwright.sync_api import sync_playwright

URL = (pathlib.Path(__file__).parent.parent / "index.html").resolve().as_uri()
HOLMES = "document.querySelector('[data-a=hol]').getAttribute('transform')"


def solve(pg):
    def see(i):
        pg.locator(f"[data-hs={i}] .lab").dispatch_event("click")
        pg.wait_for_selector("#dlg[open]", timeout=9000)

    close = lambda: pg.click("#dx")

    # four-way walking
    pg.wait_for_timeout(2500)
    for key in ("ArrowRight", "ArrowUp", "ArrowLeft", "ArrowDown"):
        before = pg.evaluate(HOLMES)
        pg.keyboard.down(key); pg.wait_for_timeout(350); pg.keyboard.up(key)
        assert pg.evaluate(HOLMES) != before, f"{key} did not move Holmes"

    # study
    see("desk"); close(); see("wall"); close(); see("win"); close()
    see("candle"); pg.select_option("#ch", "10"); pg.select_option("#cmn", "30"); pg.click("#cgo"); close()
    see("clock")
    pg.evaluate("()=>{const e=document.querySelector('#mh');e.value=60;e.dispatchEvent(new Event('input',{bubbles:true}))}")
    pg.wait_for_selector("#cn", timeout=20000); pg.fill("#cn", "11"); pg.click("#cng"); pg.click('[data-q="1"]'); close()
    see("fire")
    centre = lambda sel: pg.evaluate("s=>{const q=document.querySelector(s).getBoundingClientRect();return [q.x+q.width/2,q.y+q.height/2]}", sel)
    def drag(piece, slot):
        a, b = centre(f'[data-fr="{piece}"]'), centre(f'[data-sl="{slot}"]')
        pg.mouse.move(*a); pg.mouse.down(); pg.mouse.move(*b, steps=8); pg.mouse.up()
    drag(0, 0); assert pg.evaluate("S.frag[0]"), "dragging a scrap home did not place it"
    drag(1, 5); assert "do not meet" in pg.inner_text("#dm")
    for i in range(1, 10):
        pg.locator(f'[data-fr="{i}"]').dispatch_event("click"); pg.locator(f'[data-sl="{i}"]').dispatch_event("click")
    for i, word in enumerate(("mounting", "confess", "hand")): pg.select_option(f'[data-g="{i}"]', word)
    pg.click("#rd"); assert "1 of the three" in pg.inner_text("#dm")
    pg.select_option('[data-g="0"]', "missing"); pg.click("#rd"); assert "letter" in pg.evaluate("S.ev")
    close(); see("safe")
    for i, digit in enumerate((7, 4, 1, 2)):
        for _ in range(digit): pg.click(f'[data-d="{i}"][data-n="1"]')
    pg.click("#turn"); close()

    # hall
    pg.locator("[data-exit=hall]").dispatch_event("click"); pg.wait_for_selector("[data-hs=coat]", timeout=9000)
    for i in ("coat", "him", "book", "pc"): see(i); close()

    # drawing room
    pg.locator("[data-exit=ask]").dispatch_event("click"); pg.wait_for_selector("#names", timeout=9000)
    see("her"); close()
    for who, lies in (("hob", []), ("qui", []), ("jul", [(1, "iou")]), ("cla", [(1, "ledger")]),
                      ("lei", [(0, "pc"), (1, "book"), (2, "clock"), (3, "mud")])):
        pg.locator(f"[data-a={who}]").dispatch_event("click"); pg.wait_for_selector("#dlg[open]", timeout=9000)
        for line, ev in lies: pg.click(f'[data-st="{line}"]'); pg.click(f"[data-ev={ev}]")
        close()

    # accusation: one wrong answer, then the right one
    pg.click("[data-tab=claim]")
    for k, v in dict(t="c", e1="clock", e2="candle", w="y", k="lei", m="letter", l="book").items():
        pg.select_option("#c-" + k, v)
    pg.click("#judge"); assert "1 of your seven" in pg.inner_text("#cm")
    pg.select_option("#c-m", "ledger"); pg.click("#judge"); pg.wait_for_selector("#end")
    assert "6 of 6 lies" in pg.inner_text("#end")


def launch(p):
    try: return p.chromium.launch()
    except Exception: return p.chromium.launch(channel="chrome")  # use the installed Chrome


with sync_playwright() as p:
    browser = launch(p)
    errors = []
    pg = browser.new_page(viewport={"width": 1100, "height": 900})
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.route("**/fonts.g*/**", lambda r: r.abort())  # test offline
    # speak in silence, and keep a list of what was said
    pg.add_init_script("window.heard=[];const sp=speechSynthesis.speak.bind(speechSynthesis);speechSynthesis.speak=u=>{u.volume=0;u.addEventListener('end',()=>heard.push([u.voice.name,u.pitch,u.text]));sp(u)}")
    pg.goto(URL, wait_until="domcontentloaded")
    if "--film" in sys.argv:
        pg.click("#start"); pg.wait_for_selector(".cabw.h1.w1", timeout=120000); print("both are in the cab")
        pg.wait_for_selector("#nav button", state="visible", timeout=150000)
        heard = pg.evaluate("heard"); print(f"film ok, {len(heard)} sentences spoken by", sorted({(v, n) for v, n, _ in heard}))
    elif "--replay" in sys.argv:
        pg.evaluate("voices=false;S.end=true;go('claim')")
        pg.wait_for_function("document.querySelector('#cap')?.textContent.startsWith('He had thought')", timeout=240000); print("replay ok")
    else:
        pg.evaluate("voices=false"); pg.click("#start"); pg.wait_for_timeout(500); pg.keyboard.press("Escape")
        solve(pg); print("case solved")
        pg.set_viewport_size({"width": 375, "height": 760}); pg.reload()
        pg.click("#start"); pg.keyboard.press("Escape")
        for tab in ("study", "hall", "ask", "notes", "claim"):
            pg.click(f"[data-tab={tab}]"); assert pg.evaluate("document.documentElement.scrollWidth") <= 375, tab
        pg.click("[data-tab=study]"); pg.evaluate("show('fire')"); assert pg.evaluate("document.querySelector('#dlg').scrollWidth<=document.querySelector('#dlg').clientWidth"), "letter too wide"
        print("phone width ok")
    assert not errors, errors
    browser.close()
