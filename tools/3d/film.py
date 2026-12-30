import os,sys,base64,subprocess,time
from playwright.sync_api import sync_playwright
mode=sys.argv[1]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox'])
    g=b.new_page(); g.on('console',lambda m:print(m.text[:300]) if m.type=='error' else 0); g.on('pageerror',lambda e:print('ERR',e))
    g.goto('file://'+os.getcwd()+'/p.html'); g.evaluate('window.ready'); print('END',g.evaluate('END'))
    fr=lambda t:base64.b64decode(g.evaluate(f'draw({t})').split(',')[1])
    if mode=='still':
        for t in sys.argv[2:]:
            s=time.time(); open(f'st_{float(t):05.2f}.jpg','wb').write(fr(float(t))); print(t,round(time.time()-s,2),flush=True)
    else:
        a,z,o=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
        f=subprocess.Popen(f'ffmpeg -v error -y -f image2pipe -c:v mjpeg -framerate 30 -i - -vf scale=out_range=tv:out_color_matrix=bt709,format=yuv420p -c:v libx264 -crf 18 -preset veryfast -threads 1 -colorspace bt709 -color_primaries bt709 -color_trc bt709 tmp_{o}'.split(),stdin=subprocess.PIPE)
        for i in range(a,z): f.stdin.write(fr(i/30))
        f.stdin.close(); assert f.wait()==0
        import os; os.rename('tmp_'+o,o); print('ok',o)
    b.close()
