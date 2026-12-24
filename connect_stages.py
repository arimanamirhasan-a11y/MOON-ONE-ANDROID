from pathlib import Path

p = Path("app/src/main/assets/index.html")
s = p.read_text()

if 'onclick="moonOpenStages()"' in s:
    print("STAGES button already exists.")
    raise SystemExit

button = """
<button onclick="moonOpenStages()" style="
display:block;width:90%;max-width:420px;margin:12px auto;
padding:16px;background:#123d70;color:white;
border:2px solid #55dfff;border-radius:12px;
font-size:20px;font-weight:bold">
🪐 STAGES - SELECT PLANET
</button>
"""

marker = '<section id="adventure"'
pos = s.find(marker)

if pos < 0:
    print("Adventure section not found.")
    raise SystemExit(1)

s = s[:pos] + button + s[pos:]
p.write_text(s)
print("STAGES button added.")
