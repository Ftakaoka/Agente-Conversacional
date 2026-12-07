"""Duas réguas, mesmos marcos (indicação e cirurgia): Hoje x E se. Estilo pitch (YC): uma ideia, poucas palavras,
contraste pela forma. Design system Vera Aizomé, 1600x900, para projeção."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from aizome import *

OUT = os.path.dirname(os.path.abspath(__file__))
X0, X1 = 360, 1480
COLS = [X0 + 18, 800, 1160]                                  # pares alinhados: centro · forma · papel do paciente
TH = 28

c = Canvas(); d = c.d
c.top('CUIDADO PRÉ-OPERATÓRIO', 'Mesmo intervalo. Outro cuidado.', '', h=130)

def ruler(y, pieces, col):
    for a, b in pieces:
        d.rounded_rectangle([P(a, y - TH / 2), P(b, y + TH / 2)], radius=int(4 * S), fill=col)

def marker(x, y, col, label, anchor):
    d.line([P(x, y - TH / 2 - 14), P(x, y + TH / 2 + 4)], fill=col, width=int(4 * S))
    d.polygon([P(x, y - TH / 2 - 26), P(x + 9, y - TH / 2 - 14), P(x - 9, y - TH / 2 - 14)], fill=col)
    c.text((x - 14 if anchor == 'rm' else x + 14, y - TH / 2 - 26), label, 24, col, True, anchor)

def attrs(y, words, col):
    for x, (w, b) in zip(COLS, words):
        c.text((x, y), w, 26, col, b, 'lm')

# marcos comuns
for x in (X0, X1):
    c.dashed_v(x, 200, 640, LINE_STRONG, w=1.5)
c.text((X0, 668), 'Indicação da cirurgia', 22, INK, True, 'mm')
c.text((X1, 668), 'Cirurgia', 22, INK, True, 'mm')

# ---------- Hoje ----------
YH = 282
c.text((60, YH), 'Hoje', 32, CHA700, True)
ruler(YH, [(X0, 520), (575, 705), (760, 900), (955, 1090), (1250, X1)], LINE_STRONG)
marker(1250, YH, CHA700, 'estratificação de risco tardia', 'rm')
attrs(YH + 64, [('centrado no prestador', True), ('fragmentado', True), ('paciente passivo', True)], INK)

# ---------- E se ----------
YE = 517
c.text((60, YE), 'E se', 32, AI700, True)
ruler(YE, [(X0, X1)], AI700)
marker(X0, YE, AI700, 'estratificação de risco na indicação', 'lm')
attrs(YE + 64, [('centrado no paciente', True), ('integrado', True), ('paciente proativo', True)], INK)

c.text((W / 2, 790), 'Estratifique o risco. Se o risco pedir, converse em time, com o paciente.', 26, AI700, True, 'mm')

c.save(os.path.join(OUT, 'slide_reguas_hoje_x_e_se.png'))
print('ok')
