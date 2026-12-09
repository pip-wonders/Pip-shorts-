import sys, threading, http.server, functools, time, subprocess, os
from playwright.sync_api import sync_playwright
ROOT="/home/claude/s3d"; OUT="/home/claude/s3d/v2/out_apple_vo"; FPS=30; CH=90
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
samples=int(sys.argv[1]); scale=sys.argv[2]; PAR=int(sys.argv[3]) if len(sys.argv)>3 else 0; NP=int(sys.argv[4]) if len(sys.argv)>4 else 1; PORT=8786+PAR
threading.Thread(target=lambda: http.server.ThreadingHTTPServer(("127.0.0.1",PORT),functools.partial(Q, directory=ROOT)).serve_forever(), daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True, args=["--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
    pg=b.new_page(viewport={"width":1080,"height":1920})
    pg.goto(f"http://127.0.0.1:{PORT}/v2/apple_vo.html?scale={scale}"); pg.wait_for_function("window.READY===true", timeout=600000)
    END=pg.evaluate("window.END"); N=int(round(END*FPS)); nch=(N+CH-1)//CH
    print("frames", N, "chunks", nch, flush=True)
    t0=time.time()
    for c in range(nch):
        fn=f"{OUT}/c{c:03d}.mp4"
        if os.path.exists(fn) or c % NP != PAR: continue
        tmp=fn.replace(".mp4",".tmp.mp4")
        ff=subprocess.Popen(["ffmpeg","-y","-v","error","-f","image2pipe","-framerate",str(FPS),"-c:v","mjpeg","-i","-","-c:v","libx264","-preset","veryfast","-crf","17","-pix_fmt","yuv420p","-r",str(FPS),tmp],stdin=subprocess.PIPE)
        for f in range(c*CH, min(N,(c+1)*CH)):
            pg.evaluate(f"renderAt({f/FPS},{samples})")
            ff.stdin.write(pg.screenshot(type="jpeg", quality=93))
        ff.stdin.close()
        if ff.wait()==0: os.replace(tmp, fn)
        print(f"chunk {c+1}/{nch} done, elapsed {time.time()-t0:.0f}s", flush=True)
    print("ALL DONE", flush=True)
