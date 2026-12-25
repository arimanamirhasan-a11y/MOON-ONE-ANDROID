from pathlib import Path
import re

base = Path("app/src/main/assets")
html = base / "index.html"
engine = base / "game/game-engine.js"

s = html.read_text()
g = engine.read_text()

Path("index-before-save.html").write_text(s)
Path("engine-before-save.js").write_text(g)

marker = "/* MOON ONE TWO SLOT SAVE SYSTEM */"

if marker not in g:
    save_code = r"""
/* MOON ONE TWO SLOT SAVE SYSTEM */

function moonSaveSnapshot(){
  const data = {
    savedAt: new Date().toLocaleString(),
    player: JSON.parse(JSON.stringify(player)),
    score: score,
    camera: camera,
    frame: frame,
    gameOver: gameOver,
    finished: finished
  };

  const arrayNames = [
    'platforms','crystals','enemies',
    'hazards','bullets','coins'
  ];

  for(const name of arrayNames){
    if(typeof window[name] !== 'undefined'){
      data[name] = JSON.parse(JSON.stringify(window[name]));
    }
  }

  if(typeof crystalsFound !== 'undefined')
    data.crystalsFound = crystalsFound;

  if(typeof moonWaveNumber !== 'undefined')
    data.moonWaveNumber = moonWaveNumber;

  if(typeof moonCurrentWorld !== 'undefined')
    data.moonCurrentWorld = moonCurrentWorld;

  return data;
}

function moonRestoreSnapshot(data){
  if(!data || !data.player) return false;

  Object.assign(player, data.player);

  if(typeof data.score === 'number') score = data.score;
  if(typeof data.camera === 'number') camera = data.camera;
  if(typeof data.frame === 'number') frame = data.frame;

  gameOver = !!data.gameOver;
  finished = !!data.finished;

  const names = [
    'platforms','crystals','enemies',
    'hazards','bullets','coins'
  ];

  for(const name of names){
    if(Array.isArray(data[name])){
      const target = {
        platforms: platforms,
        crystals: crystals,
        enemies: enemies,
        hazards: hazards,
        bullets: bullets,
        coins: coins
      }[name];

      if(target) target.splice(0, target.length, ...data[name]);
    }
  }

  if(typeof data.crystalsFound === 'number')
    crystalsFound = data.crystalsFound;

  if(typeof data.moonWaveNumber === 'number')
    moonWaveNumber = data.moonWaveNumber;

  if(data.moonCurrentWorld)
    moonCurrentWorld = data.moonCurrentWorld;

  if(typeof invulnerableUntil !== 'undefined')
    invulnerableUntil = 0;

  return true;
}

window.moonSaveToSlot = function(slot){
  try{
    const data = moonSaveSnapshot();
    localStorage.setItem(
      'moonSaveSlot' + slot,
      JSON.stringify(data)
    );
    return true;
  }catch(error){
    console.error('Save failed:', error);
    return false;
  }
};

window.moonLoadFromSlot = function(slot){
  try{
    const raw = localStorage.getItem('moonSaveSlot' + slot);
    if(!raw) return false;

    const data = JSON.parse(raw);
    return moonRestoreSnapshot(data);
  }catch(error){
    console.error('Load failed:', error);
    return false;
  }
};
"""
    pos = g.rfind("})();")
    if pos == -1:
        raise SystemExit("پایان موتور بازی پیدا نشد.")
    g = g[:pos] + "\n" + save_code + "\n" + g[pos:]

