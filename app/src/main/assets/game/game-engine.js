(() => {
'use strict';

const canvas = document.getElementById('moonAdventure');
if (!canvas) return;

const ctx = canvas.getContext('2d');
const W = 960, H = 540;
canvas.width = W;
canvas.height = H;
ctx.imageSmoothingEnabled = false;

const keys = {};
let camera = 0;
let frame = 0;
let score = 0;
let crystalsFound = 0;
let gameOver = false;
let finished = false;
let audio = null;

const player = {
  x: 80, y: 390, w: 34, h: 52,
  vx: 0, vy: 0, grounded: false,
  facing: 1, lives: 5
};

const platforms = [
  {x:0,y:455,w:470,h:120},
  {x:520,y:410,w:180,h:35},
  {x:750,y:350,w:160,h:35},
  {x:970,y:430,w:250,h:100},
  {x:1290,y:365,w:170,h:35},
  {x:1530,y:300,w:190,h:35},
  {x:1800,y:420,w:240,h:100},
  {x:2130,y:355,w:190,h:35},
  {x:2390,y:290,w:180,h:35},
  {x:2650,y:420,w:240,h:100},
  {x:2970,y:350,w:190,h:35},
  {x:3250,y:285,w:190,h:35},
  {x:3530,y:420,w:650,h:120}
];

const crystals = [
  {x:300,y:405},{x:590,y:365},{x:820,y:305},
  {x:1080,y:385},{x:1350,y:320},{x:1600,y:255},
  {x:1900,y:375},{x:2200,y:310},{x:2470,y:245},
  {x:2750,y:375},{x:3030,y:305},{x:3310,y:240}
];

const coins = [];
for(let i=0;i<18;i++){
  coins.push({x:400+i*190,y:280+(i%3)*35,taken:false});
}

const hazards = [
  {x:1050,y:410,w:90,h:20},
  {x:1850,y:400,w:110,h:20},
  {x:2700,y:400,w:100,h:20}
];

const enemies = [
  {x:850,y:310,dir:1,min:770,max:900},
  {x:1650,y:250,dir:-1,min:1540,max:1690},
  {x:2500,y:240,dir:1,min:2400,max:2530}
];

const bullets = [];


// MOON ONE: SIX WORLDS
const MOON_WORLDS = {
 Earth: {
  sky:'#071b38', ground:'#286b55', rock:'#398b68',
  star:'#ffffff', planet:'#247ed1', hazard:'#ffcf45',
  length:4300
 },
 Moon: {
  sky:'#080d20', ground:'#777d91', rock:'#a4a9b8',
  star:'#dceaff', planet:'#b5bfd2', hazard:'#ff654f',
  length:4500
 },
 Saturn: {
  sky:'#06102b', ground:'#344c88', rock:'#5574b7',
  star:'#7adfff', planet:'#176bd0', hazard:'#ffb347',
  length:4700
 },
 Asteroids: {
  sky:'#090719', ground:'#55506e', rock:'#89809d',
  star:'#ffffff', planet:'#8a66b8', hazard:'#ff553e',
  length:4800
 },
 Mars: {
  sky:'#260c12', ground:'#873c32', rock:'#bd6250',
  star:'#ffe1c9', planet:'#d84d35', hazard:'#ffce55',
  length:4600
 },
 "Deep Space": {
  sky:'#030313', ground:'#29264d', rock:'#514a83',
  star:'#b8aaff', planet:'#704bd0', hazard:'#ff4fbd',
  length:5000
 }
};

let moonCurrentWorld = 'Saturn';

function moonBuildWorld(name){
 const world = MOON_WORLDS[name];
 if(!world) return;

 moonCurrentWorld = name;
 localStorage.setItem('moonSelectedStage', name);

 camera = 0;
 frame = 0;
 score = 0;
 crystalsFound = 0;
 gameOver = false;
 finished = false;

 player.x = 80;
 player.y = 390;
 player.vx = 0;
 player.vy = 0;
 player.lives = 5;
 player.grounded = false;

 platforms.length = 0;
 crystals.length = 0;
 enemies.length = 0;
 hazards.length = 0;
 bullets.length = 0;
 coins.length = 0;

 const length = world.length;

 // Main ground with gaps
 for(let x=0; x<length; x+=520){
   platforms.push({
     x:x, y:455, w:360, h:120
   });
 }

 // Floating platforms
 for(let i=0;i<17;i++){
   const x=300+i*255;
   const y=360-(i%4)*48;
   platforms.push({x,y,w:130+(i%3)*35,h:25});
 }

 // Crystals and coins
 for(let i=0;i<25;i++){
   crystals.push({
     x:230+i*175,
     y:300-(i%4)*35,
     taken:false
   });
   coins.push({
     x:390+i*160,
     y:260-(i%3)*30,
     taken:false
   });
 }

 // Enemies
 for(let i=0;i<12;i++){
   const x=650+i*330;
   enemies.push({
     x,y:390-(i%3)*40,dir:i%2?1:-1,
     min:x-55,max:x+55
   });
 }

 // Hazards
 for(let i=0;i<11;i++){
   hazards.push({
     x:500+i*390,y:435,w:55,h:20
   });
 }

 document.title = 'MOON ONE - '+name;
}

window.moonStartStage = function(name){
 moonBuildWorld(name);
};

window.moonOpenStages = function(){
 const menu=document.getElementById('moonStageMenu');
 if(menu) menu.style.display='block';
 const adventure=document.getElementById('adventure');
 if(adventure) adventure.style.display='none';
 window.scrollTo(0,0);
};


// =====================================
// MOON ONE - STORY CAMPAIGN SYSTEM
// =====================================

const MOON_STORY = [
 {id:0,name:"THE MOON",subtitle:"Find the missing energy crystals",length:4300},
 {id:1,name:"MARS",subtitle:"Search for the rocket fuel",length:4500},
 {id:2,name:"THE ROCKET",subtitle:"Prepare for launch",length:3800},
 {id:3,name:"SHADOW",subtitle:"Face the dark warrior",length:4200},
 {id:4,name:"THE LIVING CORE",subtitle:"Stop the living energy",length:5000},
 {id:5,name:"RETURN TO EARTH",subtitle:"Bring hope back home",length:4000}
];

let moonStoryStage = Number(localStorage.getItem("moonStoryStage") || 0);
let moonStoryMessage = "";
let moonStoryMessageUntil = 0;
let moonBoss = null;
let moonBossActive = false;
let moonBossDefeated = false;

function moonSaveStory(){
 localStorage.setItem("moonStoryStage",String(moonStoryStage));
 localStorage.setItem("moonStoryScore",String(score));
 localStorage.setItem("moonStoryCrystals",String(crystalsFound));
 localStorage.setItem("moonStorySaved","yes");
}

function moonStorySay(message){
 moonStoryMessage = message;
 moonStoryMessageUntil = performance.now()+3500;
}

function moonStoryContinue(){
 moonStoryStage = Math.min(5,moonStoryStage+1);
 moonSaveStory();
 moonBoss = null;
 moonBossActive = false;
 moonBossDefeated = false;

 if(typeof moonStartStage === "function"){
   const names=["Moon","Mars","Saturn","Asteroids","Mars","Earth"];
   moonStartStage(names[moonStoryStage]);
 }
 moonStorySay(MOON_STORY[moonStoryStage].name+" - "+MOON_STORY[moonStoryStage].subtitle);
}

window.moonStartCampaign = function(){
 moonStoryStage = Number(localStorage.getItem("moonStoryStage") || 0);
 moonSaveStory();
 moonStorySay(MOON_STORY[moonStoryStage].name+" - "+MOON_STORY[moonStoryStage].subtitle);
 if(typeof moonStartStage === "function"){
   const names=["Moon","Mars","Saturn","Asteroids","Mars","Earth"];
   moonStartStage(names[moonStoryStage]);
 }
};

window.moonResetCampaign = function(){
 if(!confirm("Start a new campaign? Existing story progress will be erased.")) return;
 moonStoryStage=0;
 localStorage.removeItem("moonStoryScore");
 localStorage.removeItem("moonStoryCrystals");
 moonSaveStory();
 window.moonStartCampaign();
};

function moonCreateBoss(){
 if(moonBossActive || moonBossDefeated) return;
 moonBossActive=true;
 moonBoss={
   x:camera+W-180,
   y:250,
   w:100,
   h:120,
   hp:moonStoryStage===3?180:300,
   maxHp:moonStoryStage===3?180:300,
   dir:-1,
   attack:0
 };
}

function moonUpdateBoss(){
 if(!moonBossActive || !moonBoss) return;
 moonBoss.x += moonBoss.dir*1.3;
 if(moonBoss.x<camera+W-260 || moonBoss.x>camera+W-100)
   moonBoss.dir*=-1;

 moonBoss.attack++;
 if(moonBoss.attack>180){
   moonBoss.attack=0;
   moonStorySay("BOSS ATTACK! KEEP MOVING!");
 }

 if(moonBoss.hp<=0){
   moonBossActive=false;
   moonBossDefeated=true;
   if(moonStoryStage===3){
     moonStorySay("SHADOW: The Core is waiting...");
   }else{
     moonStorySay("THE CORE IS DESTROYED. SHADOW SAVED THE WORLD.");
   }
 }
}

function moonDrawBoss(){
 if(!moonBossActive || !moonBoss) return;
 const x=moonBoss.x-camera;
 const y=moonBoss.y;

 ctx.fillStyle=moonStoryStage===3?"#080b18":"#5421a8";
 ctx.fillRect(x+15,y+15,70,90);
 ctx.fillRect(x,y+35,100,55);
 ctx.fillStyle=moonStoryStage===3?"#ff334f":"#ff54ed";
 ctx.fillRect(x+25,y+35,18,12);
 ctx.fillRect(x+58,y+35,18,12);
 ctx.fillStyle="#ffffff";
 ctx.fillRect(x+30,y+39,7,5);
 ctx.fillRect(x+63,y+39,7,5);

 ctx.fillStyle="#222";
 ctx.fillRect(W/2-160,35,320,18);
 ctx.fillStyle="#ff315e";
 ctx.fillRect(W/2-158,37,316*Math.max(0,moonBoss.hp/moonBoss.maxHp),14);
 ctx.strokeStyle="#ffffff";
 ctx.strokeRect(W/2-160,35,320,18);
 ctx.fillStyle="white";
 ctx.font="14px monospace";
 ctx.textAlign="center";
 ctx.fillText(moonStoryStage===3?"SHADOW":"THE LIVING CORE",W/2,27);
 ctx.textAlign="left";
}

function moonDrawStoryMessage(){
 if(performance.now()>moonStoryMessageUntil || !moonStoryMessage) return;
 ctx.fillStyle="#020817dd";
 ctx.fillRect(100,H-85,W-200,58);
 ctx.strokeStyle="#55dfff";
 ctx.strokeRect(100,H-85,W-200,58);
 ctx.fillStyle="white";
 ctx.font="16px monospace";
 ctx.textAlign="center";
 ctx.fillText(moonStoryMessage,W/2,H-50);
 ctx.textAlign="left";
}

function moonStoryProgress(){
 const stage=MOON_STORY[moonStoryStage];
 ctx.fillStyle="#ffffff";
 ctx.font="14px monospace";
 ctx.fillText("CHAPTER "+(moonStoryStage+1)+"/6: "+stage.name,18,68);
}

window.moonStoryNext = function(){
 if(moonStoryStage<5) moonStoryContinue();
 else{
   localStorage.setItem("moonStoryFinished","yes");
   moonStorySay("THE END - SOME HEROES DISAPPEAR INTO THE STARS.");
 }
};

window.moonStoryStatus = function(){
 return {
   stage:moonStoryStage,
   chapter:MOON_STORY[moonStoryStage].name,
   saved:localStorage.getItem("moonStorySaved")==="yes",
   finished:localStorage.getItem("moonStoryFinished")==="yes"
 };
};

// Save progress whenever the page is hidden.
document.addEventListener("visibilitychange",()=>{
 if(document.hidden) moonSaveStory();
});
window.addEventListener("beforeunload",moonSaveStory);

// Story menu
window.moonShowStoryMenu = function(){
 let old=document.getElementById("moonStoryPanel");
 if(old) old.remove();

 const panel=document.createElement("div");
 panel.id="moonStoryPanel";
 panel.style.cssText="position:relative;margin:15px auto;padding:20px;max-width:900px;background:#071329;color:white;border:2px solid #55dfff;border-radius:16px;text-align:center";
 panel.innerHTML=`
 <h2>MOON ONE: THE LAST SIGNAL</h2>
 <p>Continue your saved space adventure.</p>
 <h3>CHAPTER ${moonStoryStage+1}: ${MOON_STORY[moonStoryStage].name}</h3>
 <p>${MOON_STORY[moonStoryStage].subtitle}</p>
 <button id="moonContinueBtn" style="padding:14px;background:#1262a0;color:white;border:0;border-radius:10px">CONTINUE CAMPAIGN</button>
 <button id="moonNewBtn" style="padding:14px;background:#343b54;color:white;border:0;border-radius:10px">NEW GAME</button>
 `;
 document.body.insertBefore(panel,document.getElementById("adventure"));
 document.getElementById("moonContinueBtn").onclick=()=>{
   panel.remove();
   window.moonStartCampaign();
   show("adventure");
 };
 document.getElementById("moonNewBtn").onclick=()=>{
   panel.remove();
   window.moonResetCampaign();
   show("adventure");
 };
};

function sound(freq=500,duration=.08){
  try{
    const AC=window.AudioContext||window.webkitAudioContext;
    if(!AC)return;
    if(!audio)audio=new AC();
    if(audio.state==='suspended')audio.resume();
    const o=audio.createOscillator();
    const g=audio.createGain();
    o.type='square';
    o.frequency.value=freq;
    g.gain.value=.035;
    o.connect(g);
    g.connect(audio.destination);
    o.start();
    o.stop(audio.currentTime+duration);
  }catch(e){}
}

function rect(x,y,w,h,color){
  ctx.fillStyle=color;
  ctx.fillRect(Math.round(x-camera),Math.round(y),w,h);
}

function drawBackground(){
  ctx.fillStyle=(MOON_WORLDS[moonCurrentWorld]||MOON_WORLDS.Saturn).sky;
  ctx.fillRect(0,0,W,H);

  for(let i=0;i<100;i++){
    let x=(i*137-camera*.18)%(W+40);
    if(x<0)x+=W+40;
    let y=(i*71)%H;
    ctx.fillStyle=i%4===0?'#62caff':'#ffffff';
    ctx.fillRect(x,y,i%5===0?3:2,i%5===0?3:2);
  }

  // Blue pixel Saturn
  ctx.save();
  ctx.translate(650-camera*.12,185);
  ctx.strokeStyle='#286ad8';
  ctx.lineWidth=18;
  ctx.beginPath();
  ctx.ellipse(0,0,180,48,-.35,0,Math.PI*2);
  ctx.stroke();
  ctx.fillStyle='#174eae';
  ctx.beginPath();
  ctx.arc(0,0,105,0,Math.PI*2);
  ctx.fill();
  ctx.fillStyle='#3987ed';
  ctx.fillRect(-75,-45,150,20);
  ctx.fillRect(-90,-10,180,18);
  ctx.fillRect(-65,30,130,16);
  ctx.restore();

  // Distant floating rocks
  for(let i=0;i<13;i++){
    let x=(i*113-camera*.3)%(W+100);
    if(x<0)x+=W+100;
    let y=220+(i*53)%180;
    ctx.fillStyle=(MOON_WORLDS[moonCurrentWorld]||MOON_WORLDS.Saturn).rock;
    ctx.fillRect(x,y,25,15);
    ctx.fillRect(x+5,y-7,18,8);
  }
}

function drawPlatform(p){
  const x=p.x-camera;
  if(x+p.w<0||x>W)return;
  ctx.fillStyle='#493477';
  ctx.fillRect(x,p.y,p.w,p.h);
  ctx.fillStyle='#9870d1';
  ctx.fillRect(x,p.y,p.w,7);
  ctx.fillStyle='#bd91ff';
  ctx.fillRect(x,p.y-5,p.w,6);

  for(let bx=0;bx<p.w;bx+=26){
    ctx.fillStyle='#30204f';
    ctx.fillRect(x+bx,p.y+13,20,13);
    ctx.fillStyle='#72539e';
    ctx.fillRect(x+bx+3,p.y+15,12,5);
  }
}


let moonSuitColor = localStorage.getItem('moonSuitColor') || '#e9f2ff';

function drawAstronaut(){
  const now = performance.now();

  // Temporary invulnerability effect
  if(now < invulnerableUntil && Math.floor(now / 90) % 2 === 0){
    return;
  }

  const x=player.x-camera, y=player.y;
  const walking=player.grounded && Math.abs(player.vx)>.1;
  const step=walking && Math.floor(frame/7)%2===0 ? 5:0;

  // Backpack
  ctx.fillStyle='#8da6c9';
  ctx.fillRect(x+2,y+18,8,22);
  ctx.fillStyle='#37caff';
  ctx.fillRect(x+3,y+24,5,7);

  // Legs
  ctx.fillStyle=moonSuitColor;
  ctx.fillRect(x+9,y+34,8,13+step);
  ctx.fillRect(x+20,y+34,8,13-step);

  // Boots
  ctx.fillStyle='#526c91';
  ctx.fillRect(x+5,y+46+step,13,6);
  ctx.fillRect(x+19,y+46-step,13,6);

  // Body
  ctx.fillStyle=moonSuitColor;
  ctx.fillRect(x+8,y+18,20,21);
  ctx.fillStyle='#55cfff';
  ctx.fillRect(x+14,y+24,10,8);
  ctx.fillStyle='#2567b4';
  ctx.fillRect(x+16,y+26,6,4);

  // Arms
  ctx.fillStyle=moonSuitColor;
  ctx.fillRect(x+1,y+22,8,17);
  ctx.fillRect(x+27,y+22,7,17);
  ctx.fillStyle='#6683ad';
  ctx.fillRect(x,y+35,9,6);
  ctx.fillRect(x+27,y+35,9,6);

  // Helmet
  ctx.fillStyle='#8fa9ca';
  ctx.fillRect(x+6,y,25,23);
  ctx.fillStyle=moonSuitColor;
  ctx.fillRect(x+9,y+2,19,17);
  ctx.fillStyle='#075db9';
  ctx.fillRect(x+11,y+4,15,12);
  ctx.fillStyle='#65d9ff';
  ctx.fillRect(x+13,y+5,5,3);
}

function drawCrystal(x,y){
  const sx=x-camera;
  ctx.fillStyle='#1474c9';
  ctx.fillRect(sx+5,y,8,8);
  ctx.fillStyle='#42eaff';
  ctx.fillRect(sx+2,y+8,14,18);
  ctx.fillStyle='#b8ffff';
  ctx.fillRect(sx+6,y+5,5,19);
  ctx.fillStyle='#168bd9';
  ctx.fillRect(sx+5,y+26,8,6);
}

function drawEnemy(e){
  const x=e.x-camera;
  ctx.fillStyle='#c13b40';
  ctx.fillRect(x,e.y,30,22);
  ctx.fillStyle='#ff7777';
  ctx.fillRect(x+5,e.y+3,20,10);
  ctx.fillStyle='#111827';
  ctx.fillRect(x+7,e.y+7,5,5);
  ctx.fillRect(x+19,e.y+7,5,5);
  ctx.fillStyle='#899ab8';
  ctx.fillRect(x+3,e.y+20,6,7);
  ctx.fillRect(x+22,e.y+20,6,7);
}

function fire(){
  if(gameOver||finished)return;
  bullets.push({
    x:player.facing===1?player.x+player.w:player.x-15,
    y:player.y+23,
    vx:player.facing*9
  });
  sound(850,.06);
}

let invulnerableUntil = 0;




function takeDamage(knockback=100){
  const now = performance.now();
  if(now < invulnerableUntil) return false;

  invulnerableUntil = now + 1300;
  player.lives--;
  player.x = Math.max(0, player.x - knockback);
  player.vy = -5;
  sound(130, .2);

  if(player.lives <= 0){
    player.lives = 5;
    moonWaveNumber++;
    player.x = 80;
    player.y = 300;
    player.vx = 0;
    player.vy = 0;
    player.grounded = false;
    camera = 0;
    gameOver = false;
    finished = false;

    const count = Math.min(4 + moonWaveNumber * 2, 24);
    const width = Math.min(38 + moonWaveNumber * 3, 95);

    for(let i=0; i<count; i++){
      hazards.push({
        x:420 + i*145,
        y:435,
        w:width,
        h:22
      });
    }
  }
  return true;
}




function update(){
  if(gameOver||finished)return;
  frame++;

  // Smooth acceleration and friction
  const movingLeft = keys.ArrowLeft || keys.KeyA;
  const movingRight = keys.ArrowRight || keys.KeyD;
  const acceleration = 0.65;
  const maxSpeed = 4.8;

  if(movingLeft){
    player.vx = Math.max(player.vx - acceleration, -maxSpeed);
    player.facing = -1;
  } else if(movingRight){
    player.vx = Math.min(player.vx + acceleration, maxSpeed);
    player.facing = 1;
  } else {
    player.vx *= 0.78;
    if(Math.abs(player.vx) < 0.12) player.vx = 0;
  }

  player.x+=player.vx;
  player.x=Math.max(0,player.x);

  if((keys.Space||keys.ArrowUp||keys.KeyW)&&player.grounded){
    player.vy=-12;
    player.grounded=false;
    sound(620,.12);
  }

  player.vy+=.55;
  player.y+=player.vy;
  player.grounded=false;

  for(const p of platforms){
    if(player.x+player.w>p.x&&player.x<p.x+p.w&&
       player.y+player.h>=p.y&&
       player.y+player.h<=p.y+18&&player.vy>=0){
      player.y=p.y-player.h;
      player.vy=0;
      player.grounded=true;
    }
  }

  if(player.y>H+100){
    player.y=300;
    player.vy=0;
    takeDamage(180);
    return;
  }

  for(const e of enemies){
    e.x+=e.dir*1.1;
    if(e.x<e.min||e.x>e.max)e.dir*=-1;

    if(player.x+player.w>e.x&&player.x<e.x+30&&
       player.y+player.h>e.y&&player.y<e.y+27){
      takeDamage(90);
      return;
    }
  }

  for(const h of hazards){
    if(player.x+player.w>h.x&&player.x<h.x+h.w&&
       player.y+player.h>h.y-10&&player.y<h.y+h.h){
      takeDamage(120);
      return;
    }
  }

  for(const c of crystals){
    if(!c.taken&&Math.abs(player.x-c.x)<25&&
       Math.abs(player.y+25-c.y)<35){
      c.taken=true;
      crystalsFound++;
      score+=10;
      sound(1100,.15);
    }
  }

  for(const c of coins){
    if(!c.taken&&Math.abs(player.x-c.x)<22&&
       Math.abs(player.y+25-c.y)<30){
      c.taken=true;
      score+=5;
      sound(950,.07);
    }
  }

  for(const b of bullets)b.x+=b.vx;
  for(const b of bullets){
    for(const e of enemies){
      if(Math.abs(b.x-e.x)<25&&Math.abs(b.y-e.y)<25){
        e.x=-1000;
        b.x=10000;
        score+=20;
      }
    }
  }

  while(bullets.length&&
        (bullets[0].x<camera-100||bullets[0].x>camera+W+100)){
    bullets.shift();
  }

  camera=Math.max(0,Math.min(player.x-300,3220));

  if(player.lives<=0)gameOver=true;
  if(player.x>4000)finished=true;
}

function draw(){
  drawBackground();

  for(const p of platforms)drawPlatform(p);

  // Spikes
  for(const h of hazards){
    const x=h.x-camera;
    ctx.fillStyle='#d9e8ff';
    for(let i=0;i<h.w;i+=18){
      ctx.beginPath();
      ctx.moveTo(x+i,h.y+10);
      ctx.lineTo(x+i+9,h.y-8);
      ctx.lineTo(x+i+18,h.y+10);
      ctx.fill();
    }
    ctx.fillStyle='#b72f46';
    ctx.fillRect(x,h.y+10,h.w,7);
  }

  for(const c of crystals)if(!c.taken)drawCrystal(c.x,c.y);

  for(const c of coins){
    if(c.taken)continue;
    ctx.fillStyle='#ffbd25';
    ctx.fillRect(c.x-camera,c.y,13,17);
    ctx.fillStyle='#fff18a';
    ctx.fillRect(c.x-camera+4,c.y+3,4,10);
  }

  for(const e of enemies)if(e.x>-500)drawEnemy(e);

  for(const b of bullets){
    ctx.fillStyle='#45eaff';
    ctx.fillRect(b.x-camera,b.y,17,5);
  }

  drawAstronaut();

  // HUD
  ctx.fillStyle='#ffffff';
  ctx.font='bold 20px monospace';
  ctx.fillText('MOON ONE',20,32);
  ctx.fillText('STAGE 1-1: SPACE RUINS',610,32);
  ctx.fillText('CRYSTALS: '+crystalsFound+'/12',20,62);
  ctx.fillText('SCORE: '+score,20,88);
  ctx.fillText('LIVES: '+'♥ '.repeat(Math.max(0,player.lives)),20,116);

  if(frame<240){
    ctx.fillStyle='#06132ddd';
    ctx.fillRect(260,175,440,90);
    ctx.strokeStyle='#49d9ff';
    ctx.strokeRect(260,175,440,90);
    ctx.fillStyle='white';
    ctx.font='bold 20px monospace';
    ctx.fillText('MISSION: FIND THE ENERGY CRYSTALS',280,210);
    ctx.font='16px monospace';
    ctx.fillText('SHADOW: The signal begins here...',280,240);
  }

  if(gameOver||finished){
    ctx.fillStyle='#020817dd';
    ctx.fillRect(0,0,W,H);
    ctx.fillStyle='#ffffff';
    ctx.textAlign='center';
    ctx.font='bold 38px monospace';
    ctx.fillText(finished?'WORLD COMPLETE: '+moonCurrentWorld.toUpperCase()+'!':'MISSION FAILED',W/2,240);
    ctx.font='20px monospace';
    ctx.fillText('TAP TO RESTART',W/2,290);
    ctx.font='18px monospace';
    ctx.fillStyle='#ffe58a';
    ctx.fillText('SCORE: '+score,W/2,330);
    ctx.fillText('BEST: '+Math.max(score,Number(localStorage.getItem('moonBestScore')||0)),W/2,360);
    ctx.textAlign='left';
  }
}


// Story overlays are drawn after the normal scene.
const moonOriginalDraw = draw;
draw = function(){
 moonOriginalDraw();
 moonDrawBoss();
 moonDrawStoryMessage();
 moonStoryProgress();
};


const moonOriginalUpdate = update;
update = function(){
 moonOriginalUpdate();
 if(moonBossActive) moonUpdateBoss();
 if(moonStoryStage===3 && !moonBossActive && !moonBossDefeated && player.x>900) moonCreateBoss();
 if(moonStoryStage===4 && !moonBossActive && !moonBossDefeated && player.x>900) moonCreateBoss();
};

function loop(){
  update();
  draw();
  requestAnimationFrame(loop);
}

canvas.addEventListener('pointerdown', function moonRestartTap(){
  if(gameOver || finished) restart();
});

function restart(){
  location.reload();
}

window.addEventListener('keydown',e=>{
  keys[e.code]=true;
  if(['Space','ArrowUp','ArrowDown'].includes(e.code))e.preventDefault();
  if(e.code==='KeyF')fire();
  if((gameOver||finished)&&e.code==='Enter')restart();
});

window.addEventListener('keyup',e=>keys[e.code]=false);

document.querySelectorAll('.touchBtn[data-key]').forEach(btn=>{
  const key=btn.dataset.key;
  btn.addEventListener('pointerdown',e=>{
    e.preventDefault();
    keys[key]=true;
    if(key==='Space'&&player.grounded){
      player.vy=-12;
      player.grounded=false;
      sound(620,.12);
    }
  });
  const release=()=>keys[key]=false;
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

canvas.addEventListener('pointerdown',()=>{
  if(gameOver||finished)restart();
});


// MOON ONE PIXEL SPACE BACKGROUND
function drawBackground() {
  const w = canvas.width;
  const h = canvas.height;

  ctx.fillStyle = '#03091f';
  ctx.fillRect(0, 0, w, h);

  // Stars
  for (let i = 0; i < 95; i++) {
    const x = ((i * 137 + 43) % w);
    const y = ((i * 79 + 19) % Math.floor(h * 0.78));
    const size = i % 9 === 0 ? 4 : 2;
    ctx.fillStyle = i % 4 === 0 ? '#a9dfff' : '#e5f4ff';
    ctx.fillRect(x, y, size, size);
  }

  // Distant blue planet
  ctx.fillStyle = '#176b9e';
  ctx.fillRect(w - 165, 55, 58, 65);
  ctx.fillStyle = '#63c9e8';
  ctx.fillRect(w - 157, 48, 42, 8);
  ctx.fillRect(w - 157, 120, 42, 7);
  ctx.fillRect(w - 178, 76, 13, 7);
  ctx.fillRect(w - 94, 76, 13, 7);

  // Purple planet
  ctx.fillStyle = '#44216f';
  ctx.fillRect(285, 100, 145, 32);
  ctx.fillRect(305, 85, 105, 15);
  ctx.fillRect(310, 132, 95, 10);
  ctx.fillStyle = '#8d4ac2';
  ctx.fillRect(330, 106, 45, 9);
  ctx.fillRect(380, 91, 48, 8);

  // Small blue planet
  ctx.fillStyle = '#167bb7';
  ctx.fillRect(95, 205, 32, 30);
  ctx.fillStyle = '#8be8ff';
  ctx.fillRect(102, 211, 13, 8);

  // Small yellow planet
  ctx.fillStyle = '#d9a64a';
  ctx.fillRect(540, 250, 58, 20);
  ctx.fillRect(550, 241, 38, 9);
  ctx.fillStyle = '#ffe49a';
  ctx.fillRect(548, 255, 42, 6);

  // Pixel spaceship
  const sx = 465;
  const sy = 125;
  ctx.fillStyle = '#542b91';
  ctx.fillRect(sx, sy + 10, 78, 22);
  ctx.fillRect(sx + 15, sy, 45, 10);
  ctx.fillRect(sx + 20, sy + 32, 35, 7);
  ctx.fillStyle = '#a86aff';
  ctx.fillRect(sx + 25, sy + 12, 22, 8);
  ctx.fillStyle = '#ffb84d';
  ctx.fillRect(sx + 64, sy + 15, 8, 10);

  // Bottom space horizon
  ctx.fillStyle = '#15163e';
  ctx.fillRect(0, h - 48, w, 48);
  ctx.fillStyle = '#6655a7';
  ctx.fillRect(0, h - 48, w, 5);
  ctx.fillStyle = '#34336d';
  for (let x = 0; x < w; x += 38) {
    ctx.fillRect(x, h - 27, 19, 4);
  }
  ctx.fillStyle = '#75dfff';
  ctx.fillRect(0, h - 5, w, 5);
}

loop();

/* MOON ENDLESS DIFFICULTY UPGRADE */
let moonEndlessWave = 1;
let moonNextWaveAt = 0;

const moonPreviousUpdate = update;
update = function(){
  moonPreviousUpdate();

  if(finished && !gameOver){
    finished = false;
    moonEndlessWave++;

    player.x = 80;
    player.y = 300;
    player.vx = 0;
    player.vy = 0;
    player.grounded = false;
    camera = 0;

    const extra = Math.min(moonEndlessWave, 12);

    // New traps appear in every new wave.
    for(let i=0; i<extra+3; i++){
      const x = 420 + i * Math.max(150, 300 - moonEndlessWave * 8);
      hazards.push({
        x:x,
        y:435,
        w:35 + Math.min(25, moonEndlessWave * 2),
        h:22
      });
    }

    // Add more moving enemies as the wave number increases.
    for(let i=0; i<Math.min(2 + moonEndlessWave, 10); i++){
      const x = 650 + i * 260;
      enemies.push({
        x:x, y:390, dir:i%2 ? 1 : -1,
        min:x-65, max:x+65
      });
    }

    // Keep five-life rules, but do not refill lives between waves.
    if(player.lives < 1) player.lives = 1;
  }
};



/* MOON ENDLESS TRAP WAVES V2 */
let moonWaveNumber = 1;

const moonUpdateBeforeEndless = update;

update = function(){
  moonUpdateBeforeEndless();

  if(finished && !gameOver){
    finished = false;
    moonWaveNumber++;

    // بازگشت به ابتدای مسیر برای موج جدید
    player.x = 80;
    player.y = 300;
    player.vx = 0;
    player.vy = 0;
    player.grounded = false;
    camera = 0;

    // موج سخت‌تر: تله‌های بیشتر و پهن‌تر، نه سریع‌تر
    const count = Math.min(4 + moonWaveNumber * 2, 24);
    const width = Math.min(38 + moonWaveNumber * 3, 95);

    for(let i=0; i<count; i++){
      const x = 420 + i * 145;
      hazards.push({
        x:x,
        y:435,
        w:width,
        h:22
      });
    }

    // تعداد دشمن‌ها بیشتر می‌شود؛ سرعت حرکتشان تغییر نمی‌کند.
    const enemyCount = Math.min(2 + Math.floor(moonWaveNumber / 2), 8);

    for(let i=0; i<enemyCount; i++){
      const x = 650 + i * 350;
      enemies.push({
        x:x,
        y:390,
        dir:i%2 ? 1 : -1,
        min:x-55,
        max:x+55
      });
    }

    // بازی پس از پایان موج متوقف نمی‌شود.
    gameOver = false;
    player.lives = 5;

    if(typeof score !== 'undefined'){
      score += 100 * moonWaveNumber;
    }
  }
};



/* MOON ONE TWO SLOT SAVE SYSTEM */

function moonSaveSnapshot(){
  const data = {
    savedAt: new Date().toLocaleString(),
    player: JSON.parse(JSON.stringify(player)),
    score: score,
    camera: camera,
    frame: frame,
    gameOver: gameOver,
    finished: finished
  };

  const arrayNames = [
    'platforms','crystals','enemies',
    'hazards','bullets','coins'
  ];

  for(const name of arrayNames){
    if(typeof window[name] !== 'undefined'){
      data[name] = JSON.parse(JSON.stringify(window[name]));
    }
  }

  if(typeof crystalsFound !== 'undefined')
    data.crystalsFound = crystalsFound;

  if(typeof moonWaveNumber !== 'undefined')
    data.moonWaveNumber = moonWaveNumber;

  if(typeof moonCurrentWorld !== 'undefined')
    data.moonCurrentWorld = moonCurrentWorld;

  return data;
}

function moonRestoreSnapshot(data){
  if(!data || !data.player) return false;

  Object.assign(player, data.player);

  if(typeof data.score === 'number') score = data.score;
  if(typeof data.camera === 'number') camera = data.camera;
  if(typeof data.frame === 'number') frame = data.frame;

  gameOver = !!data.gameOver;
  finished = !!data.finished;

  const names = [
    'platforms','crystals','enemies',
    'hazards','bullets','coins'
  ];

  for(const name of names){
    if(Array.isArray(data[name])){
      const target = {
        platforms: platforms,
        crystals: crystals,
        enemies: enemies,
        hazards: hazards,
        bullets: bullets,
        coins: coins
      }[name];

      if(target) target.splice(0, target.length, ...data[name]);
    }
  }

  if(typeof data.crystalsFound === 'number')
    crystalsFound = data.crystalsFound;

  if(typeof data.moonWaveNumber === 'number')
    moonWaveNumber = data.moonWaveNumber;

  if(data.moonCurrentWorld)
    moonCurrentWorld = data.moonCurrentWorld;

  if(typeof invulnerableUntil !== 'undefined')
    invulnerableUntil = 0;

  return true;
}

window.moonSaveToSlot = function(slot){
  try{
    const data = moonSaveSnapshot();
    localStorage.setItem(
      'moonSaveSlot' + slot,
      JSON.stringify(data)
    );
    return true;
  }catch(error){
    console.error('Save failed:', error);
    return false;
  }
};

window.moonLoadFromSlot = function(slot){
  try{
    const raw = localStorage.getItem('moonSaveSlot' + slot);
    if(!raw) return false;

    const data = JSON.parse(raw);
    return moonRestoreSnapshot(data);
  }catch(error){
    console.error('Load failed:', error);
    return false;
  }
};


/* MOON ULTIMATE SYSTEM */
let moonCoins = Number(localStorage.getItem('moonCoins') || 0);
let moonRecord = Number(localStorage.getItem('moonRecord') || 0);
let moonShipUnlocked = localStorage.getItem('moonShipUnlocked') === 'yes';
let moonShipMode = false;
let moonPaused = false;
let moonWave = 1;

function moonSaveProgress(){
  localStorage.setItem('moonCoins', String(moonCoins));
  localStorage.setItem('moonRecord', String(moonRecord));
  localStorage.setItem('moonShipUnlocked', moonShipUnlocked ? 'yes':'no');
}

function moonUpdateRecord(){
  if(typeof score !== 'undefined' && score > moonRecord){
    moonRecord = score;
    localStorage.setItem('moonRecord', String(moonRecord));
  }
}

function moonBuyShip(){
  if(moonShipUnlocked) return true;
  if(moonCoins < 100) return false;
  moonCoins -= 100;
  moonShipUnlocked = true;
  moonSaveProgress();
  return true;
}

function moonBuyColor(color){
  if(moonCoins < 20) return false;
  moonCoins -= 20;
  localStorage.setItem('moonSuitColor', color);
  moonSaveProgress();
  return true;
}

function moonCollectCoin(){
  moonCoins++;
  moonSaveProgress();
}

function moonTogglePause(){
  moonPaused = !moonPaused;
  return moonPaused;
}

function moonStartShip(){
  if(!moonShipUnlocked && !moonBuyShip()) return false;
  moonShipMode = true;
  return true;
}

function moonShipFire(){
  if(!moonShipMode || moonPaused) return;
  if(typeof bullets !== 'undefined' && typeof player !== 'undefined'){
    bullets.push({
      x:player.x + player.w,
      y:player.y + 20,
      vx:12,
      shipLaser:true
    });
  }
}

function moonSaveSlot(slot){
  try{
    const state = {
      player:player,
      score:score,
      camera:camera,
      frame:frame,
      coins:moonCoins,
      record:moonRecord,
      wave:moonWave,
      world:typeof moonCurrentWorld !== 'undefined' ? moonCurrentWorld : 'Saturn',
      savedAt:new Date().toISOString()
    };
    localStorage.setItem('moonSlot'+slot,JSON.stringify(state));
    return true;
  }catch(e){return false;}
}

function moonLoadSlot(slot){
  try{
    const d = JSON.parse(localStorage.getItem('moonSlot'+slot)||'null');
    if(!d || !d.player) return false;
    Object.assign(player,d.player);
    score=d.score||0;
    camera=d.camera||0;
    frame=d.frame||0;
    moonCoins=d.coins||0;
    moonRecord=d.record||0;
    moonWave=d.wave||1;
    gameOver=false;
    finished=false;
    moonSaveProgress();
    return true;
  }catch(e){return false;}
}

const moonBaseUpdate = update;
update = function(){
  if(moonPaused) return;
  moonBaseUpdate();

  if(typeof score !== 'undefined') moonUpdateRecord();

  if(gameOver){
    // Endless mode: restart the run instead of ending the game.
    moonWave++;
    gameOver=false;
    finished=false;
    if(typeof player !== 'undefined'){
      player.lives=5;
      player.x=80;
      player.y=300;
      player.vx=0;
      player.vy=0;
      player.grounded=false;
    }
    if(typeof camera !== 'undefined') camera=0;

    // More traps, without increasing enemy speed.
    if(typeof hazards !== 'undefined'){
      for(let i=0;i<Math.min(3+moonWave,14);i++){
        hazards.push({
          x:450+i*260,
          y:435,
          w:40+Math.min(moonWave*2,35),
          h:22
        });
      }
    }
  }
};

})();
