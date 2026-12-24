from pathlib import Path
import re

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

s = re.sub(
    r'<style id="MOON_FULLSCREEN_STYLE">.*?</style>',
    '',
    s,
    flags=re.S
)

p.write_text(s, encoding="utf-8")
print("صفحه به حالت قبلی برگشت.")
