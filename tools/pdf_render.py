"""HTML -> PDF：用 Chrome 无头打印，避免表格行、文字、方框被分页截断，再加页码。

依赖：google-chrome（或 chromium）、pypdf、reportlab。
用法：python pdf_render.py input.html output.pdf
"""
import io
import shutil
import subprocess
import sys
import tempfile

# 把这段 CSS 放进 HTML 的 <style> 里：不让表格行、方框跨页切开
NO_SPLIT_CSS = '''
@page{size:A4;margin:12mm 11mm 14mm 11mm}
html{-webkit-print-color-adjust:exact;print-color-adjust:exact}
tr,td,th,li,img,svg,pre,.box{break-inside:avoid;page-break-inside:avoid}
h1,h2,h3{break-after:avoid;page-break-after:avoid}
p{orphans:3;widows:3}
'''


def _chrome():
    for name in ('google-chrome', 'chromium', 'chromium-browser', 'chrome'):
        if shutil.which(name):
            return name
    raise RuntimeError('找不到 Chrome / Chromium')


def html_to_pdf(html_path, pdf_path, page_numbers=True):
    raw = tempfile.mktemp(suffix='.pdf')
    subprocess.run([_chrome(), '--headless', '--no-sandbox', '--disable-gpu', '--no-pdf-header-footer',
                    '--print-to-pdf=' + raw, 'file://' + html_path],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if not page_numbers:
        shutil.move(raw, pdf_path)
        return
    from pypdf import PdfReader, PdfWriter
    from reportlab.pdfgen import canvas
    r, w = PdfReader(raw), PdfWriter()
    n = len(r.pages)
    for i, p in enumerate(r.pages):
        W, H = float(p.mediabox.width), float(p.mediabox.height)
        buf = io.BytesIO()
        cv = canvas.Canvas(buf, pagesize=(W, H))
        cv.setFont('Helvetica', 8)
        cv.drawCentredString(W / 2, 18, '%d / %d' % (i + 1, n))
        cv.save()
        p.merge_page(PdfReader(buf).pages[0])
        w.add_page(p)
    with open(pdf_path, 'wb') as f:
        w.write(f)


if __name__ == '__main__':
    import os
    html_to_pdf(os.path.abspath(sys.argv[1]), sys.argv[2])
