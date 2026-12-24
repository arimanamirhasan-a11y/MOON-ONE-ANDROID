from pathlib import Path
import re
import shutil
import sys

ROOT = Path("app/src/main/assets")
HTML = ROOT / "index.html"
ENGINE = ROOT / "game/game-engine.js"

if not HTML.exists() or not ENGINE.exists():
    sys.exit("ERROR: Game files not found.")

html = HTML.read_text(encoding="utf-8")
js = ENGINE.read_text(encoding="utf-8")

if "MOON_COMPLETE_CAMPAIGN_V1" in js:
    print("Campaign installer already applied.")
    sys.exit(0)

if "function update()" not in js or "function draw()" not in js:
    sys.exit("ERROR: Engine structure differs. No files changed.")

shutil.copy2(HTML, HTML.with_suffix(".html.backup"))
shutil.copy2(ENGINE, ENGINE.with_suffix(".js.backup"))

# Campaign data and save system
campaign = r"""
// MOON_COMPLETE_CAMPAIGN_V1
const MOON_CAMPAIGN = [
 {world:"Moon", title:"THE MOON", lines:[
  "MISSION CONTROL: The energy signal begins here.",
  "ASTRONAUT: I will find the missing crystals.",
  "UNKNOWN VOICE: You are not alone out here."
 ]},
 {world:"Mars", title:"THE RED PLANET", lines:[
  "ASTRONAUT: The signal brought me to Mars.",
  "SHADOW: Turn back. You do not know the truth.",
  "ASTRONAUT: Then tell me what happened."
 ]},
 {world:"Saturn", title:"THE ROCKET", lines:[
  "MISSION CONTROL: Rocket systems are ready.",
  "ASTRONAUT: Setting course for deep space.",
  "SHADOW: The Core is waiting."
 ]},
 {world:"Asteroids", title:"SHADOW", lines:[
  "SHADOW: I tried to stop you.",
  "ASTRONAUT: We can stop the Core together.",
  "SHADOW: Then prove you can survive."
 ]},
 {world:"Deep Space", title:"THE LIVING CORE", lines:[
  "THE CORE: I have watched your world for centuries.",
  "ASTRONAUT: Your power ends here.",
  "THE CORE: You cannot destroy what gives you life."
 ]},
 {world:"Earth", title:"THE RETURN", lines:[
  "SHADOW: Take the energy home. I will hold it back.",
  "ASTRONAUT: Shadow, no!",
  "MISSION CONTROL: Earth has received energy for 80 years.",
  "ASTRONAUT: Then this journey was never about the crystals.",
  "SOME HEROES SAVE THE WORLD. SOME DISAPPEAR INTO THE STARS."
 ]}
];

let moonCampaignIndex = Number(localStorage.getItem("moonCampaignIndex") || 0);
let moonSceneActive = false;
let moonSceneLine = 0;
let moonTransitionDone = false;
let moonBoss = null;
let moonBossStage = -1;
let moonBossMessage = "";

function moonSaveGame() {
  const data = {
    stage: moonCampaignIndex,
    world: moonCurrentWorld,
    x: player.x,
    y: player.y,
    lives: player.lives,
    score: score,
    crystals: crystalsFound
  };
  localStorage.setItem("moonCompleteSave", JSON.stringify(data));
  localStorage.setItem("moonCampaignIndex", String(moonCampaignIndex));
  moonCampaignMessage("GAME SAVED");
}

function moonLoadGame() {
  let data;
  try { data = JSON.parse(localStorage.getItem("moonCompleteSave") || "null"); }
  catch(e) { data = null; }
  if (!data) {
    moonCampaignMessage("NO SAVED GAME");
    return;
  }
  moonCampaignIndex = Math.max(0, Math.min(5, Number(data.stage) || 0));
  moonStartStage(MOON_CAMPAIGN[moonCampaignIndex].world);
  player.x = Math.max(0, Number(data.x) || 80);
  player.y = Math.max(0, Number(data.y) || 390);
  player.lives = Math.max(1, Number(data.lives) || 5);
  score = Number(data.score) || 0;
  crystalsFound = Number(data.crystals) || 0;
  gameOver = false;
  finished = false;
  moonSceneActive = false;
  moonTransitionDone = false;
  moonCampaignMessage("SAVE LOADED");
}

function moonCampaignMessage(message) {
  moonBossMessage = message;
  setTimeout(() => { if (moonBossMessage === message) moonBossMessage = ""; }, 2200);
}

function moonShowScene() {
  const scene = MOON_CAMPAIGN[moonCampaignIndex];
  moonSceneLine = 0;
  moonSceneActive = true;
  const panel = document.getElementById("moonCinema");
  if (panel) {
    panel.style.display = "flex";
    document.getElementById("moonCinemaTitle").textContent = scene.title;
    document.getElementById("moonCinemaText").textContent = scene.lines[0];
  }
}

function moonNextSceneLine() {
  const scene = MOON_CAMPAIGN[moonCampaignIndex];
  moonSceneLine++;
  if (moonSceneLine < scene.lines.length) {
    document.getElementById("moonCinemaText").textContent = scene.lines[moonSceneLine];
    return;
  }
  moonSceneActive = false;
  document.getElementById("moonCinema").style.display = "none";
  if (moonCampaignIndex === 3 || moonCampaignIndex === 4) {
    moonBossStage = moonCampaignIndex;
    moonBoss = {x: player.x + 450, y: 330, hp: moonCampaignIndex === 3 ? 180 : 300, max: moonCampaignIndex === 3 ? 180 : 300};
  }
  if (moonCampaignIndex === 5) {
    moonCampaignMessage("MISSION COMPLETE");
  }
}

function moonBeginCampaign() {
  moonCampaignIndex = 0;
  localStorage.setItem("moonCampaignIndex", "0");
  moonStartStage(MOON_CAMPAIGN[0].world);
  moonShowScene();
}

function moonNextWorld() {
  if (moonCampaignIndex >= 5) {
    moonCampaignMessage("THE END");
    return;
  }
  moonCampaignIndex++;
  localStorage.setItem("moonCampaignIndex", String(moonCampaignIndex));
  moonStartStage(MOON_CAMPAIGN[moonCampaignIndex].world);
  moonTransitionDone = false;
  moonBoss = null;
  moonBossStage = -1;
  moonShowScene();
}

function moonCampaignDraw() {
  if (!ctx) return;
  if (moonBoss && !moonSceneActive) {
    const bx = moonBoss.x - camera;
    if (bx > -100 && bx < canvas.width + 100) {
      ctx.save();
      ctx.fillStyle = moonBossStage === 3 ? "#151525" : "#7c244e";
      ctx.fillRect(bx, moonBoss.y, 70, 90);
      ctx.fillStyle = "#ff435e";
      ctx.fillRect(bx + 14, moonBoss.y + 18, 12, 8);
      ctx.fillRect(bx + 44, moonBoss.y + 18, 12, 8);
      ctx.fillStyle = "#20202d";
      ctx.fillRect(bx - 5, moonBoss.y - 20, 80, 8);
      ctx.fillStyle = "#ff3e59";
      ctx.fillRect(bx - 5, moonBoss.y - 20, 80 * moonBoss.hp / moonBoss.max, 8);
      ctx.restore();
    }
  }
  if (moonBossMessage) {
    ctx.save();
    ctx.fillStyle = "rgba(0,0,0,.8)";
    ctx.fillRect(220, 18, 360, 34);
    ctx.fillStyle = "#fff";
    ctx.font = "bold 16px monospace";
    ctx.textAlign = "center";
    ctx.fillText(moonBossMessage, 400, 41);
    ctx.restore();
  }
}

function moonCampaignUpdate() {
  if (moonSceneActive) return;
  if (moonBoss && moonBoss.hp > 0) {
    moonBoss.x += Math.sin(Date.now() / 500) * 0.8;
    // Bullets damage the boss when they pass through its area.
    for (let i = bullets.length - 1; i >= 0; i--) {
      const b = bullets[i];
      if (Math.abs(b.x - moonBoss.x) < 75 &&
          Math.abs(b.y - moonBoss.y - 40) < 70) {
        moonBoss.hp -= 25;
        bullets.splice(i, 1);
        if (moonBoss.hp <= 0) {
          moonBoss.hp = 0;
          moonCampaignMessage(moonBossStage === 3 ? "SHADOW DEFEATED" : "THE CORE IS DEFEATED");
        }
      }
    }
  }
  if (finished && !moonTransitionDone) {
    moonTransitionDone = true;
    moonSaveGame();
    if (moonBoss && moonBoss.hp > 0) {
      finished = false;
      moonCampaignMessage("DEFEAT THE BOSS FIRST");
      return;
    }
    setTimeout(moonNextWorld, 1200);
  }
  if (gameOver) moonTransitionDone = false;
}

const moonOriginalUpdate = update;
update = function() {
  if (moonSceneActive) return;
  moonOriginalUpdate();
  moonCampaignUpdate();
};

const moonOriginalDraw = draw;
draw = function() {
  moonOriginalDraw();
  moonCampaignDraw();
};

window.moonManualSave = moonSaveGame;
window.moonContinueGame = moonLoadGame;
window.moonNewCampaign = moonBeginCampaign;
window.moonNextSceneLine = moonNextSceneLine;
"""

