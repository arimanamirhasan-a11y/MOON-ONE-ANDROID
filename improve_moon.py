from pathlib import Path
import shutil

engine = Path("app/src/main/assets/game/game-engine.js")
html = Path("app/src/main/assets/index.html")

s = engine.read_text()
h = html.read_text()

# Backup
shutil.copy2(engine, str(engine) + ".visual-backup")
shutil.copy2(html, str(html) + ".visual-backup")

# Pixel space background
visual = r'''
// MOON ONE PIXEL SPACE BACKGROUND
function drawBackground() {
  const w = canvas.width;
  const h = canvas.height;

  ctx.fillStyle = '#03091f';
  ctx.fillRect(0, 0, w, h);

  // Stars
  for (let i = 0; i < 95; i++) {
    const x = ((i * 137 + 43) % w);
    const y = ((i * 79 + 19) % Math.floor(h * 0.78));
    const size = i % 9 === 0 ? 4 : 2;
    ctx.fillStyle = i % 4 === 0 ? '#a9dfff' : '#e5f4ff';
    ctx.fillRect(x, y, size, size);
  }

  // Distant blue planet
  ctx.fillStyle = '#176b9e';
  ctx.fillRect(w - 165, 55, 58, 65);
  ctx.fillStyle = '#63c9e8';
  ctx.fillRect(w - 157, 48, 42, 8);
  ctx.fillRect(w - 157, 120, 42, 7);
  ctx.fillRect(w - 178, 76, 13, 7);
  ctx.fillRect(w - 94, 76, 13, 7);

  // Purple planet
  ctx.fillStyle = '#44216f';
  ctx.fillRect(285, 100, 145, 32);
  ctx.fillRect(305, 85, 105, 15);
  ctx.fillRect(310, 132, 95, 10);
  ctx.fillStyle = '#8d4ac2';
  ctx.fillRect(330, 106, 45, 9);
  ctx.fillRect(380, 91, 48, 8);

  // Small blue planet
  ctx.fillStyle = '#167bb7';
  ctx.fillRect(95, 205, 32, 30);
  ctx.fillStyle = '#8be8ff';
  ctx.fillRect(102, 211, 13, 8);

  // Small yellow planet
  ctx.fillStyle = '#d9a64a';
  ctx.fillRect(540, 250, 58, 20);
  ctx.fillRect(550, 241, 38, 9);
  ctx.fillStyle = '#ffe49a';
  ctx.fillRect(548, 255, 42, 6);

  // Pixel spaceship
  const sx = 465;
  const sy = 125;
  ctx.fillStyle = '#542b91';
  ctx.fillRect(sx, sy + 10, 78, 22);
  ctx.fillRect(sx + 15, sy, 45, 10);
  ctx.fillRect(sx + 20, sy + 32, 35, 7);
  ctx.fillStyle = '#a86aff';
  ctx.fillRect(sx + 25, sy + 12, 22, 8);
  ctx.fillStyle = '#ffb84d';
  ctx.fillRect(sx + 64, sy + 15, 8, 10);

  // Bottom space horizon
  ctx.fillStyle = '#15163e';
  ctx.fillRect(0, h - 48, w, 48);
  ctx.fillStyle = '#6655a7';
  ctx.fillRect(0, h - 48, w, 5);
  ctx.fillStyle = '#34336d';
  for (let x = 0; x < w; x += 38) {
    ctx.fillRect(x, h - 27, 19, 4);
  }
  ctx.fillStyle = '#75dfff';
  ctx.fillRect(0, h - 5, w, 5);
}
'''

if "// MOON ONE PIXEL SPACE BACKGROUND" not in s:
    anchor = "loop();"
    if anchor not in s:
        raise SystemExit("محل حلقه بازی پیدا نشد؛ تغییری انجام نشد.")
    s = s.replace(anchor, visual + "\n" + anchor, 1)

# Zoom and fullscreen controls
controls = '''
<div id="moonDisplaySettings" style="
background:#101a35;border:1px solid #536eaa;
border-radius:14px;padding:12px;margin:12px auto;
max-width:600px;color:white;font-family:monospace">
 <label for="moonZoom">GAME ZOOM</label>
 <input id="moonZoom" type="range" min="80" max="150"
 value="100" step="5" style="width:100%">
 <div style="display:flex;justify-content:space-between;gap:8px">
  <span id="moonZoomValue">100%</span>
  <button id="moonFullscreen" type="button"
   style="border:1px solid #65dfff;background:#173d79;
   color:white;border-radius:30px;padding:9px 16px">
   FULL SCREEN
  </button>
 </div>
</div>
'''

if 'id="moonDisplaySettings"' not in h:
    anchor = '<canvas id="moonAdventure" style="width:100%;height:auto;display:block;background:#070b20;image-rendering:pixelated;touch-action:pan-y"></canvas>'
    if anchor not in h:
        raise SystemExit("Canvas بازی پیدا نشد؛ تغییری انجام نشد.")
    h = h.replace(anchor, anchor + "\n" + controls, 1)

# Rounder, smaller touch buttons
style = '''
<style>
.touchBtn {
 background:linear-gradient(145deg,#244b85,#111e43);
 color:white;
 border:2px solid #65dfff;
 border-radius:50%;
 width:62px;
 height:62px;
 min-width:62px;
 padding:5px;
 font-size:11px;
 font-weight:bold;
 box-shadow:0 3px 12px #0008;
 touch-action:none;
}
.touchBtn:active {
 background:#087da8;
 transform:scale(.94);
}
</style>
'''

if "MOON ONE ROUND CONTROLS" not in h:
    style = style.replace("<style>", "<style>/* MOON ONE ROUND CONTROLS */", 1)
    h = h.replace("</body>", style + "</body>", 1)

# Settings actions
script = '''
<script>
(function(){
 const canvas=document.getElementById('moonAdventure');
 const zoom=document.getElementById('moonZoom');
 const label=document.getElementById('moonZoomValue');
 const full=document.getElementById('moonFullscreen');

 if(zoom && canvas){
   zoom.value=localStorage.getItem('moonZoom') || '100';
   function applyZoom(){
     const v=Number(zoom.value);
     canvas.style.width=v+'%';
     canvas.style.maxWidth='none';
     label.textContent=v+'%';
     localStorage.setItem('moonZoom',String(v));
   }
   zoom.addEventListener('input',applyZoom);
   applyZoom();
 }

 if(full){
   full.addEventListener('click',async function(){
     const target=document.getElementById('adventure');
     try {
       if(!document.fullscreenElement && target.requestFullscreen){
         await target.requestFullscreen();
       } else if(document.exitFullscreen){
         await document.exitFullscreen();
       }
     } catch(e) {
       alert('FULL SCREEN IS NOT AVAILABLE ON THIS DEVICE');
     }
   });
 }
})();
</script>
'''

if "moonFullscreen" not in h[h.find('game/game-engine.js'):]:
    h = h.replace('<script src="game/cutscenes.js"></script>',
                  script + '\n<script src="game/cutscenes.js"></script>', 1)

engine.write_text(s)
html.write_text(h)

print("محیط فضایی و تنظیم بزرگ‌نمایی اضافه شد.")
