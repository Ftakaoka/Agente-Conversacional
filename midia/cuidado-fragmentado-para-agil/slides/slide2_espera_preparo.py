"""Espera -> preparo, no design system Vera Aizomé (1600x900), versão para projeção.
Revisado pelo crivo de UX/UI (fundo da sala, tela de baixa nitidez): rótulos de espera em 20 px na cor principal,
barra do Hoje com contorno, sem legenda e sem rótulos de 16 px à direita, chamada única do par."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
from aizome import *

OUT = os.path.dirname(os.path.abspath(__file__))
X0, X1 = 230, 1450
def xm(x): return X0 + (x - 170) / 410 * (X1 - X0)
XW = xm(496)

c = Canvas(); d = c.d
c.top('CUIDADO PRÉ-OPERATÓRIO', 'O tempo é o mesmo. O que acontece nele muda.',
      'Maria, 72 anos, coronariopata: risco que pede time.')

def lines(cx, cy, s, sz, col, b):
    parts = s.split('|'); lh = round(sz * 1.2); y0 = cy - (len(parts) - 1) * lh / 2
    for i, p in enumerate(parts): c.text((cx, y0 + i * lh), p, sz, col, b, 'mm')

def segbar(y, h, segs, outline=None):
    layer = Image.new('RGB', c.img.size, SURFACE); ld = ImageDraw.Draw(layer)
    for x0, x1, fill, lab, tcol, b, sz in segs:
        ld.rectangle([P(xm(x0), y - h / 2), P(xm(x1), y + h / 2)], fill=fill)
    mask = Image.new('L', c.img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([P(X0, y - h / 2), P(X1, y + h / 2)], radius=int(6 * S), fill=255)
    c.img.paste(layer, (0, 0), mask)
    for x0, *_ in segs[1:]:
        d.line([P(xm(x0), y - h / 2), P(xm(x0), y + h / 2)], fill=SURFACE, width=int(3 * S))
    if outline:
        d.rounded_rectangle([P(X0, y - h / 2), P(X1, y + h / 2)], radius=int(6 * S), outline=outline, width=int(1.5 * S))
    for x0, x1, fill, lab, tcol, b, sz in segs:
        lines((xm(x0) + xm(x1)) / 2, y, lab, sz, tcol, b)

for x in (X0, XW, X1):
    c.dashed_v(x, 240, 372, LINE); c.dashed_v(x, 430, 615, LINE)

# ---------- Hoje: tempo de espera ----------
c.header(210, 'hourglass', 'Hoje', CHA700, 'tempo de espera', '')
YH, BH = 295, 64
segbar(YH, BH, [
    (170, 190, AI700, 'C', ON_AI, True, 16), (190, 262, WAIT, 'fila', INK, False, 20),
    (262, 282, AI700, 'Ca', ON_AI, True, 16), (282, 340, WAIT, 'exames', INK, False, 20),
    (340, 360, AI700, 'Ex', ON_AI, True, 16), (360, 436, WAIT, 'retorno', INK, False, 20),
    (436, 452, AI700, 'Ca', ON_AI, True, 16), (452, 496, WAIT, 'anestesista', INK, False, 20),
    (496, 516, AI700, 'A', ON_AI, True, 16), (516, 580, WAIT, 'cirurgia', INK, False, 20)], outline=LINE_STRONG)
# fusão com o slide 1: quando o anestesista conhece Maria (hoje)
yb = YH + BH / 2 + 18
d.line([P(XW, yb), P(X1, yb)], fill=CHA700, width=int(2.5 * S))
for x in (XW, X1): d.line([P(x, yb - 7), P(x, yb)], fill=CHA700, width=int(2.5 * S))
c.text((XW - 16, yb), 'o anestesista conhece Maria 1 semana antes', 24, CHA700, True, 'rm')

# ---------- E se: tempo de preparação ----------
c.header(400, 'circle-check', 'E se', AI700, 'tempo de preparação', '')
YE = 485
segbar(YE, BH, [
    (170, 250, AI700, 'risco e plano|com Maria', ON_AI, True, 20),
    (250, 330, AI800, 'exames conforme|protocolo institucional', ON_AI, True, 20),
    (330, 496, AI700, 'otimização de condições modificáveis', ON_AI, True, 20),
    (496, 580, AI800, 'ajuste de|medicações', ON_AI, True, 20)])
YP = YE + BH / 2 + 26
d.rounded_rectangle([P(X0, YP - 14), P(X1, YP + 14)], radius=int(2 * S), fill=AI100)
c.text((X0 + 16, YP), 'Maria se prepara: caminhar, nutrição, orientação', 18, AI700, True)
# fusão com o slide 1: quando o anestesista conhece Maria (e se)
ya = YP + 14 + 26
xa = xm(250)                                   # do primeiro contato (risco e plano com Maria)
d.line([P(X0, ya), P(xa, ya)], fill=AI700, width=int(2.5 * S))
for x in (X0, xa): d.line([P(x, ya - 7), P(x, ya)], fill=AI700, width=int(2.5 * S))
c.text((xa + 16, ya), 'o anestesista conhece Maria na indicação', 24, AI700, True)

# ---------- Eixo comum ----------
d.line([P(X0, 615), P(X1, 615)], fill=LINE_STRONG, width=int(1.5 * S))
d.polygon([P(X1, 615), P(X1 - 11, 610), P(X1 - 11, 620)], fill=LINE_STRONG)
c.text((X0, 641), 'Indicação cirúrgica', 18, INK, True, 'mm')
c.text((XW, 641), '1 semana antes', 18, INK, False, 'mm')
c.text((X1, 641), 'Cirurgia', 18, INK, True, 'mm')

# ---------- Chamado (único do par) ----------
c.text((W / 2, 730), 'Estratifique o risco. Se o risco pedir, converse em time, com o paciente.', 24, AI700, True, 'mm')
c.text((W / 2, 815), 'Proporções ilustrativas, não medidas. Mesma data de cirurgia nos dois modelos.', 18, INK_MUTED, False, 'mm')

c.save(os.path.join(OUT, 'slide2_maria_espera_para_preparo.png'))
print('ok')
