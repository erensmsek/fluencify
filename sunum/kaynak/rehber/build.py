# -*- coding: utf-8 -*-
"""Kişiye özel sunum rehberlerini HTML olarak yazar ve Chrome ile PDF'e çevirir."""
import os, subprocess, sys
from content import PEOPLE, RUN, COMMON_RULES, STUDY_STEPS

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
LOGO = open(sys.argv[1]).read() if len(sys.argv) > 1 else ""

CSS = r"""
@font-face { font-family: "Bricolage"; src: url("../fonts/bricolage.ttf"); font-weight: 200 800; }
@font-face { font-family: "Geist"; src: url("../fonts/geist.ttf"); font-weight: 100 900; }
@page { size: A4; margin: 15mm 15mm 16mm 15mm;
  @bottom-left { content: "Fluencify · MS3-Sunum rehberi · __NAME__"; font: 8pt "Geist"; color: #6B7280; }
  @bottom-right { content: counter(page) " / " counter(pages); font: 8pt "Geist"; color: #6B7280; } }
:root { --tinte:#2F3FD1; --navy:#161E57; --papier:#FBF9F4; --papier100:#F4F0E6; --marker:#E4F35A; --tinte50:#EEF0FD; --g700:#374151; --g500:#6B7280; --g200:#E5E7EB; --rot:#D93636; --lesen:#0B7C7E; }
* { box-sizing: border-box; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { font-family: "Geist", sans-serif; font-size: 9.6pt; line-height: 1.45; color: #1F2430; margin: 0; }
h1,h2,h3 { font-family: "Bricolage", sans-serif; color: var(--navy); margin: 0; letter-spacing: -0.01em; }
code { font-family: ui-monospace, Menlo, monospace; font-size: 8.4pt; background: var(--papier100); padding: 0 3px; border-radius: 3px; }
.over { font-size: 7.6pt; font-weight: 700; letter-spacing: .14em; text-transform: uppercase; color: var(--tinte); }
.hero { background: var(--tinte); color: white; border-radius: 14px; padding: 18px 22px 18px; position: relative; overflow: hidden; }
.hero .over { color: var(--marker); }
.hero h1 { color: white; font-size: 30pt; line-height: 1.05; margin: 6px 0 4px; }
.hero .role { font-size: 11pt; color: #D9DCFA; }
.hero svg { position: absolute; right: 18px; top: 14px; width: 92px; height: auto; opacity: .95; }
.hero svg path { stroke: white; }
.hero svg path:last-of-type { stroke: var(--marker); }
.chips { display: flex; gap: 6px; margin-top: 12px; flex-wrap: wrap; }
.chip { background: rgba(255,255,255,.14); border-radius: 99px; padding: 3px 10px; font-size: 8.6pt; color: white; }
.chip b { color: var(--marker); }
.grid3 { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 8px; margin-top: 10px; }
.box { border: 1px solid var(--g200); border-radius: 10px; padding: 9px 11px; background: white; break-inside: avoid; }
.box .over { margin-bottom: 3px; display: block; }
.box.tint { background: var(--tinte50); border-color: transparent; }
.box.paper { background: var(--papier); border-color: transparent; }
.goal { margin-top: 10px; font-size: 10.4pt; line-height: 1.5; }
h2 { font-size: 15pt; margin: 18px 0 8px; display: flex; align-items: baseline; gap: 8px; break-after: avoid; }
h2 .over { font-family: "Geist"; }
ul { margin: 4px 0 0; padding-left: 16px; } li { margin: 2px 0; }
ol { margin: 4px 0 0; padding-left: 18px; } ol li { margin: 3px 0; }
table { border-collapse: collapse; width: 100%; font-size: 8.8pt; }
th { background: var(--navy); color: white; text-align: left; padding: 4px 7px; font-weight: 600; }
td { padding: 4px 7px; border-bottom: 1px solid var(--g200); vertical-align: top; }
tr.me td { background: #F6FBC8; font-weight: 600; }
.slide { border: 1px solid var(--g200); border-radius: 12px; padding: 11px 14px 12px; margin: 0 0 10px; break-inside: avoid; background: white; }
.slide .head { display: flex; align-items: center; gap: 9px; margin-bottom: 6px; }
.badge { background: var(--tinte); color: white; font-family: "Bricolage"; font-weight: 700; border-radius: 8px; min-width: 34px; height: 26px; display: inline-flex; align-items: center; justify-content: center; font-size: 10.5pt; padding: 0 6px; }
.badge.demo { background: var(--marker); color: var(--navy); }
.slide h3 { font-size: 11.6pt; flex: 1; }
.time { font-size: 8.4pt; color: var(--g500); white-space: nowrap; }
.msg { background: linear-gradient(transparent 55%, #EEF7A6 55%); display: inline; font-weight: 600; font-size: 10.2pt; line-height: 1.6; }
.msgwrap { margin: 2px 0 6px; }
.lbl { font-size: 7.4pt; font-weight: 700; letter-spacing: .12em; text-transform: uppercase; color: var(--g500); margin-top: 7px; }
.phr { margin-top: 3px; display: flex; flex-direction: column; gap: 3px; }
.phr span { font-style: italic; color: var(--tinte); }
.phr span::before { content: "„"; } .phr span::after { content: "“"; }
.tip { margin-top: 7px; font-size: 8.8pt; color: var(--g700); background: var(--papier); border-radius: 7px; padding: 5px 8px; }
.tip b { color: var(--navy); }
.demohead { break-after: avoid; background: var(--navy); color: white; border-radius: 12px 12px 0 0; padding: 10px 14px; display: flex; align-items: center; gap: 10px; }
.demohead h3 { color: white; font-size: 12pt; flex: 1; }
.demohead .time { color: #C9CCF3; }
.demobody { border: 1px solid var(--g200); border-top: none; border-radius: 0 0 12px 12px; padding: 10px 14px 12px; margin-bottom: 10px; }
.steps td:first-child { width: 22px; font-family: "Bricolage"; font-weight: 700; color: var(--tinte); font-size: 10.5pt; }
.steps td:nth-child(2) { width: 38%; } .steps td:nth-child(3) { width: 33%; color: var(--g700); } .steps td:nth-child(4) { color: var(--g500); font-size: 8.4pt; }
.steps tr { break-inside: avoid; } .demobody .lbl { break-after: avoid; }
.check li { list-style: none; position: relative; padding-left: 4px; } .check { padding-left: 16px; }
.check li::before { content: ""; position: absolute; left: -14px; top: 3px; width: 9px; height: 9px; border: 1.3px solid var(--tinte); border-radius: 2px; }
.qa { border-bottom: 1px solid var(--g200); padding: 7px 0 8px; break-inside: avoid; }
.qa .q { font-weight: 700; color: var(--navy); font-size: 9.8pt; }
.qa .q::before { content: "S"; display: inline-flex; width: 16px; height: 16px; border-radius: 50%; background: var(--marker); color: var(--navy); font-size: 8pt; align-items: center; justify-content: center; margin-right: 6px; }
.qa .short { margin-top: 3px; font-size: 9pt; } .qa .short i { color: var(--tinte); }
.nums { display: grid; grid-template-columns: repeat(3, 1fr); gap: 6px; }
.num { background: var(--tinte50); border-radius: 9px; padding: 7px 10px; break-inside: avoid; }
.num b { font-family: "Bricolage"; font-size: 13pt; color: var(--tinte); display: block; line-height: 1.15; }
.num span { font-size: 8.4pt; color: var(--g700); }
.two { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
.pb { break-before: page; }
.fb li::marker { color: var(--rot); }
"""

