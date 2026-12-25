from pathlib import Path
import re

base = Path("app/src/main/assets")
html = base / "index.html"
engine = base / "game/game-engine.js"

if not html.exists() or not engine.exists():
    raise SystemExit("فایل‌های بازی پیدا نشدند.")

s = html.read_text()
g = engine.read_text()

Path("index-before-endless.html").write_text(s)
Path("engine-before-endless.js").write_text(g)

# ظاهر تنظیمات و تمام صفحه
css = r"""
<style id="moon-endless-style">
#moonSettings {
  border-radius:20px;
  padding:14px;
}
.moonSettingCategory {
  background:linear-gradient(140deg,#101d3c,#21133c);
  border:1px solid #78cfff;
  border-radius:18px;
  padding:15px;
  margin:12px 0;
  color:#e7f8ff;
}
.moonSettingCategory h3 {
  color:#8eeaff;
  border-bottom:2px solid #795bff;
  padding-bottom:9px;
}
.moonSettingCategory button {
  border-radius:16px !important;
  min-height:54px;
}
#moonOrientationButton {
  width:100% !important;
  min-height:65px !important;
  font-size:19px !important;
}
#moonAdventure canvas {
  width:100%;
  height:auto;
  max-width:100%;
  border-radius:18px;
}
.moonSettingCategory input[type=range] {
  width:100%;
}
</style>
"""

if "moon-endless-style" not in s:
    s = s.replace("</head>", css + "\n</head>", 1)

# انتقال کنترل‌های نمایشی به تنظیمات
organizer = r"""
<script id="moon-display-settings">
(function(){
 function organize(){
   const settings = document.getElementById('moonSettings');
   if(!settings || settings.dataset.moonReady === '1') return;
   settings.dataset.moonReady = '1';

   function category(name, description){
     const box = document.createElement('section');
     box.className = 'moonSettingCategory';
     box.innerHTML = '<h3>'+name+'</h3><p>'+description+'</p>';
     settings.appendChild(box);
     return box;
   }

   const display = category('DISPLAY','Screen size, zoom and orientation.');
   const audio = category('AUDIO','Music and sound effects.');
   const suit = category('ASTRONAUT','Customize your astronaut.');

   function findText(text){
     return [...document.querySelectorAll('div,section,label,h2,h3,p')]
       .find(e => e.children.length < 3 &&
       (e.textContent || '').trim().toUpperCase() === text);
   }

   // Move the existing zoom control card, if found.
   const zoomLabel = findText('GAME ZOOM');
   if(zoomLabel){
     let card = zoomLabel;
     for(let i=0;i<4 && card.parentElement;i++){
       if(card.parentElement.querySelector('input[type=range]')){
         card = card.parentElement;
         break;
       }
       card = card.parentElement;
     }
     display.appendChild(card);
   }

   // Move the existing fullscreen control.
   const full = [...document.querySelectorAll('button')]
     .find(b => /FULL SCREEN|FULLSCREEN/i.test(b.textContent));
   if(full && !display.contains(full)){
     display.appendChild(full);
   }

   const rotate = document.getElementById('moonOrientationButton');
   if(rotate) display.appendChild(rotate);

   const picker = document.getElementById('moonSuitPicker');
   if(picker) suit.appendChild(picker);

   const audioTools = document.getElementById('moonAudioTools');
   if(audioTools) audio.appendChild(audioTools);

   category('CONTROLS','Use the on-screen buttons to move, jump and fire.');
   category('INFORMATION','MOON ONE: THE LAST SIGNAL');
 }

 if(document.readyState === 'loading')
   document.addEventListener('DOMContentLoaded', organize);
 else organize();

 setTimeout(organize,1200);
})();
</script>
"""

if "moon-display-settings" not in s:
    s = s.replace("</body>", organizer + "\n</body>", 1)

html.write_text(s)

# موج‌های بی‌پایان؛ افزایش قدرت تله‌ها بدون افزایش سرعت دشمن
marker = "/* MOON ENDLESS TRAP WAVES V2 */"

if marker not in g:
    patch = r"""
/* MOON ENDLESS TRAP WAVES V2 */
let moonWaveNumber = 1;

const moonUpdateBeforeEndless = update;

update = function(){
  moonUpdateBeforeEndless();

  if(finished && !gameOver){
    finished = false;
    moonWaveNumber++;

    // بازگشت به ابتدای مسیر برای موج جدید
    player.x = 80;
    player.y = 300;
    player.vx = 0;
    player.vy = 0;
    player.grounded = false;
    camera = 0;

    // موج سخت‌تر: تله‌های بیشتر و پهن‌تر، نه سریع‌تر
    const count = Math.min(4 + moonWaveNumber * 2, 24);
    const width = Math.min(38 + moonWaveNumber * 3, 95);

    for(let i=0; i<count; i++){
      const x = 420 + i * 145;
      hazards.push({
        x:x,
        y:435,
        w:width,
        h:22
      });
    }

    // تعداد دشمن‌ها بیشتر می‌شود؛ سرعت حرکتشان تغییر نمی‌کند.
    const enemyCount = Math.min(2 + Math.floor(moonWaveNumber / 2), 8);

    for(let i=0; i<enemyCount; i++){
      const x = 650 + i * 350;
      enemies.push({
        x:x,
        y:390,
        dir:i%2 ? 1 : -1,
        min:x-55,
        max:x+55
      });
    }

    // بازی پس از پایان موج متوقف نمی‌شود.
    gameOver = false;
    player.lives = 5;

    if(typeof score !== 'undefined'){
      score += 100 * moonWaveNumber;
    }
  }
};
"""

    pos = g.rfind("})();")
    if pos == -1:
        raise SystemExit("پایان موتور بازی پیدا نشد.")
    g = g[:pos] + "\n" + patch + "\n" + g[pos:]

# اگر جان‌ها تمام شوند، بازیکن دوباره وارد موج می‌شود.
# سرعت دشمن‌ها دست‌نخورده باقی می‌ماند.
damage_pattern = r'function takeDamage\(knockback=100\)\s*\{[\s\S]*?\n\}'
replacement = r"""
function takeDamage(knockback=100){
  const now = performance.now();
  if(now < invulnerableUntil) return false;

  invulnerableUntil = now + 1300;
  player.lives--;
  player.x = Math.max(0, player.x - knockback);
  player.vy = -5;
  sound(130, .2);

  if(player.lives <= 0){
    player.lives = 5;
    moonWaveNumber++;
    player.x = 80;
    player.y = 300;
    player.vx = 0;
    player.vy = 0;
    player.grounded = false;
    camera = 0;
    gameOver = false;
    finished = false;

    const count = Math.min(4 + moonWaveNumber * 2, 24);
    const width = Math.min(38 + moonWaveNumber * 3, 95);

    for(let i=0; i<count; i++){
      hazards.push({
        x:420 + i*145,
        y:435,
        w:width,
        h:22
      });
    }
  }
  return true;
}
"""

g, n = re.subn(damage_pattern, replacement, g, count=1)
if n == 0:
    print("هشدار: تابع آسیب پیدا نشد؛ تغییر جان‌ها اعمال نشد.")

if marker not in g:
    raise SystemExit("تغییر موج‌ها اعمال نشد.")

engine.write_text(g)

print("ارتقای موج‌های بی‌پایان و تنظیمات انجام شد.")
print("سرعت دشمن‌ها تغییر نکرد.")
print("نسخه پشتیبان ساخته شد.")
