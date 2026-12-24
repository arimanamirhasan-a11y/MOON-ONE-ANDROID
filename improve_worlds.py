from pathlib import Path

p = Path("app/src/main/assets/game/game-engine.js")
s = p.read_text()

if "MOON_DISTINCT_PLANETS" not in s:
    code = r"""
// MOON_DISTINCT_PLANETS
function moonDrawPlanetWorld(ctx, cameraX, worldName) {
 const W = canvas.width, H = canvas.height;
 ctx.save();

 if(worldName === "Mars") {
   ctx.fillStyle="#a83e28";
   for(let i=0;i<18;i++){
     let x=((i*173-cameraX*.22)%(W+180)+W+180)%(W+180)-70;
     ctx.beginPath();
     ctx.moveTo(x,H-35);
     ctx.lineTo(x+55,H-125-(i%4)*18);
     ctx.lineTo(x+115,H-35);
     ctx.fill();
   }
 } else if(worldName === "Moon") {
   ctx.fillStyle="#737b91";
   for(let i=0;i<15;i++){
     let x=((i*197-cameraX*.2)%(W+150)+W+150)%(W+150)-60;
     ctx.beginPath();
     ctx.ellipse(x,H-35,35+(i%3)*10,13,0,0,Math.PI*2);
     ctx.fill();
   }
 } else if(worldName === "Earth") {
   ctx.fillStyle="#174e38";
   for(let i=0;i<12;i++){
     let x=((i*210-cameraX*.2)%(W+150)+W+150)%(W+150)-60;
     ctx.beginPath();
     ctx.arc(x,H-40,35+(i%3)*8,Math.PI,0);
     ctx.fill();
   }
 } else if(worldName === "Saturn") {
   ctx.fillStyle="#176bd0";
   ctx.beginPath();
   ctx.ellipse(W-115,105,95,65,0,0,Math.PI*2);
   ctx.fill();
   ctx.strokeStyle="#d7b76c";
   ctx.lineWidth=13;
   ctx.beginPath();
   ctx.ellipse(W-115,105,145,28,-.2,0,Math.PI*2);
   ctx.stroke();
 }
 ctx.restore();
}
"""
    s = s.replace("(function(){", "(function(){\n" + code, 1)
    p.write_text(s)
    print("Planet scenery code added.")
else:
    print("Planet scenery already exists.")
