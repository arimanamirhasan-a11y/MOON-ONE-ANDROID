from pathlib import Path

p = Path("app/src/main/assets/index.html")
s = p.read_text()

css = """
<style id="moon-big-screen">
#adventure {
  box-sizing: border-box !important;
  width: 100% !important;
  max-width: 1600px !important;
  margin: 0 auto !important;
  padding: 8px !important;
  background: radial-gradient(ellipse at 50% 20%, #123d78, #050b20 75%) !important;
  border: 1px solid #286bb5;
  border-radius: 14px;
}
#adventure h2 {
  color: #a8eaff;
  font-family: monospace;
  font-size: clamp(20px, 4vw, 32px);
  text-shadow: 0 0 14px #168cff;
  margin: 8px 0 12px;
}
#moonAdventure {
  display: block !important;
  box-sizing: border-box;
  width: 100% !important;
  height: auto !important;
  max-height: calc(100dvh - 190px);
  aspect-ratio: 16 / 9;
  object-fit: contain;
  margin: 0 auto;
  border: 3px solid #398bd8;
  border-radius: 10px;
  background: #06132e;
  image-rendering: pixelated;
  box-shadow: 0 0 25px #087bd966;
}
#touchControls {
  max-width: 900px !important;
  gap: 12px !important;
  margin: 14px auto !important;
}
#touchControls .touchBtn {
  min-width: 90px !important;
  min-height: 55px !important;
  padding: 14px 22px !important;
  font-size: 17px !important;
  background: linear-gradient(180deg,#164c83,#092448) !important;
  border: 2px solid #68cfff !important;
  border-radius: 12px !important;
  color: white !important;
  box-shadow: 0 0 12px #168cff55;
}
#touchControls .touchBtn:active {
  background: #087da8 !important;
  transform: scale(.96);
}
@media (max-width: 600px) {
  #adventure { padding: 4px !important; }
  #moonAdventure { max-height: 65dvh; }
  #touchControls .touchBtn {
    min-width: 68px !important;
    padding: 12px !important;
    font-size: 14px !important;
  }
}
@media (orientation: landscape) {
  #moonAdventure { max-height: calc(100dvh - 145px); }
  #adventure h2 { margin: 3px 0 6px; }
  #touchControls { margin: 6px auto !important; }
}
</style>
"""

if 'id="moon-big-screen"' not in s:
    s = s.replace("</head>", css + "\n</head>", 1)

s = s.replace(
    '<section id="adventure" style="display:none;max-width:1200px;margin:auto;padding:12px">',
    '<section id="adventure" style="display:none;width:100%;max-width:1600px;margin:auto;padding:8px">'
)

p.write_text(s)
print("BIG GAME SCREEN DESIGN INSTALLED")