def esc_name(s):
    return s.replace('"', "")

def run_table(person):
    first = person["name"].split()[0]
    rows = []
    for t, who, sl, topic, demo in RUN:
        me = (who == first)
        rows.append(f'<tr class="{"me" if me else ""}"><td>{t}</td><td>{who}</td><td>{sl}</td><td>{topic}</td><td>{demo}</td></tr>')
    return '<table><tr><th>Süre</th><th>Kim</th><th>Slayt</th><th>Konu</th><th>Canlı demo</th></tr>' + "".join(rows) + "</table>"

def slide_card(sd):
    pts = "".join(f"<li>{p}</li>" for p in sd["points"])
    phr = "".join(f"<span>{p}</span>" for p in sd.get("phrases", []))
    tip = f'<div class="tip"><b>İpucu:</b> {sd["tip"]}</div>' if sd.get("tip") else ""
    return f'''<div class="slide"><div class="head"><span class="badge">{sd["no"]}</span><h3>{sd["title"]}</h3><span class="time">{sd["time"]}</span></div>
<div class="lbl">Ana mesaj</div><div class="msgwrap"><span class="msg">{sd["msg"]}</span></div>
<div class="lbl">Değinmen gerekenler</div><ul>{pts}</ul>
{'<div class="lbl">İngilizce destek ifadeleri (ezber değil, yedek)</div><div class="phr">'+phr+'</div>' if phr else ''}{tip}</div>'''

