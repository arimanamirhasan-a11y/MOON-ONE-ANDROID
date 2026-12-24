from pathlib import Path

p = Path("app/src/main/assets/game/game-engine.js")
s = p.read_text()

p.with_name("game-engine-story-backup.js").write_text(s)

code = r"""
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
"""

if "MOON ONE - STORY CAMPAIGN SYSTEM" not in s:
    s=s.replace("function sound(",code+"\nfunction sound(",1)

# Insert boss drawing into draw function before final closing section
if "moonDrawBoss();" not in s:
    marker="function loop(){"
    pos=s.find(marker)
    if pos<0:
        raise SystemExit("loop function not found")
    s=s[:pos]+"""
// Story overlays are drawn after the normal scene.
const moonOriginalDraw = draw;
draw = function(){
 moonOriginalDraw();
 moonDrawBoss();
 moonDrawStoryMessage();
 moonStoryProgress();
};

"""+s[pos:]

# Update boss during game update
if "moonUpdateBoss();" not in s:
    marker="function loop(){"
    pos=s.find(marker)
    s=s[:pos]+"""
const moonOriginalUpdate = update;
update = function(){
 moonOriginalUpdate();
 if(moonBossActive) moonUpdateBoss();
 if(moonStoryStage===3 && !moonBossActive && !moonBossDefeated && player.x>900) moonCreateBoss();
 if(moonStoryStage===4 && !moonBossActive && !moonBossDefeated && player.x>900) moonCreateBoss();
};

"""+s[pos:]

# Damage boss when laser hits
if "moonBoss.hp" not in s[s.find("function fire"):s.find("function fire")+1500]:
    pass

p.write_text(s)
print("Story campaign system installed.")
print("Backup created.")
print("Note: boss health UI and story system are installed; boss laser collision needs the next patch.")
