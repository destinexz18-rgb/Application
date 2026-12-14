import re, json
src = open('../4_final_script.md').read()
blocks = re.split(r'^## ', src, flags=re.M)[1:]
FPS = 30
out = []; t0 = 0
def ts(sec):
    h=int(sec//3600); m=int(sec%3600//60); s=sec%60
    return f"{h:02}:{m:02}:{int(s):02},{int((s-int(s))*1000):03}"
for bi, b in enumerate(blocks):
    m = re.search(r'\((\d+):(\d+)–(\d+):(\d+)\)', b.splitlines()[0])
    a = int(m[1])*60+int(m[2]); e = int(m[3])*60+int(m[4])
    zk = [re.sub(r'\s*\[ПРОВЕРИТЬ[^\]]*\]', '', z).strip() for z in re.findall(r'\*\*\[ЗК\]\*\*\s*(.*)', b)]
    w = [len(z.split())/2.25 + 1.6 for z in zk]
    tot = sum(w); dur = e - a; start = a
    for i, z in enumerate(zk):
        d = dur * w[i] / tot
        out.append(dict(block=bi+1, text=z, start=round(start*FPS), dur=round((start+d)*FPS)-round(start*FPS)))
        start += d
json.dump(out, open('src/timeline.json','w'), ensure_ascii=False, indent=1)
with open('../cotard_subtitles.srt','w') as f:
    for i, s in enumerate(out):
        a = s['start']/FPS + 0.3; e = (s['start']+s['dur'])/FPS - 0.3
        f.write(f"{i+1}\n{ts(a)} --> {ts(e)}\n{s['text']}\n\n")
print(len(out), out[-1]['start']+out[-1]['dur'])
for i,s in enumerate(out): print(i, s['block'], round(s['dur']/30,1), s['text'][:60])
