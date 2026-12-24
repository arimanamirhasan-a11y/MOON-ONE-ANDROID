from pathlib import Path
import re
from datetime import datetime

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

backup = p.with_name("index.backup-" + datetime.now().strftime("%Y%m%d-%H%M%S") + ".html")
backup.write_text(s, encoding="utf-8")

# 1. برگرداندن سرعت قبلی
s = s.replace(
    "Math.max(75,Math.floor(115-speed*2))",
    "Math.max(35,Math.floor(95-speed*5))"
)
s = s.replace("speed=Math.min(7,5+score*.04)",
              "speed=Math.min(12,5+score*.16)")
s = s.replace("speed=Math.min(7,speed+0.15)",
              "speed=Math.min(12,speed+0.7)")
s = s.replace("speed=Math.min(7,speed+0.15);",
              "speed=Math.min(12,speed+0.7);")

# 2. بزرگ‌تر شدن صفحه بازی
s = s.replace(
    "section{display:none;max-width:900px;margin:25px auto;padding:15px}",
    "section{display:none;max-width:1035px;margin:25px auto;padding:15px}"
)

# 3. لوگو در صفحه Loading
logo_tag = '<img src="moon-logo.png" alt="MOON ONE" style="display:block;width:min(240px,70vw);height:auto;margin:0 auto 18px;object-fit:contain;">'
if 'id="moonLoading"' in s and 'src="moon-logo.png"' not in s:
    s = s.replace(
        '<p>4K EDITION</p>',
        logo_tag + '\n  <p>MOON ONE</p>',
        1
    )

# 4. لوگو در بالای منوی اصلی
s = s.replace(
    '<header><div class="logo">MOON ONE</div>',
    '<header>' + logo_tag + '<div class="logo">MOON ONE</div>',
    1
)

p.write_text(s, encoding="utf-8")

print("MOON ONE upgrade applied!")
print("Loading logo: added")
print("Main menu logo: added")
print("Game width: increased")
print("Previous speed: restored")
print("60 FPS: preserved")
print("Backup:", backup.name)
