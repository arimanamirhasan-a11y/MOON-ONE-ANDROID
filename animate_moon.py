from pathlib import Path

p = Path("app/src/main/assets/game/cutscenes.js")
s = p.read_text()

if "let cinematicFrame = 0;" in s:
    print("Animation already installed.")
    raise SystemExit

s = s.replace("let index = 0;", "let index = 0;\n  let cinematicFrame = 0;")
s = s.replace("const x=(i*137)%960;", "const x=(i*137 + cinematicFrame*(i%3+1))%960;")
s = s.replace("ctx.rotate(-0.2);", "ctx.rotate(-0.2 + Math.sin(cinematicFrame*0.015)*0.12);")
s = s.replace("astronaut(475,330);", "astronaut(475,330 + Math.round(Math.sin(cinematicFrame*0.08)*5));")

s = s.replace(
    "astronaut(250,360);\n    shadow(700,360);",
    "astronaut(250,360 + Math.round(Math.sin(cinematicFrame*0.08)*4));\n    shadow(700,360 + Math.round(Math.sin(cinematicFrame*0.06)*3));"
)
s = s.replace(
    "astronaut(230,360);\n    shadow(700,360);",
    "astronaut(230,360 + Math.round(Math.sin(cinematicFrame*0.08)*4));\n    shadow(700,360 + Math.round(Math.sin(cinematicFrame*0.06)*3));"
)
s = s.replace(
    "astronaut(280,370);\n    shadow(610,370);",
    "astronaut(280,370 + Math.round(Math.sin(cinematicFrame*0.08)*4));\n    shadow(610,370 + Math.round(Math.sin(cinematicFrame*0.06)*3));"
)

old = '''  function render() {
    if(!overlay) return;
    ctx.clearRect(0,0,960,540);
    scenes[index].draw();
    document.getElementById("cutTitle").textContent=scenes[index].title;
    document.getElementById("cutText").textContent=scenes[index].text;
    document.getElementById("cutCount").textContent=(index+1)+" / "+scenes.length;
  }
'''

new = '''  function render() {
    if(!overlay) return;
    document.getElementById("cutTitle").textContent=scenes[index].title;
    document.getElementById("cutText").textContent=scenes[index].text;
    document.getElementById("cutCount").textContent=(index+1)+" / "+scenes.length;
    drawFrame();
  }

  function drawFrame() {
    if(!overlay) return;
    ctx.clearRect(0,0,960,540);
    scenes[index].draw();
  }

  function animateCinematic() {
    if(!overlay) return;
    cinematicFrame++;
    drawFrame();
    requestAnimationFrame(animateCinematic);
  }
'''

if old not in s:
    print("Render function not found. No changes made.")
    raise SystemExit

s = s.replace(old, new)
s = s.replace(
    "    render();\n\n    overlay.querySelector",
    "    render();\n    requestAnimationFrame(animateCinematic);\n\n    overlay.querySelector"
)

p.write_text(s)
print("PIXEL CINEMATIC ANIMATION INSTALLED")
