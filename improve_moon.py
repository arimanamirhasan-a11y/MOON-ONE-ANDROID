from pathlib import Path

p = Path("app/src/main/assets/index.html")
s = p.read_text()

# Fullscreen layout
if "MOON_FULLSCREEN_STYLE" not in s:
    style = """
<style id="MOON_FULLSCREEN_STYLE">
html,body {
 margin:0!important;
 padding:0!important;
 width:100%;
 min-height:100%;
 background:#030719!important;
 overflow-x:hidden;
}
#adventure {
 width:100%!important;
 max-width:none!important;
 margin:0!important;
 padding:0!important;
}
#moonAdventure {
 width:100vw!important;
 height:72vh!important;
 display:block;
 object-fit:fill;
 touch-action:none!important;
}
.touchBtn {
 min-width:48px!important;
 min-height:38px!important;
 padding:6px 10px!important;
 margin:3px!important;
 font-size:12px!important;
 border-radius:9px!important;
}
</style>
"""
    s = s.replace("</head>", style + "\n</head>", 1)

p.write_text(s)
print("Fullscreen and smaller controls added.")
