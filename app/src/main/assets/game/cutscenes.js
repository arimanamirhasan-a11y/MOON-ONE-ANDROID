(() => {
  const scenes = [
    {
      title: "THE LAST LAUNCH",
      text: "Earth is running out of power. One astronaut begins a dangerous journey.",
      draw: drawLaunch
    },
    {
      title: "SATURN'S SHADOW",
      text: "A mysterious man in black appears near Saturn. He knows the truth.",
      draw: drawSaturn
    },
    {
      title: "THE LIVING CORE",
      text: "The living Core reveals that Earth has received energy for eighty years.",
      draw: drawCore
    },
    {
      title: "THE FINAL SACRIFICE",
      text: "The Shadow makes his final choice. The astronaut will return home.",
      draw: drawSacrifice
    }
  ];

  let index = 0;
  let cinematicFrame = 0;
  let timer = null;
  let canvas, ctx, overlay;

  function pixel(x,y,w,h,color) {
    ctx.fillStyle = color;
    ctx.fillRect(x,y,w,h);
  }

  function stars() {
    ctx.fillStyle = "#080d28";
    ctx.fillRect(0,0,960,540);
    for(let i=0;i<100;i++){
      const x=(i*137 + cinematicFrame*(i%3+1))%960;
      const y=(i*79)%540;
      pixel(x,y,3,3,i%3 ? "#d9edff" : "#65dfff");
    }
  }

  function astronaut(x,y) {
    pixel(x+7,y,18,8,"#111827");
    pixel(x+3,y+8,26,25,"#101827");
    pixel(x+7,y+33,8,15,"#111827");
    pixel(x+19,y+33,8,15,"#111827");
    pixel(x+6,y+2,20,19,"#d7eaff");
    pixel(x+9,y+5,15,12,"#e53955");
    pixel(x+7,y+22,17,18,"#111827");
    pixel(x+11,y+25,9,7,"#4deaff");
    pixel(x+3,y+43,11,5,"#64748b");
    pixel(x+19,y+43,11,5,"#64748b");
  }

  function shadow(x,y) {
    pixel(x+7,y,18,8,"#050609");
    pixel(x+3,y+8,26,25,"#080b12");
    pixel(x+6,y+2,20,19,"#171c2c");
    pixel(x+9,y+5,15,12,"#a855f7");
    pixel(x+7,y+22,17,18,"#080b12");
    pixel(x+3,y+43,11,5,"#242b3d");
    pixel(x+19,y+43,11,5,"#242b3d");
  }

  function drawLaunch() {
    stars();
    pixel(0,410,960,130,"#14285b");
    pixel(0,455,960,85,"#243d7a");
    pixel(420,250,120,190,"#dce8f5");
    pixel(440,220,80,40,"#e53955");
    pixel(450,440,60,55,"#ff9b43");
    astronaut(475,330 + Math.round(Math.sin(cinematicFrame*0.08)*5));
    pixel(460,485,40,30,"#ffb347");
    pixel(445,515,70,25,"#e85b35");
  }

  function drawSaturn() {
    stars();
    ctx.save();
    ctx.translate(650,260);
    ctx.rotate(-0.2 + Math.sin(cinematicFrame*0.015)*0.12);
    ctx.strokeStyle="#d5b879";
    ctx.lineWidth=24;
    ctx.beginPath();
    ctx.ellipse(0,0,190,65,0,0,Math.PI*2);
    ctx.stroke();
    ctx.restore();
    pixel(555,170,190,190,"#d9b36b");
    pixel(590,205,120,120,"#e8c987");
    astronaut(250,360 + Math.round(Math.sin(cinematicFrame*0.08)*4));
    shadow(700,360 + Math.round(Math.sin(cinematicFrame*0.06)*3));
  }

  function drawCore() {
    stars();
    pixel(380,140,200,200,"#30245c");
    pixel(410,170,140,140,"#7d38d5");
    pixel(440,200,80,80,"#a8faff");
    pixel(465,225,30,30,"#ffffff");
    astronaut(230,360 + Math.round(Math.sin(cinematicFrame*0.08)*4));
    shadow(700,360 + Math.round(Math.sin(cinematicFrame*0.06)*3));
  }

  function drawSacrifice() {
    stars();
    pixel(0,470,960,70,"#16264a");
    pixel(430,160,100,100,"#fff2b0");
    pixel(455,185,50,50,"#a8faff");
    astronaut(280,370 + Math.round(Math.sin(cinematicFrame*0.08)*4));
    shadow(610,370 + Math.round(Math.sin(cinematicFrame*0.06)*3));
    pixel(590,330,70,8,"#f8e6a0");
    pixel(620,300,8,70,"#f8e6a0");
  }

  function render() {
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

  function close() {
    if (moonVoiceObserver) moonVoiceObserver.disconnect();
    if ("speechSynthesis" in window) window.speechSynthesis.cancel();
    clearInterval(timer);
    overlay.remove();
    overlay=null;
  }

  window.moonPlayIntro = function() {
    index=0;
    overlay=document.createElement("div");
    overlay.style.cssText="position:fixed;inset:0;z-index:99999;background:#050817;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:12px;color:white;font-family:monospace";
    overlay.innerHTML=`
      <div style="width:min(960px,100%)">
        <canvas id="cutCanvas" width="960" height="540" style="width:100%;height:auto;image-rendering:pixelated;border:2px solid #65dfff"></canvas>
        <h2 id="cutTitle" style="color:#8eeeff;text-align:center"></h2>
        <p id="cutText" style="text-align:center;line-height:1.7"></p>
        <div style="display:flex;justify-content:space-between;align-items:center;gap:8px">
          <button id="cutSkip" style="padding:12px;background:#563b91;color:white;border:1px solid #8eeeff">SKIP</button>
          <span id="cutCount"></span>
          <button id="cutNext" style="padding:12px;background:#176b89;color:white;border:1px solid #8eeeff">NEXT</button>
        </div>
      </div>`;
    document.body.appendChild(overlay);
    canvas=overlay.querySelector("canvas");
    ctx=canvas.getContext("2d");
    render();
    moonWatchDialogue();
    requestAnimationFrame(animateCinematic);

    overlay.querySelector("#cutNext").onclick=()=>{
      if(index<scenes.length-1){index++;render();moonWatchDialogue();}
      else close();
    };
    overlay.querySelector("#cutSkip").onclick=close;
  };
})();
