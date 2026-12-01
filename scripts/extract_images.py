import re, base64, os

SRC = r"C:\Users\tomas\Downloads\aprendo-jugando.html"
OUT = r"C:\Users\tomas\Documents\COni\aprendo-jugando\img"

html = open(SRC, encoding="utf-8").read()

# order of names matching the alt-text sequence found in the source html
names = ["sol", "tren", "video", "infografia"] + [f"c{str(i).zfill(2)}" for i in range(1, 21)]

pattern = re.compile(r'<img[^>]*?src="data:(image/[a-zA-Z0-9.+-]+);base64,([^"]*)"[^>]*>')
matches = list(pattern.finditer(html))
print("found", len(matches), "data-uri images, expected", len(names))

for name, m in zip(names, matches):
    mime, data = m.group(1), m.group(2)
    ext = "webp" if "webp" in mime else mime.split("/")[-1]
    raw = base64.b64decode(data)
    path = os.path.join(OUT, f"{name}.{ext}")
    with open(path, "wb") as f:
        f.write(raw)
    print(name, ext, len(raw), "bytes")
