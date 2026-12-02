import numpy as np
from PIL import Image

SRC = r"C:\Users\tomas\Documents\COni\aprendo-jugando\img\tren.webp"
OUT = r"C:\Users\tomas\Documents\COni\aprendo-jugando\img\tren-transparente.webp"

KEY = np.array([229, 243, 252], dtype=np.float32)
T1, T2 = 8.0, 42.0  # fully transparent below T1, fully opaque above T2, ramp between

im = Image.open(SRC).convert("RGB")
arr = np.asarray(im, dtype=np.float32)
dist = np.sqrt(((arr - KEY) ** 2).sum(axis=2))

alpha = np.clip((dist - T1) / (T2 - T1), 0, 1) * 255
alpha = alpha.astype(np.uint8)

rgba = np.dstack([arr.astype(np.uint8), alpha])
out = Image.fromarray(rgba, mode="RGBA")
out.save(OUT, lossless=True)
print("saved", OUT, out.size)
print("transparent px:", int((alpha == 0).sum()), "/", alpha.size)
