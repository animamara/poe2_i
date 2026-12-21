"""Legge un livello di un foglio DDS BC1 (array DX10, compresso zstd) dei dati di PoB2."""
import struct
import zstandard
from PIL import Image

_cache = {}

def _carica(path):
    if path not in _cache:
        raw = zstandard.ZstdDecompressor().stream_reader(open(path, 'rb')).read()
        assert raw[:4] == b'DDS ' and raw[84:88] == b'DX10'
        w = struct.unpack('<I', raw[16:20])[0]
        mips = max(1, struct.unpack('<I', raw[28:32])[0])
        per, s = 0, w
        for _ in range(mips):
            b = max(1, (s + 3) // 4)
            per += b * b * 8
            s //= 2
        _cache[path] = (raw[148:], w, per)
    return _cache[path]

def _c565(c):
    return ((c >> 11 & 31) * 255 // 31, (c >> 5 & 63) * 255 // 63, (c & 31) * 255 // 31)

def livello(path, layer):
    """layer parte da 0."""
    dati, w, per = _carica(path)
    off = layer * per
    img = Image.new('RGBA', (w, w))
    px = img.load()
    n = w // 4
    for by in range(n):
        for bx in range(n):
            o = off + (by * n + bx) * 8
            c0, c1, bits = struct.unpack('<HHI', dati[o:o + 8])
            a, b = _c565(c0), _c565(c1)
            if c0 > c1:
                pal = [a + (255,), b + (255,), tuple((2 * x + y) // 3 for x, y in zip(a, b)) + (255,), tuple((x + 2 * y) // 3 for x, y in zip(a, b)) + (255,)]
            else:
                pal = [a + (255,), b + (255,), tuple((x + y) // 2 for x, y in zip(a, b)) + (255,), (0, 0, 0, 0)]
            for i in range(16):
                px[bx * 4 + i % 4, by * 4 + i // 4] = pal[bits >> (2 * i) & 3]
    return img
