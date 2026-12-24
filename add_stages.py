from pathlib import Path

p = Path("app/src/main/assets/index.html")
s = p.read_text()

if 'id="moonStageMenu"' in s:
    print("Stage menu already exists.")
    raise SystemExit

menu = """
<section id="moonStageMenu" style="
display:none;max-width:1100px;margin:18px auto;padding:18px;
background:#071329;border:2px solid #2878c8;border-radius:16px;
color:white;text-align:center">
<h2 style="color:#65dfff">SELECT YOUR PLANET</h2>
<p>Choose a world to explore</p>
<div style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px">
<button onclick="moonChooseStage('Earth')" class="moonStage">🌍 EARTH</button>
<button onclick="moonChooseStage('Moon')" class="moonStage">🌕 MOON</button>
<button onclick="moonChooseStage('Saturn')" class="moonStage">🪐 SATURN</button>
<button onclick="moonChooseStage('Asteroids')" class="moonStage">☄️ ASTEROIDS</button>
<button onclick="moonChooseStage('Mars')" class="moonStage">🔴 MARS</button>
<button onclick="moonChooseStage('Deep Space')" class="moonStage">🌌 DEEP SPACE</button>
</div>
<button onclick="document.getElementById('moonStageMenu').style.display='none';show('adventure')"
style="margin-top:16px;padding:12px 25px">BACK TO GAME</button>
</section>
<style>
.moonStage{
min-height:90px;background:#102b50;color:white;
border:2px solid #398acb;border-radius:12px;
font-size:18px;font-weight:bold;touch-action:manipulation
}
.moonStage:active{background:#087da8}
</style>
<script>
function moonChooseStage(name){
 localStorage.setItem('moonSelectedStage',name);
 document.getElementById('moonStageMenu').style.display='none';
 show('adventure');
 if(typeof window.moonStartStage==='function'){
   window.moonStartStage(name);
 }else{
   alert(name+' selected. Stage engine connection is next.');
 }
}
function moonOpenStages(){
 document.getElementById('moonStageMenu').style.display='block';
 document.getElementById('adventure').style.display='none';
 window.scrollTo(0,0);
}
</script>
"""

pos = s.find('<section id="adventure"')
if pos < 0:
    print("ERROR: adventure section not found")
    raise SystemExit(1)

s = s[:pos] + menu + "\n" + s[pos:]
p.write_text(s)
print("Six-stage selection menu added.")
