from pathlib import Path

p = Path("app/src/main/assets/index.html")
s = p.read_text()

start = s.find('<section id="home"')
end = s.find('</section>', start)

if start < 0 or end < 0:
    print("ERROR: Home section not found")
    raise SystemExit

end += len('</section>')

menu = """
<section id="home" class="active">
<style>
#home{position:relative;max-width:1100px;min-height:580px;margin:15px auto;padding:25px;overflow:hidden;background:radial-gradient(ellipse at 75% 35%,#263d78,#101936 45%,#050817 80%);border:1px solid #536b9a;border-radius:22px}
#saturn{position:absolute;width:300px;height:300px;right:7%;top:90px;border-radius:50%;background:radial-gradient(circle at 35% 30%,#fff0bd,#d7a45e 40%,#95603f 75%);box-shadow:0 0 55px #e9b86c88}
#saturn:before{content:"";position:absolute;width:430px;height:90px;left:-65px;top:105px;border:18px solid #d6bd91;border-radius:50%;transform:rotate(-17deg)}
#menuContent{position:relative;z-index:2;text-align:left;padding:30px 4%}
#menuContent h1{font-size:clamp(32px,6vw,58px);letter-spacing:4px;color:#e8f5ff;text-shadow:0 0 18px #42cfff}
.moonMenuBtn{display:block;width:220px;max-width:80%;margin:13px 0;padding:15px;border-radius:12px;border:1px solid #75eaff;background:linear-gradient(100deg,#123b70,#17224a);color:white;font-size:17px;font-weight:bold}
#moonStory,#moonSettings{display:none;position:relative;z-index:3;margin:18px auto;padding:20px;max-width:650px;background:#08132bea;border:1px solid #55dfff;border-radius:16px;text-align:left;color:white}
#moonSettings select{margin:8px;padding:8px;background:#172d59;color:white}
#moonSettings input{width:100%}
@media(max-width:600px){#saturn{width:210px;height:210px;right:-60px;top:120px;opacity:.7}#menuContent{padding:20px 2%}}
</style>
<div id="saturn"></div>
<div id="menuContent">
<h1>MOON ONE</h1>
<h2>THE LAST SIGNAL</h2>
<p>A PIXEL SPACE ADVENTURE</p>
<button class="moonMenuBtn" onclick="show('adventure')">PLAY</button>
<button class="moonMenuBtn" onclick="moonToggle('moonStory')">STORY</button>
<button class="moonMenuBtn" onclick="moonToggle('moonSettings')">SETTINGS</button>
<div id="moonStory">
<h2>THE LAST SIGNAL</h2>
<p>THE ASTRONAUT travels across distant worlds to find energy for Earth.</p>
<p>THE SHADOW stands in his way, but his true purpose is hidden.</p>
<p>THE CORE is alive. It knows the truth about Earth's energy supply.</p>
<p>After 80 years, the final signal reveals a secret that changes everything.</p>
<p>The Shadow makes one final choice to protect the astronaut and Earth.</p>
<button class="moonMenuBtn" onclick="moonToggle('moonStory')">CLOSE</button>
</div>
<div id="moonSettings">
<h2>GAME SETTINGS</h2>
<label>SUIT COLOR</label>
<select id="adventureSuit"><option value="#e8f5ff">WHITE</option><option value="#269cff">BLUE</option><option value="#ed4242">RED</option><option value="#a45bff">PURPLE</option><option value="#ffc928">GOLD</option><option value="#252a35">BLACK</option></select>
<label>LASER COLOR</label>
<select id="adventureLaser"><option value="#55f6ff">CYAN</option><option value="#ff4545">RED</option><option value="#a45bff">PURPLE</option><option value="#ffc928">GOLD</option><option value="#55ff85">GREEN</option></select>
<label>CRYSTAL COLOR</label>
<select id="adventureCrystal"><option value="#55f6ff">CYAN</option><option value="#a45bff">PURPLE</option><option value="#ffc928">GOLD</option><option value="#55ff85">GREEN</option></select>
<label>GAME SOUND</label>
<input id="adventureSound" type="range" min="0" max="100" value="70">
<button class="moonMenuBtn" onclick="moonSaveSettings()">SAVE SETTINGS</button>
<button class="moonMenuBtn" onclick="moonToggle('moonSettings')">CLOSE</button>
</div>
</div>
</section>
"""

s = s[:start] + menu + s[end:]

script = """
<script>
function moonToggle(id){
 const box=document.getElementById(id);
 if(box)box.style.display=box.style.display==='block'?'none':'block';
}
function moonSaveSettings(){
 ['adventureSuit','adventureLaser','adventureCrystal','adventureSound'].forEach(id=>{
  const el=document.getElementById(id);
  if(el)localStorage.setItem('moon_'+id,el.value);
 });
 alert('SETTINGS SAVED');
}
document.addEventListener('DOMContentLoaded',()=>{
 ['adventureSuit','adventureLaser','adventureCrystal','adventureSound'].forEach(id=>{
  const el=document.getElementById(id);
  const value=localStorage.getItem('moon_'+id);
  if(el&&value!==null)el.value=value;
 });
});
</script>
"""

if 'function moonSaveSettings()' not in s:
    s=s.replace('</body>',script+'\\n</body>')

p.write_text(s)
print("MOON ONE SATURN MENU INSTALLED")