# Add campaign code before the engine's final closure.
js = js.rstrip()
if js.endswith("})();"):
    js = js[:-5] + campaign + "\n})();"
elif js.endswith("}());"):
    js = js[:-5] + campaign + "\n}());"
else:
    sys.exit("ERROR: Could not identify engine ending. Backups created; no engine changes saved.")

# Add cinematic and save controls to page.
cinema = """
<div id="moonCinema" style="display:none;position:fixed;inset:0;z-index:9999;background:rgba(1,4,18,.96);color:white;align-items:center;justify-content:center;padding:22px;text-align:center;font-family:monospace">
 <div style="width:min(560px,95%);border:2px solid #6b8edc;background:#101a35;padding:24px;border-radius:12px">
  <h2 id="moonCinemaTitle">MOON ONE</h2>
  <p id="moonCinemaText" style="min-height:55px;line-height:1.7">Mission begins.</p>
  <button onclick="moonNextSceneLine()" style="padding:10px 24px">NEXT</button>
 </div>
</div>
"""

if 'id="moonCinema"' not in html:
    html = html.replace("</body>", cinema + "\n</body>")

if 'moonManualSave()' not in html:
    buttons = """
<div id="moonCampaignControls" style="display:flex;gap:8px;justify-content:center;flex-wrap:wrap;margin:8px">
 <button onclick="moonManualSave()">SAVE GAME</button>
 <button onclick="moonContinueGame()">CONTINUE</button>
 <button onclick="moonNewCampaign()">NEW STORY</button>
</div>
"""
    if 'id="adventure"' in html:
        html = html.replace('<section id="adventure"', buttons + '\n<section id="adventure"', 1)
    else:
        html = html.replace("</body>", buttons + "</body>")

ENGINE.write_text(js + "\n", encoding="utf-8")
HTML.write_text(html, encoding="utf-8")
print("MOON ONE campaign installed.")
print("Backup files: game-engine.js.backup and index.html.backup")
print("Check syntax with: node --check app/src/main/assets/game/game-engine.js")
