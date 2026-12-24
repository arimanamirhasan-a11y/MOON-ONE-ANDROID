from pathlib import Path
import shutil

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

shutil.copy2(p, p.with_suffix(".cinema-backup.html"))

cinema = """
<div id="moonCinema" style="
display:none;position:fixed;inset:0;z-index:99999;
background:rgba(2,5,20,.96);color:white;
align-items:center;justify-content:center;
padding:20px;text-align:center;font-family:monospace">
 <div style="width:min(560px,95%);padding:25px;
 border:2px solid #6c9cff;border-radius:14px;
 background:linear-gradient(145deg,#101c3b,#080d20)">
  <div style="font-size:13px;color:#75cfff">MOON ONE CINEMATIC</div>
  <h2 id="moonCinemaTitle">THE LAST SIGNAL</h2>
  <p id="moonCinemaText" style="line-height:1.9;min-height:65px">
   MISSION CONTROL: Your journey begins.
  </p>
  <button onclick="moonNextSceneLine()"
   style="padding:12px 30px;background:#2768c9;color:white;
   border:0;border-radius:8px;font-weight:bold">
   NEXT ▶
  </button>
 </div>
</div>
"""

if 'id="moonCinema"' in s:
    start = s.find('<div id="moonCinema"')
    end = s.find('</div>\n', start)
    # Keep an existing cinema panel rather than risk removing nested content.
    print("Cinema panel already exists.")
else:
    s = s.replace("</body>", cinema + "\n</body>")

button = """
<div id="moonStoryStart" style="text-align:center;margin:12px">
 <button onclick="moonNewCampaign()"
 style="padding:13px 22px;background:#173d79;color:white;
 border:2px solid #72baff;border-radius:10px;font-weight:bold">
 🚀 START STORY CINEMATIC
 </button>
</div>
"""

if 'id="moonStoryStart"' not in s:
    if '<section id="adventure"' in s:
        s = s.replace('<section id="adventure"', button + '\n<section id="adventure"', 1)
    else:
        s = s.replace("</body>", button + "\n</body>")

p.write_text(s, encoding="utf-8")
print("Cinema panel and START STORY button connected.")
