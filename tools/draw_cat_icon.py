"""Draw the iOS app icon. Requires Pillow."""
from pathlib import Path
from PIL import Image, ImageDraw

root = Path(__file__).resolve().parents[1]
size = 2048
im = Image.new("RGB", (size, size), "white")
d = ImageDraw.Draw(im)
ink = "#303735"
scale = size / 108
def points(coords):
    return [(round(x * scale), round(y * scale)) for x, y in coords]
def line(coords, width=2):
    d.line(points(coords), fill=ink, width=round(width * scale), joint="curve")
outline = [(28,47),(27,28),(29,26),(42,37),(48,35),(54,34),(60,35),(66,37),
           (79,26),(81,28),(80,48),(85,54),(87,61),(85,69),(79,76),(70,80),
           (61,82),(47,82),(38,80),(29,76),(24,69),(22,61),(24,54),(28,47)]
line(outline, 2.8)
for x in (39,68):
    a,b = points([(x-2,49),(x+2,55)])
    d.ellipse([a,b], fill=ink)
d.polygon(points([(51,60),(54,58),(57,60),(54,63)]), fill=ink)
for segment in ([(54,63),(51,67),(48,68),(46,65)],[(54,63),(57,67),(60,68),(62,65)],
                [(22,57),(35,60)],[(21,65),(34,65)],[(73,60),(86,57)],
                [(74,65),(87,65)],[(31,34),(35,41)],[(76,34),(72,41)]):
    line(segment)
target = root / "ios/App/Assets.xcassets/AppIcon.appiconset/cat.png"
im.resize((1024,1024), Image.Resampling.LANCZOS).save(target)
