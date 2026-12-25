from pathlib import Path
import re

engine = Path("app/src/main/assets/game/game-engine.js")
html = Path("app/src/main/assets/index.html")

s = engine.read_text()
h = html.read_text()

# Backups
Path("game-engine-before-final.js").write_text(s)
Path("index-before-final.html").write_text(h)

# 1. Fixed purple platforms
s = s.replace("ctx.fillStyle='#45558a';", "ctx.fillStyle='#493477';")
s = s.replace("ctx.fillStyle='#7189bd';", "ctx.fillStyle='#9870d1';")
s = s.replace("ctx.fillStyle='#8bdc86';", "ctx.fillStyle='#bd91ff';")
s = s.replace("ctx.fillStyle='#28365f';", "ctx.fillStyle='#30204f';")
s = s.replace("ctx.fillStyle='#586b9b';", "ctx.fillStyle='#72539e';")

# 2. Make damage immediately end the game
pattern = r'function takeDamage\(knockback=100\)\s*\{[\s\S]*?\n\}'
replacement = """
function takeDamage(knockback=100){
  if(gameOver || finished) return false;

  gameOver = true;
  player.vx = 0;
  player.vy = 0;

  const best = Number(localStorage.getItem('moonBestScore') || 0);
  if(score > best){
    localStorage.setItem('moonBestScore', String(score));
  }

  sound(130, .2);
  return true;
}
"""
s, count = re.subn(pattern, replacement, s, count=1)
if count != 1:
    raise SystemExit("خطا: تابع takeDamage پیدا نشد؛ فایل تغییر نکرد.")

# Stop update immediately after a collision
s = s.replace(
    "takeDamage(180);\n  }",
    "takeDamage(180);\n    return;\n  }"
)
s = s.replace(
    "takeDamage(90);\n    }",
    "takeDamage(90);\n      return;\n    }"
)
s = s.replace(
    "takeDamage(120);\n    }",
    "takeDamage(120);\n      return;\n    }"
)

# 3. Add best score to game-over screen
old = "ctx.fillText('TAP TO RESTART',W/2,290);"
new = """ctx.fillText('TAP TO RESTART',W/2,290);
    ctx.font='18px monospace';
    ctx.fillStyle='#ffe58a';
    ctx.fillText('SCORE: '+score,W/2,330);
    ctx.fillText('BEST: '+Math.max(score,Number(localStorage.getItem('moonBestScore')||0)),W/2,360);"""
if old not in s:
    raise SystemExit("خطا: محل نمایش Game Over پیدا نشد.")
s = s.replace(old, new, 1)

# 4. Suit color
suit_code = """
let moonSuitColor = localStorage.getItem('moonSuitColor') || '#e9f2ff';

"""
if "let moonSuitColor" not in s:
    s = s.replace("function drawAstronaut(){", suit_code + "function drawAstronaut(){", 1)

start = s.find("function drawAstronaut(){")
end = s.find("\nfunction drawCrystal", start)
if start < 0 or end < 0:
    raise SystemExit("خطا: تابع فضانورد پیدا نشد.")
part = s[start:end]
part = part.replace("ctx.fillStyle='#e6edf7';", "ctx.fillStyle=moonSuitColor;")
part = part.replace("ctx.fillStyle='#e9f2ff';", "ctx.fillStyle=moonSuitColor;")
part = part.replace("ctx.fillStyle='#dceaff';", "ctx.fillStyle=moonSuitColor;")
part = part.replace("ctx.fillStyle='#f1f7ff';", "ctx.fillStyle=moonSuitColor;")
s = s[:start] + part + s[end:]

# 5. Restart by tapping canvas after game over
if "moonRestartTap" not in s:
    marker = "function restart(){"
    if marker not in s:
        raise SystemExit("خطا: تابع restart پیدا نشد.")
    s = s.replace(
        marker,
        """canvas.addEventListener('pointerdown', function moonRestartTap(){
  if(gameOver || finished) restart();
});

""" + marker,
        1
    )

# 6. Keep Saturn as the default world
s = s.replace("let moonCurrentWorld = 'Saturn';",
              "let moonCurrentWorld = 'Saturn';")

engine.write_text(s)

# 7. Add suit selector in the adventure screen
if 'id="moonSuitPicker"' not in h:
    marker = '<canvas id="moonAdventure"'
    pos = h.find(marker)
    if pos < 0:
        raise SystemExit("خطا: بوم بازی در HTML پیدا نشد.")
    end = h.find("</canvas>", pos)
    if end < 0:
        raise SystemExit("خطا: پایان canvas پیدا نشد.")
    end += len("</canvas>")

    picker = """
<div id="moonSuitPicker" style="margin:12px auto;padding:12px;max-width:500px;background:#171333;border:1px solid #9870d1;border-radius:12px;color:white;text-align:center">
  <label for="moonSuitColor">ASTRONAUT SUIT COLOR</label>
  <input id="moonSuitColor" type="color" value="#e9f2ff" style="width:65px;height:38px;vertical-align:middle;margin-left:12px">
</div>
<script>
(function(){
 const picker=document.getElementById('moonSuitColor');
 if(!picker)return;
 picker.value=localStorage.getItem('moonSuitColor')||'#e9f2ff';
 picker.addEventListener('input',function(){
   localStorage.setItem('moonSuitColor',picker.value);
 });
})();
</script>
"""
    h = h[:end] + picker + h[end:]

html.write_text(h)

print("ارتقا انجام شد.")
print("نسخه پشتیبان هر دو فایل ساخته شد.")
