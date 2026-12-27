"""Plays the whole game in a real browser and fails if any step breaks.

    pip install playwright && playwright install chromium
    python tests/playthrough.py            # solve the case (about a minute)
    python tests/playthrough.py --video    # watch the opening film to the end, four times as fast (needs Chrome)
    python tests/playthrough.py --film     # the drawn film that plays when the video cannot, with voices
    python tests/playthrough.py --replay   # watch the true ending to the end, three times as fast
    python tests/playthrough.py --false    # the same for the false ending after the second act
    python tests/playthrough.py --bar      # pause, jump and drag in the film and both endings

The six do not depend on each other, so they can run at the same time.
"""
import pathlib, sys
from playwright.sync_api import sync_playwright

URL = (pathlib.Path(__file__).parent.parent / "index.html").resolve().as_uri()
HOLMES = "document.querySelector('[data-a=hol]').getAttribute('transform')"


# three times normal speed, for the two long scenes: timers and animation frames together
FAST = """const st=setTimeout;window.setTimeout=(f,t,...a)=>st(f,(t||0)/3,...a);const rf=requestAnimationFrame;window.requestAnimationFrame=f=>rf(t=>f(t*3))"""


def solve(pg):
    def see(i):
        pg.locator(f"[data-hs={i}] .lab").dispatch_event("click")
        pg.wait_for_selector("#dlg[open]", timeout=9000)

    close = lambda: pg.click("#dx")
    text = lambda s: pg.inner_text(s)
    has = lambda e: pg.evaluate("e=>S.ev.includes(e)", e)

    def room(name, wait):
        pg.click(f"[data-tab={name}]"); pg.wait_for_selector(wait, timeout=9000)

    def meet(who):
        pg.locator(f"[data-a={who}]").dispatch_event("click"); pg.wait_for_selector("#dlg[open]", timeout=9000)

    def talked():
        """Skip the conversation, if there is one."""
        if pg.query_selector("#db.talking"): pg.click(".dia:not([hidden]) .sk")

    def ask(who, *put):
        meet(who); talked()
        for line, ev in put: pg.click(f'[data-st="{line}"]'); pg.click(f"[data-ev={ev}]"); talked()
        close()

    def theory(name, *strike):
        pg.click(f"[data-th={name}]")
        for s in strike: pg.click(f"[data-stk={s}]")
        pg.click("#weigh")

    def accuse(**answers):
        for k, v in answers.items(): pg.select_option("#c-" + k, v)
        pg.click("#judge")

    # four-way walking
    pg.wait_for_timeout(2500)
    for key in ("ArrowRight", "ArrowUp", "ArrowLeft", "ArrowDown"):
        before = pg.evaluate(HOLMES)
        pg.keyboard.down(key); pg.wait_for_timeout(350); pg.keyboard.up(key)
        assert pg.evaluate(HOLMES) != before, f"{key} did not move Holmes"

    # act one: the clock cannot be tested until Quill has said how
    pg.click("[data-tab=claim]"); assert "Not yet" in text("#view")
    room("hall", "[data-hs=coat]"); meet("les"); assert "telegram" in text("#db") and "Not a word more" not in text("#db"), "the talk is listed in full"
    pg.click(".nx"); pg.click(".nx"); assert "Not a word more" in text("#db"); talked(); close()
    room("study", "[data-hs=clock]"); see("clock"); talked(); assert not pg.query_selector("#cup"), "the clock can be tested too soon"; close()
    room("ask", "#names"); ask("cla"); ask("qui", (3, "told"))
    assert not has("slip") and pg.evaluate("S.miss") == 0, "the slip came out too soon"
    room("study", "[data-hs=clock]"); see("clock"); pg.click("#cup"); pg.click("#cbk")
    pg.evaluate("()=>{const e=document.querySelector('#mh');e.value=60;e.dispatchEvent(new Event('input',{bubbles:true}))}")
    pg.wait_for_selector("#cn", timeout=20000); pg.fill("#cn", "11"); pg.click("#cng"); pg.click("#tobook")
    theory("fall", "B"); assert "counted eleven" in text("#bm")
    theory("back", "A"); assert "left it standing" in text("#bm")
    pg.click("[data-stk=D]"); pg.click("#weigh"); talked()
    assert pg.evaluate("S.act") == 2
    print("act one done")

    # act two
    room("study", "[data-hs=desk]"); see("desk"); close(); see("wall"); close(); see("win"); close()
    see("candle"); pg.select_option("#ch", "10"); pg.select_option("#cmn", "30"); pg.click("#cgo"); close()
    see("fire")
    centre = lambda sel: pg.evaluate("s=>{const q=document.querySelector(s).getBoundingClientRect();return [q.x+q.width/2,q.y+q.height/2]}", sel)
    def drag(piece, slot):
        a, b = centre(f'[data-fr="{piece}"]'), centre(f'[data-sl="{slot}"]')
        pg.mouse.move(*a); pg.mouse.down(); pg.mouse.move(*b, steps=8); pg.mouse.up()
    drag(0, 0); assert pg.evaluate("S.frag[0]"), "dragging a scrap home did not place it"
    drag(1, 5); assert "do not meet" in text("#dm")
    for i in range(1, 10):
        pg.locator(f'[data-fr="{i}"]').dispatch_event("click"); pg.locator(f'[data-sl="{i}"]').dispatch_event("click")
    for i, word in enumerate(("mounting", "confess", "hand")): pg.select_option(f'[data-g="{i}"]', word)
    pg.click("#rd"); assert "1 of the three" in text("#dm")
    pg.select_option('[data-g="0"]', "missing"); pg.click("#rd"); assert has("letter")
    close(); see("safe")
    for i, digit in enumerate((7, 4, 1, 2)):
        for _ in range(digit): pg.click(f'[data-d="{i}"][data-n="1"]')
    pg.click("#turn"); close()
    room("hall", "[data-hs=coat]")
    for i in ("coat", "him", "book", "pc"): see(i); close()
    room("ask", "#names"); see("her"); close()
    ask("hob", (4, "coat")); ask("jul", (1, "iou")); ask("cla", (2, "ledger"), (1, "pc")); assert not has("silence")
    ask("lei", (0, "pc"), (1, "book"), (3, "mud"))
    pg.click("[data-tab=claim]"); accuse(t="c", e="candle", k="jul", m="ledger", l="book"); assert "1 of your five" in text("#cm")
    accuse(k="lei"); pg.wait_for_selector("#pass"); pg.click("#pass"); pg.wait_for_selector("#names", timeout=9000)
    assert pg.evaluate("S.act") == 3 and not pg.query_selector("[data-a=lei]"), "Leighton is still in the drawing room"
    print("act two done")

    # act three
    pg.click("[data-tab=claim]"); assert "Not again" in text("#view")
    room("ask", "#names"); ask("cla", (1, "pc")); assert has("silence")
    ask("qui", (3, "told"), (2, "pym")); assert has("slip")
    room("study", "[data-hs=clock]"); see("clock"); pg.click('[data-wax="1"]'); assert has("wax"); close()
    see("safe"); pg.click("#under"); assert has("notes"); close()
    see("wall")
    for i in (1, 2, 3): pg.click(f'[data-sv="{i}"]')
    pg.click("#svg"); assert "Not all" in text("#dm")
    pg.click('[data-sv="4"]'); pg.click("#svg"); assert has("graver"); close()
    room("hall", "[data-hs=crates]"); see("crates"); close(); see("pc"); assert "the church" in text("#db"); talked(); close()
    pg.click("[data-tab=notes]"); theory("back", "A", "D", "C", "X"); assert "gone deaf" in text("#bm")
    theory("mute", "H"); talked()
    pg.click("[data-tab=claim]"); accuse(t3="b", e3="silence", k3="qui", n3="notes", h3="slip", m3="letter"); assert "1 of your six" in text("#cm")
    accuse(m3="graver"); pg.wait_for_selector("#end"); assert not pg.query_selector("#back")
    assert "10 of 10 answers" not in text("#end") and "9 of 10 answers" in text("#end"), text("#end")


