import io
import segno
import cv2
import numpy as np
import fitz
from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from reportlab.lib.colors import white, black

URL = "https://tomasmolinaarias.github.io/aprendo-jugando/"

SRC_PDF = r"C:/Users/tomas/Downloads/Infografia Aprendo jugando con QR.pdf"
BASE = r"C:\Users\tomas\Documents\COni\aprendo-jugando"
QR_PNG = BASE + r"\qr\qr-aprendo-jugando.png"
QR_SVG = BASE + r"\qr\qr-aprendo-jugando.svg"
OUT_PDF = BASE + r"\descargas\infografia-aprendo-jugando.pdf"

PAGE_W = 566.929
PAGE_H = 850.394
BOX_SIDE = 64.8
BOX_CX = 137.8
BOX_CY_FROM_BOTTOM = 211.5
BOX_RADIUS = 3.4
BORDER_MODULES = 2

# 1. QR codes (PNG >=1200px, SVG), error correction M, 4-module margin
qr = segno.make(URL, error='m')
qr.save(QR_PNG, scale=30, border=4, dark="black", light="white")
qr.save(QR_SVG, scale=10, border=4, dark="black", light="white")
print("QR PNG/SVG written")

# 2. Verify the PNG decodes back to the exact URL
img = cv2.imread(QR_PNG)
detector = cv2.QRCodeDetector()
decoded, points, _ = detector.detectAndDecode(img)
assert decoded == URL, f"QR PNG mismatch: {decoded!r}"
print("QR PNG verified:", decoded)

# 3. Build the vector overlay (white rounded box + QR modules) for the infographic page
matrix = [list(row) for row in qr.matrix]
n = len(matrix)  # modules without border
total_modules = n + BORDER_MODULES * 2
module = BOX_SIDE / total_modules

box_x0 = BOX_CX - BOX_SIDE / 2
box_y0 = BOX_CY_FROM_BOTTOM - BOX_SIDE / 2

buf = io.BytesIO()
c = canvas.Canvas(buf, pagesize=(PAGE_W, PAGE_H))
c.setFillColor(white)
c.roundRect(box_x0, box_y0, BOX_SIDE, BOX_SIDE, BOX_RADIUS, stroke=0, fill=1)
c.setFillColor(black)
qr_x0 = box_x0 + BORDER_MODULES * module
qr_y0_top = box_y0 + BOX_SIDE - BORDER_MODULES * module  # top-left origin in PDF (y grows up)
for row_i, row in enumerate(matrix):
    for col_i, v in enumerate(row):
        if v:
            x = qr_x0 + col_i * module
            y = qr_y0_top - (row_i + 1) * module
            c.rect(x, y, module, module, stroke=0, fill=1)
c.save()
buf.seek(0)
overlay_reader = PdfReader(buf)
overlay_page = overlay_reader.pages[0]
print("overlay built:", n, "x", n, "modules, module size", round(module, 3), "pt")

# 4. Merge over the original infographic page (covers the stale/old QR with a fresh one)
writer = PdfWriter(clone_from=SRC_PDF)
page = writer.pages[0]
page.merge_page(overlay_page)
with open(OUT_PDF, "wb") as f:
    writer.write(f)
print("merged PDF written:", OUT_PDF)

# 5. Verify the QR embedded in the final PDF reads correctly at 300dpi and 150dpi
doc = fitz.open(OUT_PDF)
pg = doc[0]
for dpi in (300, 150):
    pix = pg.get_pixmap(dpi=dpi)
    arr = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
    if pix.n == 4:
        arr = cv2.cvtColor(arr, cv2.COLOR_RGBA2BGR)
    else:
        arr = cv2.cvtColor(arr, cv2.COLOR_RGB2BGR)
    data, pts, _ = detector.detectAndDecode(arr)
    if data != URL:
        # anti-aliased rasterization at low dpi can blur module edges;
        # binarize like a real scanner/camera would before giving up
        gray = cv2.cvtColor(arr, cv2.COLOR_BGR2GRAY)
        _, th = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        th_bgr = cv2.cvtColor(th, cv2.COLOR_GRAY2BGR)
        data, pts, _ = detector.detectAndDecode(th_bgr)
    print(f"PDF @ {dpi} dpi -> {data!r}")
    assert data == URL, f"PDF QR mismatch at {dpi}dpi: {data!r}"
print("All checks passed.")
