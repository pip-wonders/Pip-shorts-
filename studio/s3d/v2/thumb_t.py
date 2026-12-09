import sys, threading, http.server, functools, io
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
threading.Thread(target=lambda: http.server.ThreadingHTTPServer(("127.0.0.1",8778),functools.partial(Q, directory="/home/claude/s3d")).serve_forever(), daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True, args=["--use-angle=swiftshader","--enable-unsafe-swiftshader"])
    pg=b.new_page(viewport={"width":1080,"height":1920})
    pg.goto("http://127.0.0.1:8778/v2/thumb.html"); pg.wait_for_function("window.READY===true", timeout=300000)
    pg.evaluate("window.NOCAP=true")
    for t in sys.argv[1].split(','):
        pg.evaluate(f"renderAt({t},4)")
        pg.screenshot(path=f"/home/claude/s3d/v2/tt_{t}.png")
