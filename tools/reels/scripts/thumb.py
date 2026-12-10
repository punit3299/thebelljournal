# usage: python3 thumb.py <template.html> <out.jpg>   -> 1080x1920 JPEG cover (<2 MB)
import sys,os,subprocess
from playwright.sync_api import sync_playwright
src,out=sys.argv[1],sys.argv[2]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':1080,'height':1920}); pg.goto('file://'+os.path.abspath(src)); pg.wait_for_timeout(500)
    pg.screenshot(path='/tmp/_thumb.png'); b.close()
subprocess.run(['ffmpeg','-y','-v','error','-i','/tmp/_thumb.png','-q:v','3',out],check=True)
print(out)