ui = r"""
<style id="moon-save-screen-style">
#moonSaveScreen{
 position:fixed;inset:0;z-index:100000;
 display:none;align-items:center;justify-content:center;
 padding:18px;background:rgba(2,5,20,.97);
 color:#e8faff;font-family:monospace;
}
#moonSaveScreen .savePanel{
 width:min(680px,100%);max-height:90vh;overflow:auto;
 background:linear-gradient(145deg,#10264d,#080f25);
 border:3px solid #79ddff;border-radius:25px;
 padding:22px;box-shadow:0 0 35px #168cff55;
 text-align:center;
}
#moonSaveScreen h1{color:#8eeaff;letter-spacing:3px}
#moonSaveScreen .saveSlot{
 border:2px solid #617fbd;border-radius:18px;
 padding:17px;margin:15px 0;background:#142b50;
 text-align:left;
}
#moonSaveScreen button{
 background:#1b3765;color:white;
 border:2px solid #8eeaff;border-radius:15px;
 padding:13px 17px;margin:6px;
 font-family:monospace;font-size:16px;
}
#moonSaveScreen button:active{transform:scale(.96)}
#moonSaveScreen .slotActions{
 display:flex;flex-wrap:wrap;gap:8px;
}
#moonSaveScreen .slotActions button{flex:1}
</style>

<div id="moonSaveScreen">
 <div class="savePanel">
  <h1>MOON ONE</h1>
  <h2>GAME SAVE</h2>
  <p>Choose a save slot.</p>

  <div class="saveSlot">
   <h3>SAVE SLOT 01</h3>
   <p id="moonSlotInfo1">Empty slot</p>
   <div class="slotActions">
    <button onclick="moonDoSave(1)">SAVE GAME</button>
    <button onclick="moonDoLoad(1)">LOAD GAME</button>
   </div>
  </div>

  <div class="saveSlot">
   <h3>SAVE SLOT 02</h3>
   <p id="moonSlotInfo2">Empty slot</p>
   <div class="slotActions">
    <button onclick="moonDoSave(2)">SAVE GAME</button>
    <button onclick="moonDoLoad(2)">LOAD GAME</button>
   </div>
  </div>

  <button onclick="moonCloseSave()">BACK</button>
 </div>
</div>

<script id="moon-save-screen-script">
function moonOpenSave(){
 const screen=document.getElementById('moonSaveScreen');
 screen.style.display='flex';
 moonRefreshSaveSlots();
}
function moonCloseSave(){
 document.getElementById('moonSaveScreen').style.display='none';
}
function moonRefreshSaveSlots(){
 for(let i=1;i<=2;i++){
  const raw=localStorage.getItem('moonSaveSlot'+i);
  const el=document.getElementById('moonSlotInfo'+i);
  if(!raw){el.textContent='EMPTY SLOT';continue;}
  try{
   const d=JSON.parse(raw);
   el.textContent='Saved: '+(d.savedAt||'Unknown')+
    ' | Score: '+(d.score||0)+
    ' | Lives: '+(d.player?.lives ?? '?');
  }catch(e){el.textContent='Save data unavailable';}
 }
}
function moonDoSave(slot){
 if(typeof window.moonSaveToSlot!=='function'){
  alert('Save system is not ready.');
  return;
 }
 if(window.moonSaveToSlot(slot)){
  moonRefreshSaveSlots();
  alert('GAME SAVED TO SLOT '+slot);
 }else{
  alert('Could not save game.');
 }
}
function moonDoLoad(slot){
 if(typeof window.moonLoadFromSlot!=='function'){
  alert('Load system is not ready.');
  return;
 }
 if(window.moonLoadFromSlot(slot)){
  moonCloseSave();
  alert('GAME LOADED');
 }else{
  alert('This save slot is empty or damaged.');
 }
}
function moonConnectSaveButton(){
 const buttons=[...document.querySelectorAll('button')];

 buttons.forEach(b=>{
  const label=(b.textContent||'').trim().toUpperCase();
  if(/^(CONTINUE|NEW STORY|START STORY CINEMATIC|CONTINUE CAMPAIGN|NEW GAME)$/.test(label)){
   b.remove();
  }
  if(label==='SAVE GAME'){
   b.onclick=moonOpenSave;
   b.removeAttribute('onclick');
   b.addEventListener('click',moonOpenSave);
  }
 });
}
if(document.readyState==='loading'){
 document.addEventListener('DOMContentLoaded',moonConnectSaveButton);
}else{
 moonConnectSaveButton();
}
setTimeout(moonConnectSaveButton,1000);
</script>
"""

if 'moonSaveScreen' not in s:
    s = s.replace("</body>", ui + "\n</body>", 1)

html.write_text(s)
engine.write_text(g)

print("Save Game با دو اسلات اضافه شد.")
print("دکمه‌های داستان و ادامه از منوی اصلی حذف شدند.")
print("نسخه پشتیبان ساخته شد.")
