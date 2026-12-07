"""Tokens e utilitários do design system Vera Aizomé (tema claro) para imagens estáticas 1600x900."""
import os
from PIL import Image, ImageDraw, ImageFont

FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts')   # woff2 do design system Vera Aizomé (SIL OFL 1.1)
W, H, S = 1600, 900, 2

# ---- tokens (tema claro) ----
AI900 = (0x1c, 0x2f, 0x5a); AI800 = (0x12, 0x4a, 0x68); AI700 = (0x16, 0x5e, 0x83)
AI500 = (0x3a, 0x7f, 0xa8); AI100 = (0xe3, 0xf0, 0xf3)
ON_AI = (255, 255, 255); ON_KON = (255, 255, 255)
INK = (0x1e, 0x24, 0x30); INK_MUTED = (0x53, 0x5c, 0x68)
LINE = (0xcf, 0xd4, 0xda); LINE_STRONG = (0x7f, 0x89, 0x95)
SURFACE = (0xf7, 0xf7, 0xf4); RAISED = (255, 255, 255)
CHA700 = (0x8a, 0x45, 0x10); CHA100 = (0xf6, 0xe8, 0xda)
WAIT = (0xe6, 0xe8, 0xeb)      # cinza neutro entre surface e line, para os blocos de espera

_fc = {}
def font(sz, b=False, mono=False):
    k = (sz, b, mono)
    if k not in _fc:
        fam = 'AtkinsonHyperlegibleMono' if mono else 'AtkinsonHyperlegibleNext'
        _fc[k] = ImageFont.truetype(os.path.join(FONTS, f'{fam}-{"Bold" if b else "Regular"}.woff2'), int(sz * S))
    return _fc[k]
def tw(s, sz, b=False, mono=False): return font(sz, b, mono).getlength(s) / S
def P(x, y): return (x * S, y * S)
def blend(c, a, base): return tuple(int(round(base[i] + (c[i] - base[i]) * a)) for i in range(3))

class Canvas:
    def __init__(self):
        self.img = Image.new('RGB', (W * S, H * S), SURFACE)
        self.d = ImageDraw.Draw(self.img)

    def text(self, xy, s, sz, col, b=False, anchor='lm', mono=False):
        self.d.text(P(*xy), s, font=font(sz, b, mono), fill=col, anchor=anchor)

    def dashed_v(self, x, y0, y1, col, w=1.2, dash=4, gap=6):
        n = y0
        while n < y1:
            self.d.line([P(x, n), P(x, min(n + dash, y1))], fill=col, width=int(w * S)); n += dash + gap

    def top(self, eyebrow, title, subtitle, h=160, sub_sz=24):
        """Barra de topo em ai-900 com tatejima à direita (uso institucional)."""
        d = self.d
        d.rectangle([P(0, 0), P(W, h)], fill=AI900)
        x0 = W - 16 - 96; k = x0 + 9
        stripe = blend(ON_KON, 0.14, AI900)
        while k < W - 16:
            d.line([P(k, 0), P(k, h)], fill=stripe, width=int(1 * S)); k += 10
        self.text((60, 38), eyebrow, 14, blend(ON_KON, 0.82, AI900), True)
        self.text((60, 82), title, 40, ON_KON, True)
        if subtitle: self.text((60, 128), subtitle, sub_sz, blend(ON_KON, 0.92, AI900))

    def icon(self, name, x, y, col, size=24):
        """Ícones Lucide (traço 2px) desenhados na grade 24x24: hourglass, circle-check."""
        d = self.d; k = size / 24; w = int(2 * k * S)
        def L(pts): d.line([P(x + px * k, y + py * k) for px, py in pts], fill=col, width=w, joint='curve')
        if name == 'hourglass':
            L([(5, 2), (19, 2)]); L([(5, 22), (19, 22)])
            L([(7, 2), (7, 6), (12, 12), (17, 6), (17, 2)])
            L([(7, 22), (7, 18), (12, 12), (17, 18), (17, 22)])
        elif name == 'circle-check':
            d.ellipse([P(x + 2 * k, y + 2 * k), P(x + 22 * k, y + 22 * k)], outline=col, width=w)
            L([(9, 12), (11, 14), (15, 10)])
        r = w // 2
        return

    def header(self, y, icon, word, word_col, rest, right):
        self.icon(icon, 60, y - 12, word_col)
        self.text((94, y), word, 22, word_col, True)
        self.text((94 + tw(word + ' ', 22, True), y), rest, 22, INK)
        if right: self.text((W - 60, y), right, 16, word_col, True, 'rm')

    def save(self, path):
        self.img.resize((W, H), Image.LANCZOS).save(path, optimize=True)
