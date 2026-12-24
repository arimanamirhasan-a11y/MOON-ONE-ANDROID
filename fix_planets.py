from pathlib import Path

p = Path("app/src/main/assets/game/game-engine.js")
s = p.read_text()

start = s.index("function drawBackground(){")
end = s.index("function drawPlatform(p){", start)

new = r"""
function drawBackground(){
  const world = moonCurrentWorld || "Saturn";
  const palettes = {
    Saturn: ["#06102b","#176bd0","#5574b7"],
    Moon: ["#080d20","#aeb8c9","#747d91"],
    Mars: ["#260c12","#d84d35","#873c32"],
    Earth: ["#071b38","#247ed1","#286b55"],
    Asteroids: ["#090719","#8a66b8","#55506e"],
    "Deep Space": ["#030313","#704bd0","#514a83"]
  };
  const colors = palettes[world] || palettes.Saturn;

  ctx.fillStyle = colors[0];
  ctx.fillRect(0,0,W,H);

  // Stars
  for(let i=0;i<110;i++){
    let x=(i*137-camera*.18)%(W+40);
    if(x<0)x+=W+40;
    let y=(i*71)%H;
    ctx.fillStyle=i%4===0?"#62caff":"#ffffff";
    ctx.fillRect(x,y,i%5===0?3:2,i%5===0?3:2);
  }

  // Planet-specific scenery
  if(world==="Saturn"){
    ctx.save();
    ctx.translate(650-camera*.12,150);
    ctx.strokeStyle="#d6bd82";
    ctx.lineWidth=17;
    ctx.beginPath();
    ctx.ellipse(0,0,180,48,-.35,0,Math.PI*2);
    ctx.stroke();
    ctx.fillStyle="#176bd0";
    ctx.beginPath();
    ctx.arc(0,0,100,0,Math.PI*2);
    ctx.fill();
    ctx.restore();
  }

  if(world==="Mars"){
    // Large red planet
    ctx.fillStyle="#b93e2e";
    ctx.beginPath();
    ctx.arc(650-camera*.10,130,95,0,Math.PI*2);
    ctx.fill();
    ctx.fillStyle="#e8784b";
    ctx.fillRect(590-camera*.10,95,100,13);
    ctx.fillRect(620-camera*.10,145,75,12);

    // Red mountains
    for(let i=0;i<12;i++){
      let x=((i*150-camera*.25)%(W+180)+W+180)%(W+180)-70;
      ctx.fillStyle=i%2?"#873329":"#b94b35";
      ctx.beginPath();
      ctx.moveTo(x,H);
      ctx.lineTo(x+65,H-95-(i%3)*22);
      ctx.lineTo(x+135,H);
      ctx.fill();
    }
  }

  if(world==="Moon"){
    // Grey moon
    ctx.fillStyle="#b7c0d0";
    ctx.beginPath();
    ctx.arc(650-camera*.10,130,92,0,Math.PI*2);
    ctx.fill();
    ctx.fillStyle="#8994a8";
    for(let i=0;i<9;i++){
      ctx.beginPath();
      ctx.arc(600-camera*.10+(i*23)%100,95+(i*31)%90,7+(i%3)*4,0,Math.PI*2);
      ctx.fill();
    }
    // Lunar craters
    for(let i=0;i<10;i++){
      let x=((i*170-camera*.22)%(W+120)+W+120)%(W+120)-50;
      ctx.fillStyle="#777f91";
      ctx.beginPath();
      ctx.ellipse(x,H-28,28+(i%3)*8,10,0,0,Math.PI*2);
      ctx.fill();
    }
  }

  if(world==="Earth"){
    // Blue planet and green continents
    ctx.fillStyle="#247ed1";
    ctx.beginPath();
    ctx.arc(650-camera*.10,130,100,0,Math.PI*2);
    ctx.fill();
    ctx.fillStyle="#36a66a";
    ctx.fillRect(600-camera*.10,80,65,28);
    ctx.fillRect(665-camera*.10,135,42,38);
    ctx.fillRect(575-camera*.10,150,30,22);
  }

  if(world==="Asteroids" || world==="Deep Space"){
    for(let i=0;i<18;i++){
      let x=((i*113-camera*.30)%(W+100)+W+100)%(W+100);
      let y=80+(i*53)%260;
      ctx.fillStyle=colors[2];
      ctx.fillRect(x,y,30,20);
      ctx.fillRect(x+6,y-9,17,10);
      ctx.fillRect(x+12,y+18,12,8);
    }
  }

  // Distant floating rocks
  for(let i=0;i<9;i++){
    let x=((i*151-camera*.3)%(W+100)+W+100)%(W+100);
    let y=245+(i*37)%120;
    ctx.fillStyle=colors[2];
    ctx.fillRect(x,y,25,15);
    ctx.fillRect(x+5,y-7,18,8);
  }
}

"""

s = s[:start] + new + s[end:]
p.write_text(s)
print("Planet backgrounds successfully replaced.")
