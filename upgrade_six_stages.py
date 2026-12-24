from pathlib import Path
import re

game = Path("app/src/main/assets/game/game-engine.js")
html = Path("app/src/main/assets/index.html")

s = game.read_text()
h = html.read_text()

# Backup
game.with_suffix(".before-six.js").write_text(s)
html.with_suffix(".before-six.html").write_text(h)

# Stage configurations
insert = r"""
// MOON ONE: SIX WORLDS
const MOON_WORLDS = {
 Earth: {
  sky:'#071b38', ground:'#286b55', rock:'#398b68',
  star:'#ffffff', planet:'#247ed1', hazard:'#ffcf45',
  length:4300
 },
 Moon: {
  sky:'#080d20', ground:'#777d91', rock:'#a4a9b8',
  star:'#dceaff', planet:'#b5bfd2', hazard:'#ff654f',
  length:4500
 },
 Saturn: {
  sky:'#06102b', ground:'#344c88', rock:'#5574b7',
  star:'#7adfff', planet:'#176bd0', hazard:'#ffb347',
  length:4700
 },
 Asteroids: {
  sky:'#090719', ground:'#55506e', rock:'#89809d',
  star:'#ffffff', planet:'#8a66b8', hazard:'#ff553e',
  length:4800
 },
 Mars: {
  sky:'#260c12', ground:'#873c32', rock:'#bd6250',
  star:'#ffe1c9', planet:'#d84d35', hazard:'#ffce55',
  length:4600
 },
 "Deep Space": {
  sky:'#030313', ground:'#29264d', rock:'#514a83',
  star:'#b8aaff', planet:'#704bd0', hazard:'#ff4fbd',
  length:5000
 }
};

let moonCurrentWorld = 'Saturn';

function moonBuildWorld(name){
 const world = MOON_WORLDS[name];
 if(!world) return;

 moonCurrentWorld = name;
 localStorage.setItem('moonSelectedStage', name);

 camera = 0;
 frame = 0;
 score = 0;
 crystalsFound = 0;
 gameOver = false;
 finished = false;

 player.x = 80;
 player.y = 390;
 player.vx = 0;
 player.vy = 0;
 player.lives = 5;
 player.grounded = false;

 platforms.length = 0;
 crystals.length = 0;
 enemies.length = 0;
 hazards.length = 0;
 bullets.length = 0;
 coins.length = 0;

 const length = world.length;

 // Main ground with gaps
 for(let x=0; x<length; x+=520){
   platforms.push({
     x:x, y:455, w:360, h:120
   });
 }

 // Floating platforms
 for(let i=0;i<17;i++){
   const x=300+i*255;
   const y=360-(i%4)*48;
   platforms.push({x,y,w:130+(i%3)*35,h:25});
 }

 // Crystals and coins
 for(let i=0;i<25;i++){
   crystals.push({
     x:230+i*175,
     y:300-(i%4)*35,
     taken:false
   });
   coins.push({
     x:390+i*160,
     y:260-(i%3)*30,
     taken:false
   });
 }

 // Enemies
 for(let i=0;i<12;i++){
   const x=650+i*330;
   enemies.push({
     x,y:390-(i%3)*40,dir:i%2?1:-1,
     min:x-55,max:x+55
   });
 }

 // Hazards
 for(let i=0;i<11;i++){
   hazards.push({
     x:500+i*390,y:435,w:55,h:20
   });
 }

 document.title = 'MOON ONE - '+name;
}

window.moonStartStage = function(name){
 moonBuildWorld(name);
};

window.moonOpenStages = function(){
 const menu=document.getElementById('moonStageMenu');
 if(menu) menu.style.display='block';
 const adventure=document.getElementById('adventure');
 if(adventure) adventure.style.display='none';
 window.scrollTo(0,0);
};
"""

if "MOON ONE: SIX WORLDS" not in s:
    marker = "function sound("
    pos = s.find(marker)
    if pos < 0:
        raise SystemExit("Could not find sound() in game engine")
    s = s[:pos] + insert + "\n" + s[pos:]

# Theme background: use world colors
old = "ctx.fillStyle='#020817';"
if old in s:
    s = s.replace(old, "ctx.fillStyle=(MOON_WORLDS[moonCurrentWorld]||MOON_WORLDS.Saturn).sky;", 1)

# Theme platform colors
s = s.replace("ctx.fillStyle='#303c73';",
              "ctx.fillStyle=(MOON_WORLDS[moonCurrentWorld]||MOON_WORLDS.Saturn).rock;")
s = s.replace("ctx.fillStyle='#286ad8';",
              "ctx.fillStyle=(MOON_WORLDS[moonCurrentWorld]||MOON_WORLDS.Saturn).planet;")

# Stage complete message
s = s.replace("'STAGE COMPLETE!'", "'WORLD COMPLETE: '+moonCurrentWorld.toUpperCase()+'!'")

game.write_text(s)

# Add a visible stage menu if it is missing
if 'id="moonStageMenu"' not in h:
    menu = """
<section id="moonStageMenu" style="display:none;max-width:1100px;margin:15px auto;padding:18px;background:#071329;color:white;text-align:center;border:2px solid #55dfff;border-radius:16px">
<h2>SELECT YOUR WORLD</h2>
<div style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px">
"""
    for name, icon in [
      ("Earth","🌍"),("Moon","🌕"),("Saturn","🪐"),
      ("Asteroids","☄️"),("Mars","🔴"),("Deep Space","🌌")
    ]:
      menu += f'<button onclick="moonChooseStage({name!r})" style="padding:18px;background:#123d70;color:white;border:2px solid #55dfff;border-radius:12px;font-size:18px">{icon} {name.upper()}</button>'
    menu += """
</div>
<button onclick="document.getElementById('moonStageMenu').style.display='none';show('adventure')" style="margin-top:15px;padding:12px">BACK</button>
</section>
<script>
function moonChooseStage(name){
 document.getElementById('moonStageMenu').style.display='none';
 show('adventure');
 if(window.moonStartStage) window.moonStartStage(name);
}
</script>
"""
    pos = h.find('<section id="adventure"')
    if pos < 0:
      raise SystemExit("Could not find adventure section in HTML")
    h = h[:pos] + menu + h[pos:]

# Make stage button open the menu
if 'onclick="moonOpenStages()"' not in h:
    pos = h.find('<section id="adventure"')
    h = h[:pos] + '<button onclick="moonOpenStages()" style="display:block;margin:12px auto;padding:15px 25px;background:#123d70;color:white;border:2px solid #55dfff;border-radius:12px;font-size:19px">🪐 SELECT WORLD</button>\n' + h[pos:]

html.write_text(h)
print("SUCCESS: Six world maps and stage selector installed.")
print("Backup files created.")
