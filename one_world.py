from pathlib import Path
import re

p = Path("app/src/main/assets/index.html")
s = p.read_text()

if not Path("index-before-one-world.html").exists():
    Path("index-before-one-world.html").write_text(s)

# Hide the six-world menu
s = re.sub(
    r'(<section[^>]*id=["\']moonStageMenu["\'][\s\S]*?</section>)',
    r'<section id="moonStageMenu" style="display:none!important"></section>',
    s,
    count=1
)

# Hide campaign/story entry controls
s = re.sub(
    r'<button[^>]*(?:STORY CAMPAIGN|START STORY CINEMATIC)[\s\S]*?</button>',
    '',
    s,
    flags=re.I
)

p.write_text(s)
print("منوی سیاره‌ها و دکمه‌های داستان از نمایش خارج شدند.")
print("نسخه پشتیبان: index-before-one-world.html")
