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

function drawPlatform(p){
  const x=p.x-camera;
  if(x+p.w<0||x>W)return;
  ctx.fillStyle='#45558a';
  ctx.fillRect(x,p.y,p.w,p.h);
  ctx.fillStyle='#7189bd';
  ctx.fillRect(x,p.y,p.w,7);
  ctx.fillStyle='#8bdc86';
  ctx.fillRect(x,p.y-5,p.w,6);

  for(let bx=0;bx<p.w;bx+=26){
    ctx.fillStyle='#28365f';
    ctx.fillRect(x+bx,p.y+13,20,13);
    ctx.fillStyle='#586b9b';
    ctx.fillRect(x+bx+3,p.y+15,12,5);
  }
}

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
  ctx.fillStyle='#e6edf7';
  ctx.fillRect(x+9,y+34,8,13+step);
  ctx.fillRect(x+20,y+34,8,13-step);

  // Boots
  ctx.fillStyle='#526c91';
  ctx.fillRect(x+5,y+46+step,13,6);
  ctx.fillRect(x+19,y+46-step,13,6);

  // Body
  ctx.fillStyle='#e9f2ff';
  ctx.fillRect(x+8,y+18,20,21);
  ctx.fillStyle='#55cfff';
  ctx.fillRect(x+14,y+24,10,8);
  ctx.fillStyle='#2567b4';
  ctx.fillRect(x+16,y+26,6,4);

  // Arms
  ctx.fillStyle='#dceaff';
  ctx.fillRect(x+1,y+22,8,17);
  ctx.fillRect(x+27,y+22,7,17);
  ctx.fillStyle='#6683ad';
  ctx.fillRect(x,y+35,9,6);
  ctx.fillRect(x+27,y+35,9,6);

  // Helmet
  ctx.fillStyle='#8fa9ca';
  ctx.fillRect(x+6,y,25,23);
  ctx.fillStyle='#f1f7ff';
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
  player.x = Math.max(0, player.x - knockback);
  player.vy = -5;
  player.lives--;
  sound(130, .2);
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
  }

  for(const e of enemies){
    e.x+=e.dir*1.1;
    if(e.x<e.min||e.x>e.max)e.dir*=-1;

    if(player.x+player.w>e.x&&player.x<e.x+30&&
       player.y+player.h>e.y&&player.y<e.y+27){
      takeDamage(90);
    }
  }

  for(const h of hazards){
    if(player.x+player.w>h.x&&player.x<h.x+h.w&&
       player.y+player.h>h.y-10&&player.y<h.y+h.h){
      takeDamage(120);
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

loop();

// MOON_COMPLETE_CAMPAIGN_V1
const MOON_CAMPAIGN = [
 {world:"Moon", title:"THE MOON", lines:[
  "MISSION CONTROL: The energy signal begins here.",
  "ASTRONAUT: I will find the missing crystals.",
  "UNKNOWN VOICE: You are not alone out here."
 ]},
 {world:"Mars", title:"THE RED PLANET", lines:[
  "ASTRONAUT: The signal brought me to Mars.",
  "SHADOW: Turn back. You do not know the truth.",
  "ASTRONAUT: Then tell me what happened."
 ]},
 {world:"Saturn", title:"THE ROCKET", lines:[
  "MISSION CONTROL: Rocket systems are ready.",
  "ASTRONAUT: Setting course for deep space.",
  "SHADOW: The Core is waiting."
 ]},
 {world:"Asteroids", title:"SHADOW", lines:[
  "SHADOW: I tried to stop you.",
  "ASTRONAUT: We can stop the Core together.",
  "SHADOW: Then prove you can survive."
 ]},
 {world:"Deep Space", title:"THE LIVING CORE", lines:[
  "THE CORE: I have watched your world for centuries.",
  "ASTRONAUT: Your power ends here.",
  "THE CORE: You cannot destroy what gives you life."
 ]},
 {world:"Earth", title:"THE RETURN", lines:[
  "SHADOW: Take the energy home. I will hold it back.",
  "ASTRONAUT: Shadow, no!",
  "MISSION CONTROL: Earth has received energy for 80 years.",
  "ASTRONAUT: Then this journey was never about the crystals.",
  "SOME HEROES SAVE THE WORLD. SOME DISAPPEAR INTO THE STARS."
 ]}
];

let moonCampaignIndex = Number(localStorage.getItem("moonCampaignIndex") || 0);
let moonSceneActive = false;
let moonSceneLine = 0;
let moonTransitionDone = false;
let moonCampaignBoss = null;
let moonBossStage = -1;
let moonBossMessage = "";

function moonSaveGame() {
  const data = {
    stage: moonCampaignIndex,
    world: moonCurrentWorld,
    x: player.x,
    y: player.y,
    lives: player.lives,
    score: score,
    crystals: crystalsFound
  };
  localStorage.setItem("moonCompleteSave", JSON.stringify(data));
  localStorage.setItem("moonCampaignIndex", String(moonCampaignIndex));
  moonCampaignMessage("GAME SAVED");
}

function moonLoadGame() {
  let data;
  try { data = JSON.parse(localStorage.getItem("moonCompleteSave") || "null"); }
  catch(e) { data = null; }
  if (!data) {
    moonCampaignMessage("NO SAVED GAME");
    return;
  }
  moonCampaignIndex = Math.max(0, Math.min(5, Number(data.stage) || 0));
  moonStartStage(MOON_CAMPAIGN[moonCampaignIndex].world);
  player.x = Math.max(0, Number(data.x) || 80);
  player.y = Math.max(0, Number(data.y) || 390);
  player.lives = Math.max(1, Number(data.lives) || 5);
  score = Number(data.score) || 0;
  crystalsFound = Number(data.crystals) || 0;
  gameOver = false;
  finished = false;
  moonSceneActive = false;
  moonTransitionDone = false;
  moonCampaignMessage("SAVE LOADED");
}

function moonCampaignMessage(message) {
  moonBossMessage = message;
  setTimeout(() => { if (moonBossMessage === message) moonBossMessage = ""; }, 2200);
}

function moonShowScene() {
  const scene = MOON_CAMPAIGN[moonCampaignIndex];
  moonSceneLine = 0;
  moonSceneActive = true;
  const panel = document.getElementById("moonCinema");
  if (panel) {
    panel.style.display = "flex";
    document.getElementById("moonCinemaTitle").textContent = scene.title;
    document.getElementById("moonCinemaText").textContent = scene.lines[0];
  }
}

function moonNextSceneLine() {
  const scene = MOON_CAMPAIGN[moonCampaignIndex];
  moonSceneLine++;
  if (moonSceneLine < scene.lines.length) {
    document.getElementById("moonCinemaText").textContent = scene.lines[moonSceneLine];
    return;
  }
  moonSceneActive = false;
  document.getElementById("moonCinema").style.display = "none";
  if (moonCampaignIndex === 3 || moonCampaignIndex === 4) {
    moonBossStage = moonCampaignIndex;
    moonBoss = {x: player.x + 450, y: 330, hp: moonCampaignIndex === 3 ? 180 : 300, max: moonCampaignIndex === 3 ? 180 : 300};
  }
  if (moonCampaignIndex === 5) {
    moonCampaignMessage("MISSION COMPLETE");
  }
}

function moonBeginCampaign() {
  moonCampaignIndex = 0;
  localStorage.setItem("moonCampaignIndex", "0");
  moonStartStage(MOON_CAMPAIGN[0].world);
  moonShowScene();
}

function moonNextWorld() {
  if (moonCampaignIndex >= 5) {
    moonCampaignMessage("THE END");
    return;
  }
  moonCampaignIndex++;
  localStorage.setItem("moonCampaignIndex", String(moonCampaignIndex));
  moonStartStage(MOON_CAMPAIGN[moonCampaignIndex].world);
  moonTransitionDone = false;
  moonBoss = null;
  moonBossStage = -1;
  moonShowScene();
}

function moonCampaignDraw() {
  if (!ctx) return;
  if (moonBoss && !moonSceneActive) {
    const bx = moonBoss.x - camera;
    if (bx > -100 && bx < canvas.width + 100) {
      ctx.save();
      ctx.fillStyle = moonBossStage === 3 ? "#151525" : "#7c244e";
      ctx.fillRect(bx, moonBoss.y, 70, 90);
      ctx.fillStyle = "#ff435e";
      ctx.fillRect(bx + 14, moonBoss.y + 18, 12, 8);
      ctx.fillRect(bx + 44, moonBoss.y + 18, 12, 8);
      ctx.fillStyle = "#20202d";
      ctx.fillRect(bx - 5, moonBoss.y - 20, 80, 8);
      ctx.fillStyle = "#ff3e59";
      ctx.fillRect(bx - 5, moonBoss.y - 20, 80 * moonBoss.hp / moonBoss.max, 8);
      ctx.restore();
    }
  }
  if (moonBossMessage) {
    ctx.save();
    ctx.fillStyle = "rgba(0,0,0,.8)";
    ctx.fillRect(220, 18, 360, 34);
    ctx.fillStyle = "#fff";
    ctx.font = "bold 16px monospace";
    ctx.textAlign = "center";
    ctx.fillText(moonBossMessage, 400, 41);
    ctx.restore();
  }
}

function moonCampaignUpdate() {
  if (moonSceneActive) return;
  if (moonBoss && moonBoss.hp > 0) {
    moonBoss.x += Math.sin(Date.now() / 500) * 0.8;
    // Bullets damage the boss when they pass through its area.
    for (let i = bullets.length - 1; i >= 0; i--) {
      const b = bullets[i];
      if (Math.abs(b.x - moonBoss.x) < 75 &&
          Math.abs(b.y - moonBoss.y - 40) < 70) {
        moonBoss.hp -= 25;
        bullets.splice(i, 1);
        if (moonBoss.hp <= 0) {
          moonBoss.hp = 0;
          moonCampaignMessage(moonBossStage === 3 ? "SHADOW DEFEATED" : "THE CORE IS DEFEATED");
        }
      }
    }
  }
  if (finished && !moonTransitionDone) {
    moonTransitionDone = true;
    moonSaveGame();
    if (moonBoss && moonBoss.hp > 0) {
      finished = false;
      moonCampaignMessage("DEFEAT THE BOSS FIRST");
      return;
    }
    setTimeout(moonNextWorld, 1200);
  }
  if (gameOver) moonTransitionDone = false;
}

const moonOriginalUpdate = update;
update = function() {
  if (moonSceneActive) return;
  moonOriginalUpdate();
  moonCampaignUpdate();
};

const moonOriginalDraw = draw;
draw = function() {
  moonOriginalDraw();
  moonCampaignDraw();
};

window.moonManualSave = moonSaveGame;
window.moonContinueGame = moonLoadGame;
window.moonNewCampaign = moonBeginCampaign;
window.moonNextSceneLine = moonNextSceneLine;


// MOON_RECORD_MODE_V1
let moonBestScore = Number(localStorage.getItem("moonBestScore") || 0);
let moonRecordStarted = false;

function moonSaveBestScore() {
  const value = Number(score) || 0;
  if (value > moonBestScore) {
    moonBestScore = value;
    localStorage.setItem("moonBestScore", String(value));
  }
}

const moonOldDamage = takeDamage;
takeDamage = function() {
  if (gameOver) return;
  moonSaveBestScore();
  player.lives = 0;
  player.vx = 0;
  player.vy = 0;
  gameOver = true;
  sound(130, .2);
};

const moonRecordOldUpdate = update;
update = function() {
  if (!gameOver && !finished) {
    moonRecordOldUpdate();
    moonSaveBestScore();
  }
  const panel = document.getElementById("moonRecordOver");
  if (panel) panel.style.display = gameOver ? "flex" : "none";
};

function moonRestartRecordRun() {
  moonSaveBestScore();
  const world = moonCurrentWorld || "Saturn";
  moonStartStage(world);
  gameOver = false;
  finished = false;
  player.lives = 1;
  player.x = 80;
  player.y = 390;
  player.vx = 0;
  player.vy = 0;
  camera = 0;
  moonRecordStarted = true;
  const panel = document.getElementById("moonRecordOver");
  if (panel) panel.style.display = "none";
}

window.moonRestartRecordRun = moonRestartRecordRun;
window.moonGetBestScore = () => moonBestScore;

})();