def demo_block(d):
    prep = "".join(f"<li>{p}</li>" for p in d["prep"])
    steps = "".join(f"<tr><td>{i+1}</td><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for i, (a, b, c) in enumerate(d["steps"]))
    fb = "".join(f"<li>{p}</li>" for p in d["fallback"])
    return f'''<div class="demohead"><span class="badge demo">{d["no"]}</span><h3>Canlı demo · {d["title"]}</h3><span class="time">{d["time"]}</span></div>
<div class="demobody"><div class="lbl" style="margin-top:0">Hesap</div><div>{d["account"]}</div>
<div class="lbl">Önceden hazırla</div><ul class="check">{prep}</ul>
<div class="lbl">Adım adım</div>
<table class="steps"><thead><tr><th>#</th><th>Ne yapıyorsun</th><th>Ne söylüyorsun (kendi cümlenle)</th><th>Ekranda görülmesi gereken</th></tr></thead><tbody>{steps}</tbody></table>
<div class="lbl">Bir şey ters giderse</div><ul class="fb">{fb}</ul></div>'''

def qa_block(qa):
    out = []
    for q, pts, short in qa:
        li = "".join(f"<li>{p}</li>" for p in pts)
        out.append(f'<div class="qa"><div class="q">{q}</div><ul>{li}</ul><div class="short"><b>Kısa cevap:</b> <i>{short}</i></div></div>')
    return "".join(out)

def build(person):
    name = person["name"]
    css = CSS.replace("__NAME__", esc_name(name))
    nums = "".join(f'<div class="num"><b>{n}</b><span>{l}</span></div>' for n, l in person["numbers"])
    rules = "".join(f"<li>{r}</li>" for r in COMMON_RULES)
    study = "".join(f"<li>{r}</li>" for r in STUDY_STEPS)
    slides = person["slides_"]
    # Slayt kartları ve demolar, slayt numarasına göre sıralanır.
    items = [("s", sd["no"], sd) for sd in slides] + [("d", d["no"], d) for d in person["demos"]]
    items.sort(key=lambda x: x[1])
    body_parts = [slide_card(x[2]) if x[0] == "s" else demo_block(x[2]) for x in items]
    extra = ""
    if person.get("extra"):
        ex = person["extra"]
        extra = f'<h2>{ex["title"]}</h2><div class="box"><ul class="check">' + "".join(f"<li>{i}</li>" for i in ex["items"]) + "</ul></div>"
    html = f'''<!DOCTYPE html><html lang="tr"><head><meta charset="utf-8"><title>Sunum rehberi · {name}</title><style>{css}</style></head><body>
<div class="hero">{LOGO}<div class="over" lang="de">Fluencify · MS3 Abschlusspräsentation · 18.12.2026</div>
<h1>{name}</h1><div class="role">{person["role"]}</div>
<div class="chips"><span class="chip"><b>Süre</b> {person["slot"]}</span><span class="chip"><b>Slayt</b> {person["slides"]}</span><span class="chip"><b>Toplam</b> {person["minutes"]}</span></div></div>
<div class="grid3">
<div class="box"><span class="over">Senden önce</span><b>{person["before"][0]}</b><br>{person["before"][1]}</div>
<div class="box"><span class="over">Senden sonra</span><b>{person["after"][0]}</b><br>Devir cümlen: {person["after"][1]}</div>
<div class="box tint"><span class="over">Demo hesabın</span>{person["account"]}</div></div>
<div class="goal">{person["goal"]}</div>
<div class="two" style="margin-top:10px">
<div class="box paper"><span class="over">Bu rehber nasıl kullanılır</span><b>Ezberleme, çalış.</b> Her slaytın bir ana mesajı, değinmen gereken noktaları ve birkaç yedek İngilizce ifadesi var. Bunları anlayıp kendi cümlelerinle söylersen sunum doğal olur. Konuşmacı notlarındaki metin yalnızca bir örnek.<ol>{study}</ol></div>
<div class="box"><span class="over">Herkes için ortak kurallar</span><ul>{rules}</ul></div></div>
<h2 class="pb" style="margin-top:0">Sunumun tamamı <span class="over">senin satırın işaretli</span></h2>{run_table(person)}
<h2>Senin slaytların ve demoların</h2>
{"".join(body_parts)}
<h2>Gelebilecek sorular <span class="over">soru-cevap 15 dk</span></h2>
<p style="margin:0 0 4px;color:#374151">Cevaplar madde madde. Kendi cümlenle 2–3 cümlede söyle. „Kısa cevap“ yalnızca bir başlangıç cümlesi.</p>
{qa_block(person["qa"])}
<h2>Aklında olsun: rakamlar</h2><div class="nums">{nums}</div>
{extra}
</body></html>'''
    hp = os.path.join(OUT, f'{person["slug"]}.html')
    open(hp, "w").write(html)
    pdf = os.path.join(OUT, f'Sunum-Rehberi-{person["slug"]}.pdf')
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--allow-file-access-from-files",
                    f"--print-to-pdf={pdf}", "file://" + hp], check=True, capture_output=True, timeout=120)
    print(pdf)

for p in PEOPLE:
    build(p)
