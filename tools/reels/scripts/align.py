#!/usr/bin/env python3
"""Word timings for Gemini narration (it returns no timestamps).
usage: align.py narr.wav pairs.json out_words.json
pairs.json: [["phrase as spoken", "phrase as shown on screen"], ...] covering the whole script in order.
"""
import json, re, subprocess, sys
wav, pairs, out = sys.argv[1:4]
P = json.load(open(pairs, encoding='utf-8'))
dur = float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',wav]))
log = subprocess.run(['ffmpeg','-i',wav,'-af','silencedetect=noise=-35dB:d=0.18','-f','null','-'],capture_output=True,text=True).stderr
ss = [float(x) for x in re.findall(r'silence_start: ([\d.]+)',log)]
se = [float(x) for x in re.findall(r'silence_end: ([\d.]+)',log)]
seg, t = [], 0
for a, b in zip(ss, se+[dur]):
    if a-t > 0.08: seg.append((t,a))
    t = b
if dur-t > 0.08: seg.append((t,dur))
w = [len(s.replace('-','')) for s,_ in P]
rate = sum(w)/sum(b-a for a,b in seg)
n, m, INF = len(P), len(seg), 1e18
D = [[INF]*(m+1) for _ in range(n+1)]; D[0][0] = 0; bk = {}
for i in range(n):
  for j in range(m):
    if D[i][j] >= INF: continue
    for di in range(1,4):
      for dj in range(1,5):
        if i+di>n or j+dj>m or (di>1 and dj>1): continue
        exp = sum(w[i:i+di])/rate; act = sum(b-a for a,b in seg[j:j+dj])
        cost = (exp-act)**2/(exp+.3)+0.15*(di-1)+0.1*(dj-1)
        if i+di<n and P[i+di-1][0][-1] in '.!?।':
            gap = seg[j+dj][0]-seg[j+dj-1][1] if j+dj<m else 1
            cost -= 0.5*min(gap,.8)
        v = D[i][j]+cost
        if v < D[i+di][j+dj]: D[i+di][j+dj] = v; bk[(i+di,j+dj)] = (i,j)
if (n,m) not in bk: sys.exit('could not align: %d phrases, %d speech segments - use shorter phrases' % (n,m))
path, c = [], (n,m)
while c != (0,0): p = bk[c]; path.append((p,c)); c = p
words = []
for (i,j),(i2,j2) in reversed(path):
    s, e = seg[j][0], seg[j2-1][1]; tot = sum(w[i:i2]); t = s
    for k in range(i,i2):
        d = (e-s)*w[k]/tot; sh = P[k][1].split()
        lw = [len(x)+2 for x in sh]; u = t
        for x,l in zip(sh,lw):
            dd = d*l/sum(lw); words.append({"text":x,"start":round(u,3),"end":round(u+dd,3),"type":"word"}); u += dd
        print(f"{t:5.1f}-{t+d:5.1f}  {P[k][1]}"); t += d
json.dump({"words":words}, open(out,'w',encoding='utf-8'), ensure_ascii=False)
print('duration', dur)
