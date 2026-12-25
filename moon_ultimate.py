from pathlib import Path
import re

BASE = Path("app/src/main/assets")
HTML = BASE / "index.html"
ENGINE = BASE / "game/game-engine.js"

if not HTML.exists() or not ENGINE.exists():
    raise SystemExit("Game files not found")

h = HTML.read_text()
g = ENGINE.read_text()

Path("index-ultimate-backup.html").write_text(h)
Path("engine-ultimate-backup.js").write_text(g)

# ---------- GAME ENGINE ----------
if "MOON ULTIMATE SYSTEM" not in g:
    extra = r"""
/* MOON ULTIMATE SYSTEM */
let moonCoins = Number(localStorage.getItem('moonCoins') || 0);
let moonRecord = Number(localStorage.getItem('moonRecord') || 0);
let moonShipUnlocked = localStorage.getItem('moonShipUnlocked') === 'yes';
let moonShipMode = false;
let moonPaused = false;
let moonWave = 1;

function moonSaveProgress(){
  localStorage.setItem('moonCoins', String(moonCoins));
  localStorage.setItem('moonRecord', String(moonRecord));
  localStorage.setItem('moonShipUnlocked', moonShipUnlocked ? 'yes':'no');
}

function moonUpdateRecord(){
  if(typeof score !== 'undefined' && score > moonRecord){
    moonRecord = score;
    localStorage.setItem('moonRecord', String(moonRecord));
  }
}

function moonBuyShip(){
  if(moonShipUnlocked) return true;
  if(moonCoins < 100) return false;
  moonCoins -= 100;
  moonShipUnlocked = true;
  moonSaveProgress();
  return true;
}

function moonBuyColor(color){
  if(moonCoins < 20) return false;
  moonCoins -= 20;
  localStorage.setItem('moonSuitColor', color);
  moonSaveProgress();
  return true;
}

function moonCollectCoin(){
  moonCoins++;
  moonSaveProgress();
}

function moonTogglePause(){
  moonPaused = !moonPaused;
  return moonPaused;
}

function moonStartShip(){
  if(!moonShipUnlocked && !moonBuyShip()) return false;
  moonShipMode = true;
  return true;
}

function moonShipFire(){
  if(!moonShipMode || moonPaused) return;
  if(typeof bullets !== 'undefined' && typeof player !== 'undefined'){
    bullets.push({
      x:player.x + player.w,
      y:player.y + 20,
      vx:12,
      shipLaser:true
    });
  }
}

function moonSaveSlot(slot){
  try{
    const state = {
      player:player,
      score:score,
      camera:camera,
      frame:frame,
      coins:moonCoins,
      record:moonRecord,
      wave:moonWave,
      world:typeof moonCurrentWorld !== 'undefined' ? moonCurrentWorld : 'Saturn',
      savedAt:new Date().toISOString()
    };
    localStorage.setItem('moonSlot'+slot,JSON.stringify(state));
    return true;
  }catch(e){return false;}
}

function moonLoadSlot(slot){
  try{
    const d = JSON.parse(localStorage.getItem('moonSlot'+slot)||'null');
    if(!d || !d.player) return false;
    Object.assign(player,d.player);
    score=d.score||0;
    camera=d.camera||0;
    frame=d.frame||0;
    moonCoins=d.coins||0;
    moonRecord=d.record||0;
    moonWave=d.wave||1;
    gameOver=false;
    finished=false;
    moonSaveProgress();
    return true;
  }catch(e){return false;}
}

const moonBaseUpdate = update;
update = function(){
  if(moonPaused) return;
  moonBaseUpdate();

  if(typeof score !== 'undefined') moonUpdateRecord();

  if(gameOver){
    // Endless mode: restart the run instead of ending the game.
    moonWave++;
    gameOver=false;
    finished=false;
    if(typeof player !== 'undefined'){
      player.lives=5;
      player.x=80;
      player.y=300;
      player.vx=0;
      player.vy=0;
      player.grounded=false;
    }
    if(typeof camera !== 'undefined') camera=0;

    // More traps, without increasing enemy speed.
    if(typeof hazards !== 'undefined'){
      for(let i=0;i<Math.min(3+moonWave,14);i++){
        hazards.push({
          x:450+i*260,
          y:435,
          w:40+Math.min(moonWave*2,35),
          h:22
        });
      }
    }
  }
};
"""
    pos = g.rfind("})();")
    if pos < 0:
        raise SystemExit("Could not locate game engine ending")
    g = g[:pos] + extra + "\n" + g[pos:]

