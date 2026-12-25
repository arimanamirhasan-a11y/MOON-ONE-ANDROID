from pathlib import Path
import re

base = Path("app/src/main/assets")
html = base / "index.html"
engine = base / "game/game-engine.js"

if not html.exists() or not engine.exists():
    raise SystemExit("فایل‌های بازی پیدا نشدند. مسیر پروژه را بررسی کن.")

s = html.read_text()
g = engine.read_text()

Path("index-before-upgrade.html").write_text(s)
Path("engine-before-upgrade.js").write_text(g)

css = r"""
<style id="moon-premium-upgrade">
/* MOON ONE PREMIUM UI */
button, .moonMenuBtn, .touchBtn {
  border-radius: 17px !important;
  transition: transform .15s, box-shadow .15s;
}
button:active, .moonMenuBtn:active, .touchBtn:active {
  transform: scale(.95);
}
#moonSettings {
  border-radius: 22px !important;
  padding: 14px !important;
}
#moonSettings h2, #moonSettings h3 {
  color: #8feaff;
  border-bottom: 2px solid #765cff;
  padding-bottom: 9px;
}
.moonSettingCategory {
  background: linear-gradient(145deg,#111d3d,#17112f);
  border: 1px solid #6c70c9;
  border-radius: 19px;
  padding: 15px;
  margin: 13px 0;
  color: #e4faff;
  box-shadow: 0 0 15px #273c7544;
}
.moonSettingCategory h3 {
  margin-top: 0;
  letter-spacing: 2px;
}
#moonOrientationButton {
  display:block !important;
  width:100% !important;
  min-height:65px !important;
  margin:12px 0 !important;
  font-size:19px !important;
  border:3px solid #8feaff !important;
  background:#1b315c !important;
  color:white !important;
  border-radius:18px !important;
}
#moonAudioTools {
  position:static !important;
  display:flex;
  flex-direction:column;
  gap:12px;
  width:auto !important;
  margin:10px 0 !important;
  padding:12px !important;
  border-radius:18px !important;
}
#moonAudioTools button {
  width:100%;
  min-height:55px;
  border-radius:16px !important;
}
#moonSuitPicker {
  border-radius:20px !important;
}
#moonAdventure, #adventure canvas {
  border-radius:20px !important;
  overflow:hidden;
}
.touchBtn {
  min-width:65px !important;
  min-height:65px !important;
  border-radius:20px !important;
}
@media (max-width:600px) {
  #moonSettings button {
    max-width:100%;
  }
  .moonSettingCategory {
    padding:12px;
  }
}
</style>
"""

if 'moon-premium-upgrade' not in s:
    s = s.replace("</head>", css + "\n</head>", 1)

js = r"""
<script id="moon-settings-organizer">
(function(){
  function organizeMoonSettings(){
    const settings = document.getElementById('moonSettings');
    if(!settings || settings.dataset.organized === 'yes') return;

    settings.dataset.organized = 'yes';

    const heading = document.createElement('div');
    heading.className = 'moonSettingCategory';
    heading.innerHTML = '<h3>GAME</h3><p>Game preferences and suit appearance.</p>';
    settings.appendChild(heading);

    const suit = document.getElementById('moonSuitPicker');
    if(suit){
      const box = document.createElement('div');
      box.className = 'moonSettingCategory';
      box.innerHTML = '<h3>ASTRONAUT</h3>';
      box.appendChild(suit);
      settings.appendChild(box);
    }

    const orientation = document.getElementById('moonOrientationButton');
    const display = document.createElement('div');
    display.className = 'moonSettingCategory';
    display.innerHTML = '<h3>DISPLAY</h3><p>Choose portrait or landscape mode.</p>';
    if(orientation) display.appendChild(orientation);
    else {
      const b = document.createElement('button');
      b.id = 'moonOrientationButton';
      b.textContent = '↔ ROTATE SCREEN';
      b.onclick = function(){
        const current = localStorage.getItem('moonOrientation') || 'landscape';
        const next = current === 'landscape' ? 'portrait' : 'landscape';
        localStorage.setItem('moonOrientation', next);
        if(window.MoonNative) MoonNative.setOrientation(next);
        b.textContent = next.toUpperCase() + ' MODE';
      };
      display.appendChild(b);
    }
    settings.appendChild(display);

    const audio = document.getElementById('moonAudioTools');
    if(audio){
      const box = document.createElement('div');
      box.className = 'moonSettingCategory';
      box.innerHTML = '<h3>AUDIO</h3><p>Music and sound effects.</p>';
      box.appendChild(audio);
      settings.appendChild(box);
    }

    const controls = document.createElement('div');
    controls.className = 'moonSettingCategory';
    controls.innerHTML = '<h3>CONTROLS</h3><p>Move, jump and use the laser buttons during gameplay.</p>';
    settings.appendChild(controls);

    const info = document.createElement('div');
    info.className = 'moonSettingCategory';
    info.innerHTML = '<h3>INFORMATION</h3><p>MOON ONE: THE LAST SIGNAL</p><p>Survive every wave. The danger increases as you progress.</p>';
    settings.appendChild(info);
  }

  if(document.readyState === 'loading')
    document.addEventListener('DOMContentLoaded', organizeMoonSettings);
  else organizeMoonSettings();
  setTimeout(organizeMoonSettings, 1000);
})();
</script>
"""

if 'moon-settings-organizer' not in s:
    s = s.replace("</body>", js + "\n</body>", 1)

html.write_text(s)

# Endless waves: when a level finishes, start a harder wave instead of ending.
marker = "/* MOON ENDLESS DIFFICULTY UPGRADE */"
if marker not in g:
    patch = r"""
/* MOON ENDLESS DIFFICULTY UPGRADE */
let moonEndlessWave = 1;
let moonNextWaveAt = 0;

const moonPreviousUpdate = update;
update = function(){
  moonPreviousUpdate();

  if(finished && !gameOver){
    finished = false;
    moonEndlessWave++;

    player.x = 80;
    player.y = 300;
    player.vx = 0;
    player.vy = 0;
    player.grounded = false;
    camera = 0;

    const extra = Math.min(moonEndlessWave, 12);

    // New traps appear in every new wave.
    for(let i=0; i<extra+3; i++){
      const x = 420 + i * Math.max(150, 300 - moonEndlessWave * 8);
      hazards.push({
        x:x,
        y:435,
        w:35 + Math.min(25, moonEndlessWave * 2),
        h:22
      });
    }

    // Add more moving enemies as the wave number increases.
    for(let i=0; i<Math.min(2 + moonEndlessWave, 10); i++){
      const x = 650 + i * 260;
      enemies.push({
        x:x, y:390, dir:i%2 ? 1 : -1,
        min:x-65, max:x+65
      });
    }

    // Keep five-life rules, but do not refill lives between waves.
    if(player.lives < 1) player.lives = 1;
  }
};
"""
    pos = g.rfind("})();")
    if pos == -1:
        raise SystemExit("پایان موتور بازی پیدا نشد؛ تغییر موتور انجام نشد.")
    g = g[:pos] + patch + "\n" + g[pos:]

engine.write_text(g)
print("ارتقا انجام شد.")
print("تنظیمات، دکمه‌های گرد و موج‌های سخت‌تر اضافه شدند.")
print("نسخه پشتیبان ساخته شد.")
