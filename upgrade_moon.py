from pathlib import Path
import shutil
from datetime import datetime

f = Path("app/src/main/assets/index.html")
s = f.read_text(encoding="utf-8")

backup = f.with_name(
    "index.html.backup-" + datetime.now().strftime("%Y%m%d-%H%M%S")
)
shutil.copy2(f, backup)

changes = []

def replace_once(old, new, label):
    global s
    if old not in s:
        raise SystemExit("خطا: محل تغییر پیدا نشد: " + label)
    s = s.replace(old, new, 1)
    changes.append(label)

replace_once(
    "</head>",
    """
<style>
#moonLoading {
 position:fixed; inset:0; z-index:99999;
 display:flex; align-items:center; justify-content:center;
 background:radial-gradient(circle,#18285b,#030611 75%);
 color:white; font-family:Arial; text-align:center;
}
#moonLoading .loader-content {width:80%;max-width:420px}
#moonLoading h1 {letter-spacing:7px;color:#a8eaff}
#moonLoading .load-track {
 height:12px;background:#202d50;border-radius:20px;
 overflow:hidden;margin:25px 0;
}
#moonLoadBar {
 width:0;height:100%;
 background:linear-gradient(90deg,#397dff,#8afaff);
 transition:width .15s;
}
#moonLoading.moon-hidden {
 opacity:0;visibility:hidden;transition:opacity .6s,visibility .6s;
}
#game {
 display:block;width:100%;height:auto;
 aspect-ratio:800 / 340;max-width:100%;
 image-rendering:pixelated;
}
</style>
</head>
""",
    "استایل Loading و Canvas"
)

replace_once(
    "<body>",
    """<body>
<div id="moonLoading">
 <div class="loader-content">
  <h1>MOON ONE</h1>
  <p>INITIALIZING GALAXY...</p>
  <div class="load-track"><div id="moonLoadBar"></div></div>
  <span id="moonLoadPercent">0%</span>
  <p>4K EDITION</p>
 </div>
</div>
""",
    "صفحه بارگذاری"
)

replace_once(
    '<canvas id="game" width="800" height="340"></canvas>',
    '<canvas id="game" width="800" height="340" style="width:100%;height:auto"></canvas>',
    "Canvas با اندازه نمایشی واکنش‌گرا"
)

replace_once(
    "function show(id){document.querySelectorAll('section').forEach(x=>x.classList.remove('active'));document.getElementById(id).classList.add('active')}",
    """function show(id){
 document.querySelectorAll('section').forEach(x=>x.classList.remove('active'));
 document.getElementById(id).classList.add('active');
 if(id==='games') requestAnimationFrame(resizeMoonCanvas);
}""",
    "منوی اصلی و تغییر صفحه"
)

replace_once(
    "function reset(){",
    """let moonLastFrameTime=0;
const MOON_FRAME_INTERVAL=1000/60;

function resizeMoonCanvas(){
 const rect=cv.getBoundingClientRect();
 if(!rect.width) return;
 const dpr=window.devicePixelRatio||1;
 const scale=Math.min(4.8,Math.max(1,rect.width*dpr/800));
 const w=Math.round(800*scale);
 const h=Math.round(340*scale);
 if(cv.width!==w || cv.height!==h){
  cv.width=w;
  cv.height=h;
 }
 ctx.setTransform(scale,0,0,scale,0,0);
}

window.addEventListener('resize',resizeMoonCanvas);

function reset(){""",
    "رندر با وضوح بالا"
)

replace_once(
    "function start(){reset();active=true;loop()}",
    "function start(){reset();active=true;moonLastFrameTime=0;requestAnimationFrame(loop)}",
    "شروع بازی با زمان‌بندی ۶۰ فریم"
)

replace_once(
    "function loop(){\nif(!active)return;frame++;",
    """function loop(timestamp=0){
if(!active)return;
if(timestamp && timestamp-moonLastFrameTime<MOON_FRAME_INTERVAL){
 requestAnimationFrame(loop);
 return;
}
if(timestamp) moonLastFrameTime=timestamp;
frame++;""",
    "محدودکننده ۶۰ FPS"
)

replace_once(
    "reset();\n</script>",
    """reset();

(function(){
 const overlay=document.getElementById('moonLoading');
 const bar=document.getElementById('moonLoadBar');
 const percent=document.getElementById('moonLoadPercent');
 let progress=0;

 const ticker=setInterval(()=>{
  progress=Math.min(90,progress+5);
  bar.style.width=progress+'%';
  percent.textContent=progress+'%';
 },45);

 window.addEventListener('load',()=>{
  clearInterval(ticker);
  bar.style.width='100%';
  percent.textContent='100%';
  setTimeout(()=>{
   overlay.classList.add('moon-hidden');
   setTimeout(()=>overlay.remove(),700);
  },350);
 },{once:true});
})();

</script>""",
    "نمایش و پایان Loading"
)

f.write_text(s, encoding="utf-8")
print("MOON ONE UPGRADE SUCCESS")
print("Backup:", backup)
for item in changes:
    print("+", item)
