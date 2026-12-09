import sys, threading, http.server, functools, time, io
from playwright.sync_api import sync_playwright
from PIL import Image
ROOT="/home/claude/s3d"
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
h=functools.partial(Q, directory=ROOT)
threading.Thread(target=lambda: http.server.ThreadingHTTPServer(("127.0.0.1",8775),h).serve_forever(), daemon=True).start()
times=[float(x) for x in sys.argv[1].split(',')]; dbg=sys.argv[4] if len(sys.argv)>4 else ""; out=sys.argv[2]; samples=int(sys.argv[3]) if len(sys.argv)>3 else 1
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True, args=["--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
    pg=b.new_page(viewport={"width":1080,"height":1920})
    errs=[]; pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("console", lambda m: errs.append(m.text) if m.type in("error","warning") else None)
    pg.goto("http://127.0.0.1:8775/v2/"+__import__("os").environ.get("PAGE","v3.html")+""+(("?scale="+__import__("os").environ["SCALE"]) if "SCALE" in __import__("os").environ else "")); pg.wait_for_function("window.READY===true", timeout=300000)
    ims=[]
    for t in times:
        t0=time.time(); pg.evaluate("window.DBG="+(dbg or "null")); name=pg.evaluate(f"renderAt({t},{samples})"); png=pg.screenshot(type="jpeg", quality=85)
        print(f"{t:.2f} {name} {time.time()-t0:.2f}s", flush=True)
        ims.append(Image.open(io.BytesIO(png)).resize((360,640)))
    n=len(ims); cols=min(n,6); rows=(n+cols-1)//cols
    sheet=Image.new('RGB',(360*cols,640*rows))
    for i,im in enumerate(ims): sheet.paste(im,((i%cols)*360,(i//cols)*640))
    sheet.save(out, quality=85)
    print("errors", [e for e in errs if 'favicon' not in e and '404' not in e][:8])
