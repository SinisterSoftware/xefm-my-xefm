import io
import os


def _scoop():
    return os.environ.get("SCOOP") or os.path.join(os.path.expanduser("~"), "scoop")


def open_pdf_first_page(data):
    """First page of a PDF, rendered by Ghostscript."""
    import subprocess
    import tempfile
    from PIL import Image
    gs = os.path.join(_scoop(), "apps", "ghostscript", "current", "bin", "gswin64c.exe")
    with tempfile.TemporaryDirectory() as d:
        src = os.path.join(d, "in.pdf")
        out = os.path.join(d, "out.png")
        with open(src, "wb") as f:
            f.write(data)
        subprocess.run([gs, "-dSAFER", "-dBATCH", "-dNOPAUSE", "-dFirstPage=1", "-dLastPage=1",
                        "-sDEVICE=png16m", "-r120", f"-sOutputFile={out}", src],
                       check=True, capture_output=True, timeout=60,
                       creationflags=0x08000000)
        with Image.open(out) as im:
            return im.convert("RGB")


def open_magick(data):
    """Decode with ImageMagick (scoop): first frame as PNG."""
    import subprocess
    from PIL import Image
    exe = os.path.join(_scoop(), "apps", "imagemagick", "current", "magick.exe")
    args = [exe, "-quiet", "-[0]", "-auto-orient"]
    if data[128:132] == b"DICM":
        args += ["-level", "50.0%,51.63%", "-depth", "8"]
    r = subprocess.run(args + ["png:-"], input=data,
                       capture_output=True, check=True, timeout=60, creationflags=0x08000000)
    im = Image.open(io.BytesIO(r.stdout))
    im.load()
    return im


def open_svg(data):
    import cairosvg
    from PIL import Image
    return Image.open(io.BytesIO(cairosvg.svg2png(bytestring=data, dpi=300)))


def open_dwg_thumbnail(data):
    # Embedded preview in the DWG header (BMP is a DIB, so add a file header; 2013+ is PNG)
    import struct
    from PIL import Image
    ptr = struct.unpack_from("<I", data, 13)[0]
    count = data[ptr + 20]
    pos, best = ptr + 21, None
    for _ in range(count):
        code, start, size = struct.unpack_from("<BII", data, pos)
        pos += 9
        if code in (2, 4) and size:
            best = (code, start, size)
    if best is None:
        from PIL import ImageDraw
        ph = Image.new("RGB", (480, 120), "#303030")
        ImageDraw.Draw(ph).text((16, 52), "No embedded thumbnail (SAVETHUMBNAIL=0 or saved without preview)", fill="#dddddd")
        return ph
    code, start, size = best
    img = data[start:start + size]
    if code == 2:
        hdr = struct.unpack_from("<I", img, 0)[0]
        bits = struct.unpack_from("<H", img, 14)[0]
        off = 14 + hdr + (0 if bits > 8 else 4 * (1 << bits))
        img = b"BM" + struct.pack("<IHHI", 14 + len(img), 0, 0, off) + img
    return Image.open(io.BytesIO(img))
