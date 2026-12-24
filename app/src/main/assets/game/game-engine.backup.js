(() => {
'use strict';

const canvas = document.getElementById('moonAdventure');
if (!canvas) return;

const ctx = canvas.getContext('2d');

// MOON ADVENTURE SETTINGS
const moonConfig = {
  suit: localStorage.getItem('moon_adventureSuit') || '#111827',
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
    if(!moonAudio) { const AudioContextClass = window.AudioContext || window.webkitAudioContext; if(!AudioContextClass) return; moonAudio = new AudioContextClass(); }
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

const W = 960;
const H = 540;

canvas.width = W;
canvas.height = H;

const keys = {};
let camera = 0;
let frame = 0;
let score = 0;
let running = true;
let shots = [];
let meteors = [];
let particles = [];

const player = {
  x: 100, y: 300, w: 30, h: 48,
  vx: 0, vy: 0, speed: 4,
  grounded: false, facing: 1
};

const platforms = [
  {x:0,y:465,w:700,h:75},
  {x:760,y:420,w:240,h:120},
  {x:1080,y:465,w:400,h:75},
  {x:1570,y:400,w:280,h:140},
  {x:1940,y:465,w:650,h:75},
  {x:2700,y:420,w:350,h:120},
  {x:3100,y:465,w:700,h:75},
  {x:3900,y:390,w:350,h:150}
];

function rect(x,y,w,h,color) {
  ctx.fillStyle = color;
  ctx.fillRect(Math.round(x-camera),Math.round(y),w,h);
}

function astronaut(x,y) {
  // Preserve the original MOON ONE pixel astronaut
  const walking =
    player.grounded &&
    (keys.ArrowLeft || keys.ArrowRight || keys.KeyA || keys.KeyD);

  const step = walking ? Math.floor(frame / 7) % 2 : 0;
  const leftLeg = step ? 2 : 0;
  const rightLeg = step ? 0 : 2;

  if (walking && typeof moonPlayStepSound === 'function') {
    moonPlayStepSound();
  }

  // Original black outline and helmet
  rect(x+7,y,18,8,'#111827');
  rect(x+3,y+8,26,25,'#101827');

  // Animated legs
  rect(x+7-leftLeg,y+33,8,15,'#111827');
  rect(x+19+rightLeg,y+33,8,15,'#111827');

  // Original helmet and red visor
  rect(x+6,y+2,20,19,'#d7eaff');
  rect(x+9,y+5,15,12,'#e53955');

  // Suit and energy panel
  rect(x+7,y+22,17,18,
       typeof moonConfig !== 'undefined' ? moonConfig.suit : '#111827');
  rect(x+11,y+25,9,7,'#4deaff');

  // Original boots
  rect(x+3-leftLeg,y+43,11,5,'#64748b');
  rect(x+19+rightLeg,y+43,11,5,'#64748b');
}

function drawBackground() {
  ctx.fillStyle='#070b20';
  ctx.fillRect(0,0,W,H);

  for(let i=0;i<100;i++){
    const x=(i*173-camera*.25)%W;
    const y=(i*97)%H;
    ctx.fillStyle=i%4===0?'#64eaff':'#ffffff';
    ctx.fillRect((x+W)%W,y,2,2);
  }

  // Distant planet
  ctx.fillStyle='#342d70';
  ctx.beginPath();
  ctx.arc(760-camera*.08,140,100,0,Math.PI*2);
  ctx.fill();

  ctx.fillStyle='#6755a9';
  ctx.fillRect(650-camera*.08,130,100,9);
}

function drawWorld() {
  for(const p of platforms){
    rect(p.x,p.y,p.w,p.h,'#293b62');
    rect(p.x,p.y,p.w,8,'#58d8ed');
    for(let i=0;i<p.w;i+=35){
      rect(p.x+i,p.y+18,18,4,'#40547e');
    }
  }

  // Energy crystals
  for(let x=350;x<4200;x+=300){
    const y=390+Math.sin(frame*.05+x)*9;
    ctx.fillStyle=moonConfig.crystal;
    ctx.fillRect(x-camera,y,12,22);
    ctx.fillStyle='#d9ffff';
    ctx.fillRect(x+4-camera,y+4,4,8);
  }
}

function fire() {
  shots.push({
    x:player.x+player.w,
    y:player.y+22,
    vx:9*player.facing
  });
}

function drawShots() {
  for(const s of shots){
    s.x+=s.vx;
    rect(s.x,s.y,18,5,'#ff424e');
    rect(s.x+3,s.y-2,10,9,'#ffb3bb');
  }
  shots=shots.filter(s=>s.x>camera-50&&s.x<camera+W+50);
}

function spawnMeteor() {
  meteors.push({
    x:camera+W+30,
    y:80+Math.random()*240,
    vx:-(3+Math.random()*3),
    size:12+Math.random()*13
  });
}

function drawMeteors() {
  for(const m of meteors){
    m.x+=m.vx;
    rect(m.x,m.y,m.size,m.size,'#b87953');
    rect(m.x+4,m.y+3,m.size/2,4,'#f2b17b');
  }
  meteors=meteors.filter(m=>m.x>camera-100);
}

function drawHUD() {
  ctx.fillStyle='#ffffff';
  ctx.font='bold 20px monospace';
  ctx.fillText('MOON ONE',25,35);
  ctx.fillText('ENERGY: '+score,25,65);
  ctx.fillText('MISSION: FIND THE SIGNAL',620,35);
}

function update() {
  if(keys.ArrowRight || keys.KeyD){
    player.vx=player.speed;
    player.facing=1;
  } else if(keys.ArrowLeft || keys.KeyA){
    player.vx=-player.speed;
    player.facing=-1;
  } else {
    player.vx=0;
  }

  player.x+=player.vx;

  if((keys.Space||keys.ArrowUp||keys.KeyW)&&player.grounded){
    player.vy=-12;
    player.grounded=false;
  }

  player.vy+=0.55;
  player.y+=player.vy;
  player.grounded=false;

  for(const p of platforms){
    if(player.x+player.w>p.x &&
       player.x<p.x+p.w &&
       player.y+player.h>=p.y &&
       player.y+player.h<=p.y+20 &&
       player.vy>=0){
      player.y=p.y-player.h;
      player.vy=0;
      player.grounded=true;
    }
  }

  if(player.y>H+100){
    player.x=100;
    player.y=300;
    player.vy=0;
  }

  camera=Math.max(0,Math.min(player.x-300,3400));

  if(frame%100===0) spawnMeteor();

  for(const m of meteors){
    if(player.x+player.w>m.x&&player.x<m.x+m.size&&
       player.y+player.h>m.y&&player.y<m.y+m.size){
      player.x=Math.max(0,player.x-45);
    }
  }

  for(const s of shots){
    for(const m of meteors){
      if(s.x<m.x+m.size&&s.x+18>m.x&&
         s.y<m.y+m.size&&s.y+5>m.y){
        m.x=-1000;
        s.x=100000;
        score+=5;
      }
    }
  }
}

function draw() {
  drawBackground();
  drawWorld();
  drawMeteors();
  drawShots();
  astronaut(player.x,player.y);
  drawHUD();
}

function loop() {
  if(!running)return;
  frame++;
  update();
  draw();
  requestAnimationFrame(loop);
}

window.addEventListener('keydown',e=>{
  keys[e.code]=true;
  if(['Space','ArrowUp','ArrowDown','ArrowLeft','ArrowRight'].includes(e.code)){
    e.preventDefault();
  }
  if(e.code==='KeyF')fire();
});

window.addEventListener('keyup',e=>keys[e.code]=false);


document.querySelectorAll('.touchBtn[data-key]').forEach(btn=>{
  const key=btn.dataset.key;
  btn.addEventListener('pointerdown',e=>{
    e.preventDefault();
    keys[key]=true;
    if(key==='Space' && player.grounded){
      player.vy=-12;
      player.grounded=false;
    }
  });
  const release=()=>{
    keys[key]=false;
  };
  btn.addEventListener('pointerup',release);
  btn.addEventListener('pointercancel',release);
  btn.addEventListener('lostpointercapture',release);
});

const laserButton=document.getElementById('laserTouch');
if(laserButton){
  laserButton.addEventListener('pointerdown',e=>{
    e.preventDefault();
    fire();
  });
}

canvas.addEventListener('pointerdown',e=>{
  const r=canvas.getBoundingClientRect();
  const x=e.clientX-r.left;
  if(x>r.width*.7)fire();
  else if(x<r.width*.3)keys.ArrowLeft=true;
  else keys.ArrowRight=true;
});

canvas.addEventListener('pointerup',()=>{
  keys.ArrowLeft=false;
  keys.ArrowRight=false;
});

loop();
})();
