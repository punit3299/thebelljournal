# usage (run inside the language work dir): python3 render.py <reel.html> <prefix>
# Renders every scene to <prefix>_s<i>.mp4 and writes <prefix>.silentlist.txt. Scenes are independent files.
import subprocess,os,re,sys
from playwright.sync_api import sync_playwright
html_path,prefix=sys.argv[1],sys.argv[2]
html=open(html_path).read()
SEG=[tuple(map(float,m)) for m in re.findall(r'\[([\d.]+), ([\d.]+)\]', re.search(r'const SEG=\[.*?\];',html).group(0))]
FPS=30
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':1080,'height':1920})
    pg.goto('file://'+os.path.abspath(html_path)); pg.wait_for_timeout(600)
    for i,(s,e) in enumerate(SEG):
        n=round(e*FPS)-round(s*FPS); out=f'{prefix}_s{i}.mp4'; tmp=out+'.tmp.mp4'
        ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-framerate',str(FPS),'-c:v','mjpeg','-i','-','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p','-r',str(FPS),tmp],stdin=subprocess.PIPE)
        for f in range(n):
            pg.evaluate(f"render({(round(s*FPS)+f)/FPS})")
            ff.stdin.write(pg.screenshot(type='jpeg',quality=92))
        ff.stdin.close(); assert ff.wait()==0; os.replace(tmp,out)
    b.close()
print(prefix,'rendered',len(SEG),'scenes')
