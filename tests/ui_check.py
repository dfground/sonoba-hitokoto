"""画面の確認。実行: python3 tests/ui_check.py [画像の保存先]
エラーがないこと、見切れないこと、全問を解けること、時間切れ、記録が守られることを見る。"""
import functools, http.server, json, os, subprocess, sys, threading
from playwright.sync_api import sync_playwright

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../app/src/main/assets")
OUT = sys.argv[1] if len(sys.argv) > 1 else None
KEY = "sonoba.log.v1"
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(H, directory=ROOT))
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f"http://127.0.0.1:{srv.server_port}/index.html"
Q = json.loads(subprocess.check_output(["node", "-e", "console.log(JSON.stringify(require('./questions.js').QUESTIONS))"], cwd=ROOT))

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=os.environ.get("CHROME", "/usr/bin/google-chrome"), args=["--no-sandbox"])
    for name, w, h in [("phone", 360, 740), ("large", 412, 915), ("landscape", 800, 360)]:
        ctx = b.new_context(viewport={"width": w, "height": h}, has_touch=True); pg = ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" and "favicon" not in m.location.get("url", "") else None)
        pg.clock.install()
        def look(tag):
            over = pg.evaluate("""() => [...document.querySelectorAll('main *')].filter(e => { if (!e.getClientRects().length) return false; const r = e.getBoundingClientRect(), s = e.closest('svg');
                if (s && e !== s) { const t = s.getBoundingClientRect(); return e.tagName === 'text' && (r.left < t.left - 1 || r.right > t.right + 1 || r.bottom > t.bottom + 2 || r.top < t.top - 2); }
                return r.right > innerWidth + 1 || r.left < -1 || (e.matches('button') && e.scrollWidth > e.clientWidth + 1); }).map(e => e.outerHTML.slice(0, 120))""")
            assert not over, (name, tag, over)
            if OUT: pg.screenshot(path=f"{OUT}/{name}_{tag}.png", full_page=True)
        saved = lambda: pg.evaluate(f"localStorage.getItem('{KEY}')")
        cur = lambda: next(q for q in Q if q["title"] == pg.inner_text("#ttl"))
        def solve(right=True, shots=False):
            q = cur(); i = q["id"]
            if shots: look(i + "_0ready")
            pg.click("#begin"); assert pg.is_disabled("#answer")
            if q["kind"] == "spot":
                hit = [(s, l) for s, x in enumerate(q["slides"]) for l, t in enumerate(x.get("lines", [])) if (len(t) > 2) == right]
                s, l = hit[0]
                for k in range(4):
                    if k == s: pg.click(f'[data-l="{l}"]'); assert pg.locator(".ln.on").count() == 1
                    if shots: look(f"{i}_{k + 1}")
                    if k < 3: pg.click('[data-go="1"]')
                pg.click('[data-go="-1"]'); assert pg.inner_text("#nav span") == "3 / 4"
            else:
                for k, c in enumerate(q["claims"]): pg.click(f'[data-c="{k}"][data-v="{str(c[1] == right).lower()}"]')
                assert pg.evaluate("document.querySelector('#clock').getBoundingClientRect().top >= 0")  # 下へ送っても時計が見える
                if shots: look(i + "_1")
            pg.click("#answer"); assert pg.inner_text("#res h1") == ("正解" if right else "不正解"), i
            assert pg.is_hidden("#sayBox"); pg.click("#reveal"); assert pg.inner_text("#sayBox") == q["say"]
            if shots: look(f"{i}_9{'ok' if right else 'ng'}")
            pg.click("#next"); return i
        pg.goto(URL); look("home"); assert saved() is None
        # 全6問が2回で一巡する
        seen = []
        pg.click("#start"); seen += [solve(True, True) for _ in range(3)]
        assert pg.is_visible("#home") and "今日は3問" in pg.inner_text("#start")
        pg.click("#start"); seen += [solve(False, True) for _ in range(3)]; assert sorted(seen) == sorted(q["id"] for q in Q)
        pg.reload(); look("home_done"); text = saved(); assert len(json.loads(text)["log"]) == 6
        # 時間切れ: 答えていなければ時間切れ、選んであれば採点する
        for pick in (False, True):
            pg.click("#start"); q = cur(); pg.click("#begin")
            if q["kind"] == "spot" and pick: pg.click('[data-l="0"]')
            pg.clock.run_for(5300); assert pg.inner_text("#clock") in ("85秒", "25秒"), pg.inner_text("#clock")
            pg.clock.run_for(86000); assert pg.is_visible("#res")
            assert pg.inner_text("#res h1") == ("不正解" if q["kind"] == "spot" and pick else "時間切れ")
            assert pg.evaluate("appBack()") is True and pg.is_visible("#home")
        # 途中でやめると記録しない。やめた後に時計が残らない
        was = saved(); pg.click("#start"); pg.click("#begin"); pg.click("#quit"); pg.clock.run_for(100000)
        assert pg.is_visible("#home") and saved() == was; assert pg.evaluate("appBack()") is False
        # 書き出しと取り込み
        pg.click("#goData"); pg.click("#copy"); text = pg.input_value("#io"); assert text == was; look("data")
        for bad in ("こわれた", "{}", '{"v":1,"log":[{"id":1}]}'):
            pg.fill("#io", bad); pg.click("#take"); assert "読み取れません" in pg.inner_text("#ioMsg") and saved() == was
        pg.fill("#io", text); pg.click("#take"); assert "0件" in pg.inner_text("#ioMsg") and saved() == was
        pg.evaluate("localStorage.clear()"); pg.reload(); pg.click("#goData"); pg.fill("#io", text); pg.click("#take")
        assert "8件" in pg.inner_text("#ioMsg") and saved() == text
        # 読めない記録は、遊んでも上書きしない。取り込むと元データを別に残して再開する
        broken = text[:-4]; pg.evaluate("([k,v]) => localStorage.setItem(k,v)", [KEY, broken]); pg.reload(); assert pg.is_visible("#homeWarn"); look("broken")
        pg.click("#start"); solve(); assert saved() == broken; pg.evaluate("appBack()")
        pg.click("#goData"); pg.click("#copy"); assert pg.input_value("#io") == broken
        pg.fill("#io", text); pg.click("#take"); assert len(json.loads(saved())["log"]) == 9
        assert pg.evaluate("localStorage.getItem('sonoba.log.broken')") == broken
        assert not errs, (name, errs); print(name, "OK"); ctx.close()
    b.close()
