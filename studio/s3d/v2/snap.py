import sys, threading, http.server, functools, time
from playwright.sync_api import sync_playwright
ROOT="/home/claude/s3d"
h=functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT); h.log_message=lambda *a: None
threading.Thread(target=lambda: http.server.ThreadingHTTPServer(("127.0.0.1",8766),h).serve_forever(), daemon=True).start()
page, js, out = sys.argv[1], sys.argv[2], sys.argv[3]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True, args=["--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
    pg=b.new_page(viewport={"width":1080,"height":1920})
    errs=[]; pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("console", lambda m: errs.append(m.text) if m.type=="error" else None)
    pg.goto(f"http://127.0.0.1:8766/{page}"); pg.wait_for_function("window.READY===true", timeout=120000)
    for i, expr in enumerate(js.split(";;")):
        r=pg.evaluate(expr); print("result", r)
        pg.locator("#gl").screenshot(path=out.replace(".jpg", f"_{i}.jpg"), type="jpeg", quality=88)
    print("errors", errs[:5])