def give_up(pg):
    """The button that shows the ending unsolved, and the way back."""
    pg.click("[data-tab=study]"); pg.click("#give"); assert pg.evaluate("S.end") is False, "one press gave the ending away"
    pg.click("#give"); pg.wait_for_selector("#end"); pg.click("#back"); pg.wait_for_selector("[data-hs=clock]")
    assert pg.evaluate("[S.end,S.act].join()") == "false,1"


def bar(pg):
    """The bar under the film and the endings."""
    at = lambda: pg.evaluate("player.at()")
    def drag(s): pg.evaluate("s=>{const r=document.querySelector('#view .reel input')||document.querySelector('#fbar input');r.value=s;for(const e of ['input','change'])r.dispatchEvent(new Event(e,{bubbles:true}))}", s)
    def lands(s, early=16):
        pg.wait_for_function("!reel?.fast", timeout=20000); t = at(); assert s - early <= t <= s + 3, (s, t)
    def still():
        pg.wait_for_timeout(300); a = at(); pg.wait_for_timeout(900); assert at() == a, "it did not pause"

    pg.click("#start"); pg.wait_for_function("player?.at()>1", timeout=20000)
    pg.keyboard.press("Space"); still(); pg.click("#cine .rl-f"); assert 10 < at() < 14; drag(60); lands(60, 1); pg.click("#cine .rl-b"); lands(50, 1)
    pg.click("#cine .rl-p"); pg.wait_for_timeout(900); assert at() > 50.3, "it did not go on"
    pg.click("#skip"); pg.wait_for_selector("[data-a=les]"); assert pg.evaluate("player") is None; print("film bar ok")

    pg.evaluate("S.act=1;S.gave=S.end=true;go('claim')")  # the ending on request: Leighton's part, then Quill's
    pg.wait_for_function("speaking==='lei'", timeout=20000); pg.click("#view .rl-p"); still(); assert pg.evaluate("tape.paused&&held")
    pg.click("#view .rl-p"); pg.wait_for_timeout(700); assert not pg.evaluate("tape.paused"), "the voice did not go on"
    drag(110); lands(110); drag(40); lands(40); drag(150); pg.wait_for_function("player.len()>300", timeout=30000); print("false ending bar ok")
    for s in (380, 200, 100, 300, 20): drag(s); lands(s)
    b = at(); pg.click("#view .rl-f"); pg.wait_for_function("!reel.fast"); assert at() > b + 3; pg.wait_for_function("speaking", timeout=15000)
    pg.click("#view .rl-p"); drag(240); lands(240); assert not pg.evaluate("held")
    pg.click("#view .rl-p"); pg.click("#back"); pg.wait_for_selector("[data-hs=clock]"); a = pg.evaluate("lastT"); pg.wait_for_timeout(400)
    assert pg.evaluate("lastT") > a and pg.evaluate("sound&&!held&&!reel"), "leaving while paused froze the game"
    pg.evaluate("S.act=3;S.end=true;go('claim')"); drag(391); pg.wait_for_function("document.querySelector('#cap').textContent==='The end'", timeout=30000)
    pg.wait_for_function("reel.over"); pg.click("#view .rl-p"); pg.wait_for_function("!reel.over&&player.at()<5"); print("true ending bar ok")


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
    if {"--replay", "--false"} & set(sys.argv): pg.add_init_script(FAST)
    if "--film" in sys.argv: pg.add_init_script("HTMLMediaElement.prototype.play=()=>Promise.reject(new DOMException('no','NotSupportedError'))")
    pg.goto(URL, wait_until="domcontentloaded"); assert not errors, errors
    if "--film" in sys.argv:
        pg.click("#start"); pg.wait_for_selector(".cabw.h1.w1", timeout=120000); print("both are in the cab")
        pg.wait_for_selector("#nav button", state="visible", timeout=150000)
        heard = pg.evaluate("heard"); print(f"film ok, {len(heard)} sentences spoken by", sorted({(v, n) for v, n, _ in heard}))
    elif "--bar" in sys.argv: bar(pg)
    elif "--video" in sys.argv:
        pg.click("#start"); pg.wait_for_function("document.querySelector('#cin video')?.currentTime>1", timeout=20000)
        assert pg.evaluate("document.querySelector('#cin video').duration") > 100
        pg.evaluate("document.querySelector('#cin video').playbackRate=4")
        pg.wait_for_selector("[data-a=les]", timeout=60000); print("video ok")
    elif "--replay" in sys.argv:
        pg.evaluate("voices=false;S.act=3;S.end=true;go('claim')")
        pg.wait_for_function("document.querySelector('#cap')?.textContent==='The end'", timeout=200000); print("replay ok")
    elif "--false" in sys.argv:
        pg.evaluate("voices=false;S.act=2;S.mid=true;go('claim')")
        pg.wait_for_function("S.act===3&&S.scr==='ask'", timeout=120000); print("false ending ok")
    else:
        pg.evaluate("voices=false"); pg.click("#start"); pg.wait_for_timeout(500); pg.keyboard.press("Escape")
        give_up(pg); pg.click("[data-tab=hall]"); print("ending on request ok")
        solve(pg); print("case solved")
        pg.set_viewport_size({"width": 375, "height": 760}); pg.reload()
        pg.click("#start"); pg.keyboard.press("Escape")
        for tab in ("study", "hall", "ask", "notes", "claim"):
            pg.click(f"[data-tab={tab}]"); assert pg.evaluate("document.documentElement.scrollWidth") <= 375, tab
        pg.click("[data-tab=study]"); pg.evaluate("show('fire')"); assert pg.evaluate("document.querySelector('#dlg').scrollWidth<=document.querySelector('#dlg').clientWidth"), "letter too wide"
        print("phone width ok")
    missing = pg.evaluate("[...unread]"); assert not missing, ("no recording for", missing)
    assert not errors, errors
    browser.close()
