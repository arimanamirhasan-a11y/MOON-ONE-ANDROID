from pathlib import Path
import re

base = Path("app/src/main")
manifest = base / "AndroidManifest.xml"
html = base / "assets/index.html"
cut = base / "assets/game/cutscenes.js"

for p in (manifest, html, cut):
    if not p.exists():
        raise SystemExit(f"فایل پیدا نشد: {p}")

# پشتیبان
for p in (manifest, html, cut):
    backup = p.with_name(p.name + ".before_upgrade")
    if not backup.exists():
        backup.write_text(p.read_text())

# 1) حالت افقی اندروید
m = manifest.read_text()
if 'android:screenOrientation=' not in m:
    m, n = re.subn(
        r'(<activity\b)',
        r'\1 android:screenOrientation="landscape"',
        m, count=1
    )
    if n == 0:
        raise SystemExit("تگ activity در Manifest پیدا نشد.")
manifest.write_text(m)

# 2) سینمایی: خواندن دیالوگ‌ها با صدای انگلیسی
s = cut.read_text()
if "MOON_CINEMA_VOICE" not in s:
    voice = r'''
  // MOON_CINEMA_VOICE
  let moonVoiceObserver = null;

  function moonSpeakDialogue(text) {
    if (!("speechSynthesis" in window) || !text) return;
    window.speechSynthesis.cancel();

    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = "en-US";
    utterance.rate = 0.88;
    utterance.pitch = 0.92;
    utterance.volume = 1;
    window.speechSynthesis.speak(utterance);
  }

  function moonWatchDialogue() {
    const textNode = overlay && overlay.querySelector("#cutText");
    if (!textNode) return;

    if (moonVoiceObserver) moonVoiceObserver.disconnect();
    moonVoiceObserver = new MutationObserver(() => {
      moonSpeakDialogue(textNode.textContent);
    });
    moonVoiceObserver.observe(textNode, {
      childList: true, characterData: true, subtree: true
    });
    moonSpeakDialogue(textNode.textContent);
  }
'''
    # افزودن توابع قبل از close
    marker = "  function close() {"
    if marker not in s:
        raise SystemExit("تابع close در cutscenes.js پیدا نشد.")
    s = s.replace(marker, voice + "\n" + marker, 1)

    s = s.replace(
        "  function close() {\n    clearInterval(timer);",
        """  function close() {
    if (moonVoiceObserver) moonVoiceObserver.disconnect();
    if ("speechSynthesis" in window) window.speechSynthesis.cancel();
    clearInterval(timer);""",
        1
    )

    # بعد از ساخت سینمایی، مشاهده دیالوگ فعال شود
    s = s.replace(
        "    render();\n    requestAnimationFrame(animateCinematic);",
        "    render();\n    moonWatchDialogue();\n    requestAnimationFrame(animateCinematic);",
        1
    )

    # بعد از هر NEXT متن جدید خوانده شود
    s = s.replace(
        "if(index<scenes.length-1){index++;render();}",
        "if(index<scenes.length-1){index++;render();moonWatchDialogue();}",
        1
    )
    cut.write_text(s)

# 3) رابط کنترل موسیقی، تمام صفحه و اندازه مناسب موبایل
h = html.read_text()
if "MOON_ONE_MOBILE_UPGRADE" not in h:
    addition = r"""
<style id="MOON_ONE_MOBILE_UPGRADE">
html, body { margin:0; }
#moonAdventure {
  display:block;
  width:100%;
  max-width:100%;
  height:auto;
  max-height:68vh;
  object-fit:contain;
  margin:auto;
  image-rendering:pixelated;
}
.touchBtn {
  min-width:48px !important;
  min-height:42px !important;
  padding:7px 12px !important;
  font-size:14px !important;
}
#moonAudioTools {
  display:flex;
  align-items:center;
  justify-content:center;
  flex-wrap:wrap;
  gap:9px;
  margin:8px auto;
  padding:8px;
  color:white;
  font-family:monospace;
}
#moonAudioTools button {
  padding:9px 13px;
  color:white;
  background:#17345c;
  border:2px solid #70dfff;
  border-radius:8px;
  font-weight:bold;
}
#moonAudioTools input { width:95px; }
#moonCinema {
  overflow:auto;
}
@media (orientation:landscape) {
  #moonAdventure { max-height:65vh; }
}
</style>

<div id="moonAudioTools">
  <button id="moonMusicToggle">MUSIC: OFF</button>
  <label>Music <input id="moonMusicLevel" type="range" min="0" max="100" value="60"></label>
  <button id="moonFullScreen">FULL SCREEN</button>
</div>

<script>
(function(){
  const music = document.getElementById("moonMusic");
  const toggle = document.getElementById("moonMusicToggle");
  const volume = document.getElementById("moonMusicLevel");
  const full = document.getElementById("moonFullScreen");

  let playing = false;

  if (music) {
    music.loop = true;
    music.volume = 0.6;
    music.pause();
  }

  toggle.onclick = async function(){
    if (!music) {
      toggle.textContent = "MUSIC FILE NOT FOUND";
      return;
    }
    try {
      if (!playing) {
        await music.play();
        playing = true;
        toggle.textContent = "MUSIC: ON";
      } else {
        music.pause();
        playing = false;
        toggle.textContent = "MUSIC: OFF";
      }
    } catch(e) {
      toggle.textContent = "TAP TO PLAY";
    }
  };

  volume.oninput = function(){
    if (music) music.volume = Number(volume.value) / 100;
  };

  full.onclick = async function(){
    try {
      if (!document.fullscreenElement) {
        await document.documentElement.requestFullscreen();
        if (screen.orientation && screen.orientation.lock) {
          await screen.orientation.lock("landscape").catch(()=>{});
        }
        full.textContent = "EXIT FULL";
      } else {
        await document.exitFullscreen();
        full.textContent = "FULL SCREEN";
      }
    } catch(e) {
      full.textContent = "ROTATE PHONE";
    }
  };

  document.addEventListener("fullscreenchange", function(){
    if (!document.fullscreenElement) full.textContent = "FULL SCREEN";
  });

  // حذف انتخاب سیاره و منوی مراحل؛ دنیای فعلی حفظ می‌شود
  document.querySelectorAll("button").forEach(function(b){
    const t = (b.textContent || "").trim().toLowerCase();
    if (t.includes("stages - select planet") ||
        t.includes("select world") ||
        t.includes("select planet")) {
      b.style.display = "none";
    }
  });
})();
</script>
"""
    h = h.replace("</body>", addition + "\n</body>")
    html.write_text(h)

print("ارتقای MOON ONE انجام شد.")
print("حالت افقی، کنترل موسیقی، تمام‌صفحه و صدای دیالوگ اضافه شد.")
print("نسخه پشتیبان فایل‌ها نیز ساخته شد.")
