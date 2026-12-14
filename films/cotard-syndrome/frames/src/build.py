land=open('landscape.svg.part').read()
grain=open('grain.part').read()
def L(**k):
    s=land
    for a,b in k.items(): s=s.replace(a,str(b))
    return s
day=dict(SKY1='#ECE6DA',SKY2='#F6EFE2',G1='#D2B88E',G2='#B39467',R1='#C9B79A',R2='#A9967A',HILL='#B9AE9A',HAZE=14,BLUR=1.2)
eve=dict(SKY1='#B9B7BE',SKY2='#E8D7C2',G1='#A99677',G2='#6F6350',R1='#A8998A',R2='#7A6E62',HILL='#8F8A8C',HAZE=0,BLUR=0.8)
head='<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="common.css"><style>%s</style></head><body><div class="frame">%s</div></body></html>'
pages={}

# 1 title
pages['01_title']=head%("""
.t{position:absolute;left:150px;bottom:190px;color:#2c2924}
.t .k{font-size:22px;letter-spacing:.32em;text-transform:uppercase;color:#6b5f4f;margin-bottom:26px}
.t h1{font-weight:400;font-size:76px;line-height:1.12;max-width:1100px}
.wash{position:absolute;inset:0;background:linear-gradient(180deg,rgba(255,250,240,.0) 30%,rgba(255,250,240,.35) 100%)}
""", L(**day)+'<div class="wash"></div>'+'<div class="t"><div class="k sans">Синдром Котара</div><h1 class="serif">Человек, который считал<br>себя мёртвым</h1></div>'+grain.replace('CLS',''))

# 2 paper 1880
pages['02_paris_1880']=head%("""
.p{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 45%,#F1E8D6 0%,#E6D9BF 60%,#CDBB98 100%)}
.doc{position:absolute;left:50%;top:150px;transform:translateX(-50%);width:980px;text-align:center;color:#3a3127}
.doc .j{font-size:24px;letter-spacing:.3em}
.rule{height:1px;background:#6e5f4b;margin:22px auto;width:560px}
.rule.d{height:4px;border-top:1px solid #6e5f4b;border-bottom:1px solid #6e5f4b;background:none}
.doc h2{font-weight:700;font-size:44px;line-height:1.28;letter-spacing:.06em;margin:40px 0 30px}
.doc .by{font-style:italic;font-size:28px}
.doc .txt{margin-top:48px;text-align:justify;font-size:22px;line-height:1.7;color:rgba(58,49,39,.28);filter:blur(1.3px)}
.cap{position:absolute;left:150px;bottom:110px;font-size:30px;color:#2c2924;letter-spacing:.02em}
.cap span{display:block;width:56px;height:2px;background:#8a6b45;margin-bottom:20px}
""", '<div class="p"></div><div class="doc serif"><div class="j">ANNALES MÉDICO-PSYCHOLOGIQUES</div><div class="rule d"></div><h2>DU DÉLIRE HYPOCONDRIAQUE<br>DANS UNE FORME GRAVE<br>DE LA MÉLANCOLIE ANXIEUSE</h2><div class="by">par M. Jules Cotard</div><div class="rule"></div><div class="txt"><i style="display:block;height:12px;margin:16px 0;background:rgba(58,49,39,.09);width:100%"></i><i style="display:block;height:12px;margin:16px 0;background:rgba(58,49,39,.16);width:97%"></i><i style="display:block;height:12px;margin:16px 0;background:rgba(58,49,39,.16);width:99%"></i><i style="display:block;height:12px;margin:16px 0;background:rgba(58,49,39,.16);width:94%"></i><i style="display:block;height:12px;margin:16px 0;background:rgba(58,49,39,.16);width:98%"></i><i style="display:block;height:12px;margin:16px 0;background:rgba(58,49,39,.16);width:62%"></i></div></div><div class="cap sans"><span></span>Париж, 1880 год</div>'+grain.replace('CLS',''))

