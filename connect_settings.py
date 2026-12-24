from pathlib import Path

p = Path("app/src/main/assets/game/game-engine.js")
s = p.read_text()

if "MOON ADVENTURE SETTINGS" in s:
    print("Settings connection already exists.")
    raise SystemExit

insert = r"""
// MOON ADVENTURE SETTINGS
const moonConfig = {
  suit: localStorage.getItem('moon_adventureSuit') || '#e8f5ff',
  laser: localStorage.getItem('moon_adventureLaser') || '#55f6ff',
  crystal: localStorage.getItem('moon_adventureCrystal') || '#55f6ff',
  sound: Number(localStorage.getItem('moon_adventureSound') ?? 70)
};

let moonStepSoundAt = 0;
let moonAudio = null;

function moonPlayStepSound(){
  if(moonConfig.sound <= 0) return;
  const now = performance.now();
  if(now - moonStepSoundAt < 320) return;
  moonStepSoundAt = now;

  try {
    const Audio = window.AudioContext || window.webkitAudioContext;
    if(!Audio) return;
    if(!moonAudio) moonAudio = new Audio();
    if(moonAudio.state === 'suspended') moonAudio.resume();

    const osc = moonAudio.createOscillator();
    const gain = moonAudio.createGain();
    osc.type = 'square';
    osc.frequency.value = 105;
    gain.gain.value = (moonConfig.sound / 100) * 0.035;
    osc.connect(gain);
    gain.connect(moonAudio.destination);
    osc.start();
    osc.stop(moonAudio.currentTime + 0.045);
  } catch(e) {}
}

window.addEventListener('storage', e => {
  if(e.key === 'moon_adventureSuit') moonConfig.suit = e.newValue;
  if(e.key === 'moon_adventureLaser') moonConfig.laser = e.newValue;
  if(e.key === 'moon_adventureCrystal') moonConfig.crystal = e.newValue;
  if(e.key === 'moon_adventureSound') moonConfig.sound = Number(e.newValue || 0);
});
"""

# Insert settings after canvas context is initialized
needle = "const ctx = canvas.getContext('2d');"
if needle in s:
    s = s.replace(needle, needle + "\n" + insert, 1)
else:
    # Try common compact formatting
    needle = "const ctx=canvas.getContext('2d');"
    if needle in s:
        s = s.replace(needle, needle + "\n" + insert, 1)
    else:
        print("Could not find canvas context. No changes made.")
        raise SystemExit

# Apply suit color to common astronaut drawing fills
s = s.replace("rect(player.x-camera,player.y,player.w,player.h,'#e8f5ff')",
              "rect(player.x-camera,player.y,player.w,player.h,moonConfig.suit)")
s = s.replace("ctx.fillStyle='#55f6ff';\n    ctx.fillRect(x-camera,y,12,22);",
              "ctx.fillStyle=moonConfig.crystal;\n    ctx.fillRect(x-camera,y,12,22);")
s = s.replace("ctx.fillStyle = '#55f6ff';", "ctx.fillStyle = moonConfig.laser;")
s = s.replace("ctx.fillStyle='#55f6ff';", "ctx.fillStyle=moonConfig.laser;")

# Play a step sound while moving on the ground
needle = "player.grounded"
if needle in s:
    s = s.replace(
        "if(player.grounded){",
        "if(player.grounded){\n    if(keys.ArrowLeft || keys.ArrowRight || keys.KeyA || keys.KeyD) moonPlayStepSound();",
        1
    )

p.write_text(s)
print("SETTINGS ENGINE PATCH APPLIED")
