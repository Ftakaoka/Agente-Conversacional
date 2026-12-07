"""Cascata x time desde a indicação, no design system Vera Aizomé (1600x900), versão para projeção.
Revisado pelo crivo de UX/UI (fundo da sala, tela de baixa nitidez): mensagem em 24 px, sem rótulos de 16 px à direita,
título sem contagem, chamada só no slide seguinte do par."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from aizome import *

OUT = os.path.dirname(os.path.abspath(__file__))
X0, X1 = 360, 1480
def xm(x): return X0 + (x - 170) / 410 * (X1 - X0)
XW = xm(496)

c = Canvas(); d = c.d
c.top('CUIDADO PRÉ-OPERATÓRIO', 'Mesmos profissionais. Outra conversa.',
      'Maria, 72 anos, coronariopata: risco que pede time.')

def dot(x, y, r, fill, lab, sz=13, col=ON_KON):
    d.ellipse([P(x - r, y - r), P(x + r, y + r)], fill=fill)
    if lab: d.text(P(x, y + 0.5), lab, font=font(sz, True), fill=col, anchor='mm')
def bar(x0, x1, y, col, th=18):
    d.rounded_rectangle([P(x0, y - th / 2), P(x1, y + th / 2)], radius=int(2 * S), fill=col)
def dashed(p0, p1, col, w=3.0, dash=7, gap=5):
    (x0, y0), (x1, y1) = p0, p1; L = math.hypot(x1 - x0, y1 - y0); n = 0
    while n < L:
        e = min(n + dash, L)
        d.line([P(x0 + (x1 - x0) * n / L, y0 + (y1 - y0) * n / L), P(x0 + (x1 - x0) * e / L, y0 + (y1 - y0) * e / L)],
               fill=col, width=int(w * S)); n += dash + gap
def arrowhead(p0, p1, col, size=11):
    a = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    d.polygon([P(*p1), P(p1[0] - size * math.cos(a - .5), p1[1] - size * math.sin(a - .5)),
               P(p1[0] - size * math.cos(a + .5), p1[1] - size * math.sin(a + .5))], fill=col)
def envelope(x, y, sc=2.4):
    w, h = 6 * sc, 4.5 * sc
    d.rectangle([P(x - w, y - h), P(x + w, y + h)], fill=RAISED, outline=INK_MUTED, width=int(2 * S))
    d.line([P(x - w, y - h), P(x, y + h * .25), P(x + w, y - h)], fill=INK_MUTED, width=int(2 * S))

for x in (X0, XW, X1):
    c.dashed_v(x, 232, 404, LINE); c.dashed_v(x, 505, 722, LINE)

# ---------- Hoje ----------
c.header(205, 'hourglass', 'Hoje', CHA700, 'cuidado em cascata', '')
ROWS = {'C': 250, 'Ca': 288, 'Ex': 326, 'A': 364}
LABEL = {'C': 'Cirurgião', 'Ca': 'Cardiologista', 'Ex': 'Exames', 'A': 'Anestesista'}
for k, y in ROWS.items():
    d.line([P(X0, y), P(X1, y)], fill=LINE, width=int(1 * S))
    c.text((336, y), LABEL[k], 20, INK, False, 'rm')
for k, a, b, col in [('C', 170, 228, AI500), ('Ca', 262, 318, AI500), ('Ex', 340, 420, AI500),
                     ('Ca', 440, 468, AI500), ('A', 496, 518, AI500), ('A', 518, 572, AI100)]:
    bar(xm(a), xm(b), ROWS[k], col)
for (xa, ka), (xb, kb) in [((228, 'C'), (262, 'Ca')), ((318, 'Ca'), (340, 'Ex')),
                           ((420, 'Ex'), (440, 'Ca')), ((468, 'Ca'), (496, 'A'))]:
    ya, yb = ROWS[ka], ROWS[kb]; dy = 1 if yb > ya else -1
    q0 = (xm(xa) + 4, ya + 12 * dy); q1 = (xm(xb) - 6, yb - 13 * dy)
    dashed(q0, q1, INK_MUTED); arrowhead(q0, q1, INK_MUTED)
    envelope((q0[0] + q1[0]) / 2 + 20, (q0[1] + q1[1]) / 2 - 8)
dot(X1, ROWS['A'], 17, INK, 'M', 18)
y = 392
d.line([P(XW, y), P(X1, y)], fill=CHA700, width=int(2.5 * S))
for x in (XW, X1): d.line([P(x, y - 7), P(x, y)], fill=CHA700, width=int(2.5 * S))
c.text((XW - 16, y), 'o anestesista conhece Maria 1 semana antes', 24, CHA700, True, 'rm')

d.line([P(60, 432), P(W - 60, 432)], fill=LINE, width=int(1.2 * S))

# ---------- E se ----------
c.header(474, 'circle-check', 'E se', AI700, 'o time começa junto', '')
LY = 600
d.rounded_rectangle([P(X0, LY - 9), P(X1, LY + 9)], radius=int(2 * S), fill=AI700)
STOPS = [(X0, '1', 'risco e plano|com Maria'), (xm(290), '2', 'exames conforme|protocolo institucional'),
         (xm(395), '3', 'otimização de|condições modificáveis'), (XW, '4', 'ajuste de|medicações')]
for x, n, lab in STOPS:
    d.polygon([P(x, LY - 11), P(x + 11, LY), P(x, LY + 11), P(x - 11, LY)], fill=RAISED, outline=INK, width=int(1.8 * S))
    l1, _, l2 = lab.partition('|')
    xl = x - 22 if n == '1' else x - (tw(n, 20, True, True) + 8 + tw(l1, 20)) / 2
    c.text((xl, 666), n, 20, INK, True, 'lm', mono=True)
    xt = xl + tw(n, 20, True, True) + 8
    c.text((xt, 666), l1, 20, INK)
    if l2: c.text((xt, 690), l2, 20, INK)
R = 50; pos = {}
for k, ang in (('C', -90), ('Ca', 150), ('A', 30)):
    pos[k] = (X0 + R * math.cos(math.radians(ang)), LY + R * math.sin(math.radians(ang)))
ks = ['C', 'Ca', 'A']
for i in range(3): d.line([P(*pos[ks[i]]), P(*pos[ks[(i + 1) % 3]])], fill=LINE_STRONG, width=int(2 * S))
for k in ks: dot(*pos[k], 20, AI900, k, 17 if k == 'Ca' else 20)
dot(X0, LY, 22, INK, 'M', 20)
dot(X1, LY, 20, INK, 'M', 20)
c.text((X0 + 34, 530), 'o anestesista conhece Maria na indicação', 24, AI700, True)

# ---------- Eixo ----------
d.line([P(X0, 722), P(X1, 722)], fill=LINE_STRONG, width=int(1.5 * S))
d.polygon([P(X1, 722), P(X1 - 11, 717), P(X1 - 11, 727)], fill=LINE_STRONG)
c.text((X0, 748), 'Indicação cirúrgica', 18, INK, True, 'mm')
c.text((XW - 10, 748), '1 semana antes', 18, INK, False, 'mm')
c.text((X1, 748), 'Cirurgia', 18, INK, True, 'mm')

c.text((W / 2, 840), 'Mesma data de cirurgia nos dois modelos. Eixo fora de escala.', 18, INK_MUTED, False, 'mm')

c.save(os.path.join(OUT, 'slide1_maria_contraste_cascata_x_time.png'))
print('ok')