# 3 cards
pages['03_three_denials']=head%("""
.bg{position:absolute;inset:0;background:#1f1e1c}
.row{position:absolute;top:250px;left:0;right:0;display:flex;justify-content:center;gap:56px}
.c{width:470px;height:380px;border:1px solid rgba(236,226,208,.22);border-radius:6px;padding:48px 44px;display:flex;flex-direction:column;justify-content:space-between;background:rgba(236,226,208,.03)}
.c .l{font-size:20px;letter-spacing:.24em;text-transform:uppercase;color:#a89a84}
.c .q{font-size:50px;line-height:1.2;color:#EDE4D3}
.c .m{height:2px;width:44px;background:#b98d5c}
.bar{position:absolute;left:150px;right:150px;bottom:130px;color:#cfc4b2;font-size:26px;line-height:1.6;border-top:1px solid rgba(236,226,208,.18);padding-top:30px}
.bar b{font-weight:500;color:#EDE4D3}
.bar .s{color:#8f8473;font-size:20px;display:block;margin-top:6px}
""", '<div class="bg"></div><div class="row">'+''.join(f'<div class="c"><div class="l sans">{l}</div><div class="q serif">«{q}»</div><div class="m"></div></div>' for l,q in [('Тело','У меня нет органов'),('Существование','Меня нет'),('Смерть','Я умер')])+'</div><div class="bar sans">Из 100 описанных случаев: депрессия — <b>89</b> · бред о теле — <b>86</b> · о существовании — <b>69</b> · идеи бессмертия — <b>55</b><span class="s">Berrios &amp; Luque, 1995</span></div>'+grain.replace('CLS','light'))

# 4 face scheme
face='''<svg width="1920" height="1080" style="position:absolute;inset:0">
<defs><linearGradient id="fade" x1="0" x2="1"><stop offset="0" stop-color="#9fb0b8" stop-opacity=".9"/><stop offset=".55" stop-color="#9fb0b8" stop-opacity=".35"/><stop offset="1" stop-color="#9fb0b8" stop-opacity="0"/></linearGradient></defs>
<g fill="none" stroke="#EDE4D3" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">
 <path d="M560 290 C 465 290, 425 370, 425 470 C 425 590, 470 690, 525 740 Q 560 765, 595 740 C 650 690, 695 590, 695 470 C 695 370, 655 290, 560 290Z"/>
 <path d="M490 470 L 534 470"/><path d="M586 470 L 630 470"/>
 <path d="M560 490 L 548 575 q 12 8 26 0"/>
 <path d="M525 645 L 595 645" opacity=".7"/>
</g>
<circle cx="760" cy="520" r="7" fill="#EDE4D3"/>
<path d="M760 520 C 900 520, 960 400, 1120 400 L 1480 400" fill="none" stroke="#c9a06c" stroke-width="4" stroke-linecap="round"/>
<path d="M760 520 C 900 520, 960 640, 1120 640 L 1480 640" fill="none" stroke="url(#fade)" stroke-width="4" stroke-linecap="round" stroke-dasharray="2 14"/>
<circle cx="1480" cy="400" r="9" fill="#c9a06c"/>
<circle cx="1480" cy="640" r="9" fill="none" stroke="#9fb0b8" stroke-opacity=".25" stroke-width="2"/>
</svg>'''
pages['04_recognize_feel']=head%("""
.bg{position:absolute;inset:0;background:#1f1e1c}
.lab{position:absolute;left:1520px;font-size:40px}
.a{top:372px;color:#EDE4D3}.b{top:612px;color:rgba(159,176,184,.45)}
.lab small{display:block;font-family:'Golos Text';font-size:19px;letter-spacing:.2em;text-transform:uppercase;margin-top:8px;color:#8f8473}
.b small{color:rgba(143,132,115,.55)}
""", '<div class="bg"></div>'+face+'<div class="lab a serif">узнаю<small>«это лицо знакомо»</small></div><div class="lab b serif">чувствую<small>«это живое, это близко»</small></div>'+grain.replace('CLS','light'))

# 5 bookend
pages['05_heat_hell']=head%("""
.v{display:none}
.t{position:absolute;left:150px;top:220px;color:#2c2924;font-size:66px;line-height:1.5}
.t div:nth-child(2){opacity:.9}.t div:nth-child(3){opacity:.8}
""", L(**day)+'<div class="v"></div><div class="t serif"><div>Я умер.</div><div>Здесь жарко.</div><div>Значит, это ад.</div></div>'+grain.replace('CLS',''))

# 6 evening bookend (final calm)
pages['06_evening']=head%("""
.t{position:absolute;left:150px;bottom:170px;color:#2c2924;font-size:30px;line-height:1.6;max-width:900px}
.t span{display:block;width:56px;height:2px;background:#6b5f4f;margin-bottom:22px}
""", L(**eve)+'<div class="t sans"><span></span>Врач проверяет, жив ли человек, по пульсу и дыханию.<br>Сам человек так не проверяет.</div>'+grain.replace('CLS',''))
for k,v in pages.items(): open(k+'.html','w').write(v)
print(list(pages))