# ---------- HTML SETTINGS ----------
if "moon-ultimate-panel" not in h:
    style = r"""
<style id="moon-ultimate-panel">
#moonUltimate{
 position:fixed;inset:0;z-index:100001;display:none;
 background:rgba(2,5,20,.98);color:#eafaff;
 font-family:monospace;overflow:auto;padding:16px;
}
#moonUltimate .panel{
 max-width:650px;margin:20px auto;
 background:linear-gradient(145deg,#10264d,#17112f);
 border:2px solid #78dfff;border-radius:22px;padding:20px;
}
#moonUltimate h1,#moonUltimate h2{color:#8eeaff}
#moonUltimate section{
 background:#101d39;border:1px solid #536eaa;
 border-radius:16px;padding:14px;margin:12px 0;
}
#moonUltimate button,#moonHomeButton{
 background:#203b68;color:white;border:2px solid #83dfff;
 border-radius:16px;padding:13px;margin:5px;
 font-size:15px;font-family:monospace;
}
#moonUltimate input{max-width:100%}
#moonHomeButton{
 position:fixed;left:12px;bottom:12px;z-index:99990;
 width:52px;height:52px;border-radius:50%;
 font-size:21px;padding:0;
}
#moonLoading{
 position:fixed;inset:0;background:#030817;color:white;
 z-index:100005;display:none;align-items:center;
 justify-content:center;font:22px monospace;
}
</style>
"""
    h = h.replace("</head>", style + "\n</head>", 1)

    panel = r"""
<button id="moonHomeButton" onclick="moonOpenUltimate()">⌂</button>
<div id="moonLoading">LOADING MOON ONE...</div>
<div id="moonUltimate">
 <div class="panel">
  <h1>MOON ONE</h1>
  <h2>GAME SETTINGS</h2>

  <section>
   <h3>DISPLAY</h3>
   <button onclick="moonRotate('portrait')">PORTRAIT</button>
   <button onclick="moonRotate('landscape')">LANDSCAPE</button>
   <button onclick="moonFullscreen()">FULL SCREEN</button>
   <label>Game size <input type="range" min="60" max="120" value="100" oninput="moonZoom(this.value)"></label>
  </section>

  <section>
   <h3>AUDIO</h3>
   <button onclick="moonMusicToggle()" id="moonMusicButton">MUSIC ON / OFF</button>
   <label>Music volume <input id="moonMusicVol" type="range" min="0" max="100" value="60" oninput="moonSetMusic(this.value)"></label>
   <label>Effects volume <input id="moonSfxVol" type="range" min="0" max="100" value="70" oninput="localStorage.setItem('moonSfxVolume',this.value)"></label>
  </section>

  <section>
   <h3>ASTRONAUT COLORS</h3>
   <button onclick="moonColor('#ffffff')">WHITE</button>
   <button onclick="moonColor('#35aaff')">BLUE</button>
   <button onclick="moonColor('#ff4545')">RED</button>
   <button onclick="moonColor('#48dc91')">GREEN</button>
   <button onclick="moonColor('#ffd43b')">GOLD</button>
  </section>

  <section>
   <h3>SPACE SHOP</h3>
   <p>Coins: <b id="moonCoinDisplay">0</b></p>
   <p>Ship price: 100 coins</p>
   <button onclick="moonShopShip()">BUY / UNLOCK SHIP</button>
   <button onclick="moonEnterShip()">ENTER SHIP MODE</button>
   <button onclick="moonFireShip()">FIRE LASER</button>
  </section>

  <section>
   <h3>RECORD</h3>
   <p>Best score: <b id="moonRecordDisplay">0</b></p>
   <p>Coins: <b id="moonCoinDisplay2">0</b></p>
  </section>

  <section>
   <h3>SAVE GAME</h3>
   <button onclick="moonSave(1)">SAVE SLOT 1</button>
   <button onclick="moonLoad(1)">LOAD SLOT 1</button>
   <button onclick="moonSave(2)">SAVE SLOT 2</button>
   <button onclick="moonLoad(2)">LOAD SLOT 2</button>
  </section>

  <section>
   <h3>GAME</h3>
   <button onclick="moonPause()">PAUSE / RESUME</button>
   <button onclick="moonCloseUltimate()">RETURN TO GAME</button>
  </section>
 </div>
</div>
<script id="moon-ultimate-script">
function moonOpenUltimate(){
 document.getElementById('moonUltimate').style.display='block';
 moonRefreshUltimate();
}
function moonCloseUltimate(){
 document.getElementById('moonUltimate').style.display='none';
}
function moonRotate(mode){
 localStorage.setItem('moonOrientation',mode);
 if(window.MoonNative) MoonNative.setOrientation(mode);
}
function moonFullscreen(){
 const el=document.documentElement;
 if(!document.fullscreenElement && el.requestFullscreen)
  el.requestFullscreen().catch(()=>{});
 else if(document.exitFullscreen) document.exitFullscreen();
}
function moonZoom(v){
 const c=document.getElementById('moonAdventure');
 if(c) c.style.width=v+'%';
 localStorage.setItem('moonZoom',v);
}
function moonMusicToggle(){
 const a=document.getElementById('moonMusic');
 if(!a)return;
 if(a.paused){
  a.play().catch(()=>{});
  document.getElementById('moonMusicButton').textContent='MUSIC: ON';
 }else{
  a.pause();
  document.getElementById('moonMusicButton').textContent='MUSIC: OFF';
 }
}
function moonSetMusic(v){
 const a=document.getElementById('moonMusic');
 if(a)a.volume=Number(v)/100;
 localStorage.setItem('moonMusicVolume',v);
}
function moonColor(c){
 localStorage.setItem('moonSuitColor',c);
 alert('Suit color saved. It applies where the astronaut renderer supports customization.');
}
function moonShopShip(){
 if(moonBuyShip()) alert('SHIP UNLOCKED');
 else alert('You need 100 coins.');
 moonRefreshUltimate();
}
function moonEnterShip(){
 if(moonStartShip()) alert('SHIP MODE READY');
 else alert('Not enough coins.');
}
function moonFireShip(){
 moonShipFire();
}
function moonSave(n){
 alert(moonSaveSlot(n)?'GAME SAVED':'SAVE FAILED');
}
function moonLoad(n){
 alert(moonLoadSlot(n)?'GAME LOADED':'EMPTY SAVE SLOT');
}
function moonPause(){
 const p=moonTogglePause();
 alert(p?'GAME PAUSED':'GAME RESUMED');
}
function moonRefreshUltimate(){
 document.getElementById('moonCoinDisplay').textContent=moonCoins;
 document.getElementById('moonCoinDisplay2').textContent=moonCoins;
 document.getElementById('moonRecordDisplay').textContent=moonRecord;
}
window.addEventListener('load',()=>{
 const m=document.getElementById('moonMusic');
 if(m){
  m.volume=Number(localStorage.getItem('moonMusicVolume')||60)/100;
 }
 const mode=localStorage.getItem('moonOrientation');
 if(mode && window.MoonNative) MoonNative.setOrientation(mode);
 const z=localStorage.getItem('moonZoom');
 if(z) moonZoom(z);
});
</script>
"""
    h = h.replace("</body>", panel + "\n</body>", 1)

HTML.write_text(h)
ENGINE.write_text(g)

print("MOON ONE ULTIMATE SYSTEM INSTALLED")
print("Backup files created.")
print("Settings, save slots, record, shop, ship controls and endless waves added.")
