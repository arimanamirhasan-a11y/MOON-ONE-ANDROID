from pathlib import Path
import shutil
import sys

root = Path("app/src/main/assets")
engine = root / "game/game-engine.js"
html = root / "index.html"

if not engine.exists() or not html.exists():
    sys.exit("Game files not found.")

js = engine.read_text(encoding="utf-8")
page = html.read_text(encoding="utf-8")

if "MOON_RECORD_MODE_V1" in js:
    sys.exit("Record mode is already installed.")

shutil.copy2(engine, engine.with_suffix(".record-backup.js"))
shutil.copy2(html, html.with_suffix(".record-backup.html"))

patch = r"""
// MOON_RECORD_MODE_V1
let moonBestScore = Number(localStorage.getItem("moonBestScore") || 0);
let moonRecordStarted = false;

function moonSaveBestScore() {
  const value = Number(score) || 0;
  if (value > moonBestScore) {
    moonBestScore = value;
    localStorage.setItem("moonBestScore", String(value));
  }
}

const moonOldDamage = takeDamage;
takeDamage = function() {
  if (gameOver) return;
  moonSaveBestScore();
  player.lives = 0;
  player.vx = 0;
  player.vy = 0;
  gameOver = true;
  sound(130, .2);
};

const moonRecordOldUpdate = update;
update = function() {
  if (!gameOver && !finished) {
    moonRecordOldUpdate();
    moonSaveBestScore();
  }
  const panel = document.getElementById("moonRecordOver");
  if (panel) panel.style.display = gameOver ? "flex" : "none";
};

function moonRestartRecordRun() {
  moonSaveBestScore();
  const world = moonCurrentWorld || "Saturn";
  moonStartStage(world);
  gameOver = false;
  finished = false;
  player.lives = 1;
  player.x = 80;
  player.y = 390;
  player.vx = 0;
  player.vy = 0;
  camera = 0;
  moonRecordStarted = true;
  const panel = document.getElementById("moonRecordOver");
  if (panel) panel.style.display = "none";
}

window.moonRestartRecordRun = moonRestartRecordRun;
window.moonGetBestScore = () => moonBestScore;
"""

# Insert before the engine's final IIFE closure.
js = js.rstrip()
if js.endswith("})();"):
    js = js[:-5] + patch + "\n})();"
elif js.endswith("}());"):
    js = js[:-5] + patch + "\n}());"
else:
    sys.exit("Could not safely locate engine ending. Backup files were created.")

overlay = """
<div id="moonRecordOver" style="
display:none;position:fixed;inset:0;z-index:99998;
background:rgba(1,4,18,.94);color:white;
align-items:center;justify-content:center;text-align:center;
font-family:monospace;padding:20px">
 <div style="background:#101b38;border:2px solid #65bfff;
 border-radius:14px;padding:25px;width:min(420px,95%)">
  <h1 style="color:#ff6677">GAME OVER</h1>
  <p>YOUR RUN HAS ENDED</p>
  <p>BEST SCORE: <strong id="moonBestDisplay">0</strong></p>
  <button onclick="moonRestartRecordRun()"
   style="padding:13px 28px;background:#176fc2;color:white;
   border:0;border-radius:9px;font-weight:bold">
   RESTART
  </button>
 </div>
</div>
"""

if 'id="moonRecordOver"' not in page:
    page = page.replace("</body>", overlay + "\n</body>")

engine.write_text(js + "\n", encoding="utf-8")
html.write_text(page, encoding="utf-8")

print("MOON ONE record mode installed.")
print("Backups created.")
