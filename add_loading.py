from pathlib import Path

p = Path("app/src/main/assets/index.html")
s = p.read_text()

if 'id="moonLoading"' in s:
    print("Loading قبلاً اضافه شده است.")
    raise SystemExit

loading = r'''
<style>
#moonLoading {
 position:fixed;inset:0;z-index:100000;
 background:#03091f;color:white;
 display:flex;align-items:center;justify-content:center;
 font-family:monospace;text-align:center;
}
#moonLoading .loader-title {
 color:#65dfff;font-size:30px;
 letter-spacing:5px;text-shadow:0 0 18px #168cff;
}
#moonLoading .loader-planet {
 width:65px;height:65px;margin:25px auto;
 background:#176b9e;border:8px solid #65dfff;
 box-shadow:0 0 25px #168cff;
 animation:moonPulse 1.4s infinite alternate;
}
#moonLoading .loader-bar {
 width:220px;height:8px;background:#172d59;
 margin:22px auto;border-radius:20px;overflow:hidden;
}
#moonLoading .loader-progress {
 height:100%;width:0;background:#65dfff;
 animation:moonProgress 1.5s ease forwards;
}
#moonLoading p {color:#a9dfff;font-size:12px}
@keyframes moonPulse {
 from {transform:scale(.85);box-shadow:0 0 10px #168cff}
 to {transform:scale(1.12);box-shadow:0 0 30px #65dfff}
}
@keyframes moonProgress {to{width:100%}}
#moonLoading.hide {
 opacity:0;visibility:hidden;
 transition:opacity .5s,visibility .5s;
}
</style>

<div id="moonLoading">
 <div>
  <div class="loader-title">MOON ONE</div>
  <div class="loader-planet"></div>
  <div>PREPARING SPACE...</div>
  <div class="loader-bar"><div class="loader-progress"></div></div>
  <p>THE UNIVERSE IS WAITING</p>
 </div>
</div>

<script>
window.addEventListener('load',function(){
 setTimeout(function(){
  const loader=document.getElementById('moonLoading');
  if(loader)loader.classList.add('hide');
  setTimeout(function(){
   if(loader)loader.remove();
  },600);
 },1600);
});
</script>
'''

if "</body>" not in s:
    raise SystemExit("تگ پایان body پیدا نشد.")

s = s.replace("</body>", loading + "\n</body>", 1)
p.write_text(s)
print("صفحه Loading اضافه شد.")
