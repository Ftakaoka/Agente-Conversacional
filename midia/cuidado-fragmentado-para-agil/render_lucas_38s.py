"""Segundo vídeo da série: Lucas, 28 anos, maratonista saudável, artroscopia de joelho (menisco).
Mesma regra do vídeo de Maria (estratificar o risco na indicação), resposta proporcional:
risco baixo -> um contato, sem exames de rotina (diretriz AHA/ACC 2026, Fig. 1; exames de rotina COR 3).
Ato 1: cascata de rotina, com o ECG de atleta (bradicardia sinusal) lido como "alterado" puxando o eco.
Ato 2: duas faixas (Hoje x E se). Ato 3: "Mesma regra. Menos contatos." + chamado à ação idêntico ao de Maria.
640x360, 24 fps, 38 s. Desenha em 2x e reduz (antialiasing)."""
import math, subprocess, os, sys
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.dirname(os.path.abspath(__file__))
W, H, S, FPS, DUR = 640, 360, 2, 24, 38.0

BG = (247, 247, 244); INK = (34, 34, 34); MUTED = (115, 115, 110)
GRID = (205, 205, 198); LINK = (150, 150, 144); WARN = (190, 95, 15)
GO = (30, 118, 92); PAT = (45, 45, 45); WHITE = (255, 255, 255)
COL = {'C': (47, 109, 181), 'Ca': (200, 65, 59), 'Ex': (128, 128, 122), 'A': (40, 140, 108)}
LABEL = {'C': 'Cirurgião', 'Ca': 'Cardiologista', 'Ex': 'Exames', 'A': 'Anestesista'}
X0, X1, XW = 170, 580, 496            # indicação, cirurgia, 1 semana antes
NAME, INI = 'Lucas', 'L'
WANT = 'Quero correr a próxima maratona.'

# ---------- Cascata (tempo da cascata, tc) ----------
BARS = [('C', 170, 228, 1.0, 2.0, .85), ('Ca', 262, 310, 4.2, 5.0, .85),
        ('Ex', 330, 366, 6.0, 6.8, .85), ('Ex', 384, 420, 7.9, 8.7, .85),       # ECG, eco
        ('Ca', 440, 468, 9.3, 9.9, .85), ('A', 496, 518, 10.7, 11.5, .85), ('A', 518, 572, 11.5, 12.3, .35)]
ACTIVE = {'C': 1.0, 'Ca': 3.1, 'Ex': 6.0, 'A': 10.7}
# envelopes que Lucas carrega: (palavra, quem entrega, de, para, aparece, sai, entrega)
ENV = [('risco', 'C', (228, 'C'), (262, 'Ca'), 2.0, 2.3, 4.1),
       ('exames', 'Ca', (310, 'Ca'), (330, 'Ex'), 5.0, 5.3, 5.9),
       ('eco', 'Ex', (366, 'Ex'), (384, 'Ex'), 6.9, 7.1, 7.8),
       ('resultados', 'Ex', (420, 'Ex'), (440, 'Ca'), 8.7, 8.9, 9.2),
       ('relatório', 'Ca', (468, 'Ca'), (496, 'A'), 9.9, 10.0, 10.6)]
PATH = [(0, 1.0, 'stay', (170, 'C')), (1.0, 2.0, 'bar', 0), (2.0, 2.3, 'stay', (228, 'C')),
        (2.3, 3.1, 'hopxy', ((228, 'C'), (194, 'Ca'))), (3.1, 3.9, 'stay', (194, 'Ca')),
        (3.9, 4.1, 'line', ((194, 'Ca'), (262, 'Ca'))), (4.1, 4.2, 'stay', (262, 'Ca')), (4.2, 5.0, 'bar', 1),
        (5.0, 5.3, 'stay', (310, 'Ca')), (5.3, 5.9, 'hop', 1), (5.9, 6.0, 'stay', (330, 'Ex')), (6.0, 6.8, 'bar', 2),
        (6.8, 7.1, 'stay', (366, 'Ex')), (7.1, 7.8, 'hop', 2), (7.8, 7.9, 'stay', (384, 'Ex')), (7.9, 8.7, 'bar', 3),
        (8.7, 8.9, 'stay', (420, 'Ex')), (8.9, 9.2, 'hop', 3), (9.2, 9.3, 'stay', (440, 'Ca')), (9.3, 9.9, 'bar', 4),
        (9.9, 10.0, 'stay', (468, 'Ca')), (10.0, 10.6, 'hop', 4), (10.6, 10.7, 'stay', (496, 'A')), (10.7, 11.5, 'bar', 5),
        (11.5, 12.3, 'stay', (518, 'A')), (12.3, 12.8, 'hopxy', ((518, 'A'), (580, 'A'))), (12.8, 1e9, 'stay', (580, 'A'))]
TC_END = 12.8
TC_ECG = 6.8                       # o ECG de atleta vira "alterado?"
QX = [252, 241, 230, 219]          # fila de outros pacientes encaminhados de rotina
OTHER = (150, 150, 144)

FULL = dict(y={'C': 105, 'Ca': 145, 'Ex': 185, 'A': 225}, th=14, dx=146, dr=13, pr=16, lab=1.0, word=10, env=1.0)
MINI = dict(y={'C': 92, 'Ca': 104, 'Ex': 116, 'A': 128}, th=6, dx=160, dr=4.5, pr=6.5, lab=0.0, word=8, env=0.7)

# ---------- Ato 2: faixas ----------
TBEAT = [(20.4, 21.4, [0]), (23.2, 24.2, [1, 2]), (25.8, 26.8, [3, 4]), (28.2, 29.4, None)]  # "Hoje" pisca
STOP = (21.4, 23.2)                # o único contato: risco calculado na indicação
KEYS = [(19.4, X0), (24.2, X0), (28.0, X1)]
HC_Y, R = 215, 30
FADE = (32.2, 32.8)                # faixas saem para o novo mundo

NARR = [  # (t0, t1, prefixo, cor do prefixo, texto, tamanho, negrito, cor)
    (0.3, 2.4, None, None, 'Lucas, 28 anos, maratonista, saudável.', 13, False, INK),
    (2.4, 3.6, None, None, 'Artroscopia de joelho (menisco) indicada.', 13, False, INK),
    (3.6, 5.4, None, None, 'Por rotina, vai ao cardiologista, e espera na fila.', 13, False, INK),
    (5.4, 7.4, None, None, 'Pedido de exames de rotina: ECG…', 13, False, INK),
    (7.4, 9.6, None, None, 'ECG de atleta: bradicardia. “Alterado?” Vem o eco.', 13, False, INK),
    (9.6, 11.0, None, None, '…e o resultado volta ao cardiologista.', 13, False, INK),
    (11.0, 12.4, None, None, 'Leva o relatório ao anestesista.', 13, False, INK),
    (12.4, 13.9, None, None, 'O anestesista avalia e reencontra Lucas na cirurgia.', 13, False, INK),
    (13.9, 15.6, None, None, 'O anestesista conhece Lucas 1 semana antes.', 14, True, WARN),
    (15.6, 17.0, None, None, 'E se…?', 22, True, INK),
    (19.0, 20.4, None, None, 'Mesmo paciente, mesmo dia. Outra decisão.', 13, False, INK),
    (20.4, 21.4, 'Hoje:', WARN, 'cardiologista por rotina', 13, False, INK),
    (21.4, 23.2, 'E se:', GO, 'risco calculado na indicação', 13, False, INK),
    (23.2, 24.2, 'Hoje:', WARN, 'ECG de atleta vira “alteração”', 13, False, INK),
    (24.2, 25.8, 'E se:', GO, 'nenhum exame de rotina', 13, False, INK),
    (25.8, 26.8, 'Hoje:', WARN, 'relatório ao anestesista', 13, False, INK),
    (26.8, 28.2, 'E se:', GO, 'o anestesista já o conhece', 13, False, INK),
    (28.2, 29.4, None, None, 'Mesmo dia de cirurgia.', 13, False, INK),
    (29.4, 32.2, None, None, 'Mesma regra. Menos contatos.', 16, True, INK),
]

FR = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
_fc = {}
def font(sz, bold=False):
    k = (sz, bold)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(FB if bold else FR, int(sz * S))
    return _fc[k]
def tw(s, sz, bold=False): return font(sz, bold).getlength(s) / S

def clamp(x): return max(0.0, min(1.0, x))
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)
def prog(t, a, b): return ease((t - a) / (b - a))
def window(t, a, b, r=0.15): return prog(t, a - r, a + r) * (1 - prog(t, b - r, b + r))
def lerp(a, b, p): return a + (b - a) * p
def mix(c, a, base=BG): return tuple(int(round(base[i] + (c[i] - base[i]) * clamp(a))) for i in range(3))
def P(x, y): return (x * S, y * S)
def arc(p0, p1, p, h): return (lerp(p0[0], p1[0], p), lerp(p0[1], p1[1], p) - h * math.sin(math.pi * p))

def text(d, xy, s, sz, col, a, bold=False, anchor='mm'):
    if a <= 0.01: return
    d.text(P(*xy), s, font=font(sz, bold), fill=mix(col, a), anchor=anchor)

def dashed(d, p0, p1, col, a, w=1.5, dash=4, gap=3):
    if a <= 0.01: return
    (x0, y0), (x1, y1) = p0, p1
    L = math.hypot(x1 - x0, y1 - y0); n = 0.0
    if L < 1: return
    while n < L:
        e = min(n + dash, L)
        d.line([P(lerp(x0, x1, n / L), lerp(y0, y1, n / L)), P(lerp(x0, x1, e / L), lerp(y0, y1, e / L))],
               fill=mix(col, a), width=max(1, int(w * S)))
        n += dash + gap

def arrowhead(d, p0, p1, col, a, size=5):
    if a <= 0.01: return
    ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    pts = [p1, (p1[0] - size * math.cos(ang - 0.5), p1[1] - size * math.sin(ang - 0.5)),
           (p1[0] - size * math.cos(ang + 0.5), p1[1] - size * math.sin(ang + 0.5))]
    d.polygon([P(*q) for q in pts], fill=mix(col, a))

def bar(d, x0, x1, y, col, a, th=14):
    if a <= 0.01 or x1 - x0 < 0.5: return
    d.rounded_rectangle([P(x0, y - th / 2), P(max(x1, x0 + 1), y + th / 2)], radius=int(th / 2 * S), fill=mix(col, a))

def dot(d, x, y, r, col, label, a=1.0, txt=WHITE, sz=11):
    if a <= 0.01: return
    d.ellipse([P(x - r, y - r), P(x + r, y + r)], fill=mix(col, a))
    if label:
        d.text(P(x, y + 0.5), label, font=font(sz, True), fill=mix(txt, a, mix(col, a)), anchor='mm')

def envelope(d, c, col, a, sc=1.0):
    if a <= 0.01: return
    x, y = c; w, h = 6 * sc, 4.5 * sc
    d.rectangle([P(x - w, y - h), P(x + w, y + h)], fill=mix(WHITE, a), outline=mix(col, a), width=max(1, int(1.3 * S * sc)))
    d.line([P(x - w, y - h), P(x, y + h * 0.25), P(x + w, y - h)], fill=mix(col, a), width=max(1, int(1.3 * S * sc)))

def rewind_icon(d, c, a, s=7):
    if a <= 0.01: return
    x, y = c
    for dx in (0, s):
        d.polygon([P(x + dx, y - s), P(x + dx, y + s), P(x + dx - s * 1.2, y)], fill=mix(MUTED, a))

# ---------- Geometria e cascata ----------
def gmix(m):
    g = {k: lerp(FULL[k], MINI[k], m) for k in ('th', 'dx', 'dr', 'pr', 'lab', 'env')}
    g['y'] = {k: lerp(FULL['y'][k], MINI['y'][k], m) for k in FULL['y']}
    g['word'] = FULL['word'] if m < 0.5 else MINI['word']
    return g

def pt(G, p): return (p[0], G['y'][p[1]])

def env_arrow(G, k):
    """Seta tracejada de um encaminhamento; na mesma linha (ECG -> eco) passa por cima da barra."""
    off = G['th'] * 0.65
    p0, p1 = pt(G, ENV[k][2]), pt(G, ENV[k][3])
    if abs(p1[1] - p0[1]) < 0.5:
        return (p0[0] + 3, p0[1] - off), (p1[0] - 4, p1[1] - off)
    dy = 1 if p1[1] > p0[1] else -1
    return (p0[0] + 3, p0[1] + off * dy), (p1[0] - 4, p1[1] - (off + 1) * dy)

def pat_pos(tc, G):
    hop_h = 16 * G['th'] / 14
    for t0, t1, kind, arg in PATH:
        if t0 <= tc < t1:
            if kind == 'stay': return pt(G, arg)
            p = ease((tc - t0) / (t1 - t0))
            if kind == 'hop': return arc(pt(G, ENV[arg][2]), pt(G, ENV[arg][3]), p, hop_h)
            if kind == 'hopxy': return arc(pt(G, arg[0]), pt(G, arg[1]), p, hop_h)
            if kind == 'line': return arc(pt(G, arg[0]), pt(G, arg[1]), p, 0)
            k, x0, x1, ta, tb, _ = BARS[arg]
            return (lerp(x0, x1, clamp((tc - ta) / (tb - ta))), G['y'][k])
    return pt(G, (580, 'A'))

def delivered(tc): return sum(1 for e in ENV if tc >= e[6])

def draw_cascade(d, tc, G, a, a_pat, focusA=0.0):
    def am(k): return a * (1 - 0.72 * focusA) if k != 'A' else a
    for k, y in G['y'].items():
        if G['lab'] > 0.01:
            d.line([P(X0, y), P(X1, y)], fill=mix(GRID, am(k) * 0.5 * G['lab']), width=int(1 * S))
            text(d, (G['dx'] - 20, y), LABEL[k], 12, INK, am(k) * G['lab'], False, 'rm')
    for k, x0, x1, ta, tb, op in BARS:
        if tc >= ta:
            bar(d, x0, lerp(x0, x1, clamp((tc - ta) / (tb - ta))), G['y'][k], COL[k], op * am(k), G['th'])
    # ECG de atleta lido como "alterado?"
    small = G['th'] < 10
    text(d, (348, G['y']['Ex'] - G['th'] * 1.1 - (2 if small else 5)), '?', 8 if small else 14, WARN,
         prog(tc, TC_ECG, TC_ECG + 0.3) * am('Ex'), True)
    w = 1.0 + 0.5 * (G['th'] - 6) / 8
    for i, (word, giver, src, dst, ta, hs, dl) in enumerate(ENV):
        aa = prog(tc, hs - 0.2, hs + 0.1) * a * (1 - 0.72 * focusA)
        q0, q1 = env_arrow(G, i)
        dashed(d, q0, q1, MUTED, aa, w=w)
        arrowhead(d, q0, q1, MUTED, aa, size=3 + 2 * G['env'])
    for k, y in G['y'].items():
        act = lerp(0.22, 1.0, prog(tc, ACTIVE[k] - 0.2, ACTIVE[k] + 0.1))
        dot(d, G['dx'], y, G['dr'], COL[k], k if G['dr'] > 8 else '', am(k) * act, sz=10 if len(k) > 1 else 11)
    if tc >= 2.3:
        rq = 4.5 * G['th'] / 14
        for i, qx in enumerate(QX):
            ls = 3.1 + 0.2 * i
            x = lerp(176, qx, ease((tc - 2.3) / 0.7))
            if tc >= ls: x = lerp(qx, 262, ease((tc - ls) / 0.2))
            dot(d, x, G['y']['Ca'], rq, OTHER, '', prog(tc, 2.3, 2.5) * (1 - prog(tc, ls + 0.1, ls + 0.2)) * am('Ca'))
    mp = pat_pos(tc, G)
    dot(d, mp[0], mp[1], G['pr'], PAT, INI if G['pr'] > 9 else '', a_pat, sz=13)
    for word, giver, src, dst, ta, hs, dl in ENV:
        if ta <= tc < dl + 0.3:
            ae = prog(tc, ta, ta + 0.2) * (1 - prog(tc, dl, dl + 0.3)) * a_pat
            ec = (mp[0] + G['pr'] * 0.95, mp[1] - G['pr'] * 0.95)
            envelope(d, ec, COL[giver], ae, G['env'])
            text(d, (ec[0], ec[1] - 6 * G['env'] - 6), word, G['word'], COL[giver], ae, True)
    return mp

def tc_at(t):
    if t < 17.0: return clamp((t - 1.0) / TC_END) * TC_END
    if t < 19.0: return lerp(TC_END, 0.0, ease((t - 17.0) / 2.0))
    return 0.0

def group_x(t):
    if t <= KEYS[0][0]: return X0
    for (t0, x0), (t1, x1) in zip(KEYS, KEYS[1:]):
        if t < t1: return lerp(x0, x1, ease((t - t0) / (t1 - t0)))
    return X1

def narr(d, t, y=320):
    for t0, t1, pre, pcol, s, sz, bold, col in NARR:
        a = prog(t, t0, t0 + 0.3) * (1 - prog(t, t1 - 0.25, t1))
        if a <= 0.01: continue
        if pre:
            wp = tw(pre + ' ', sz, True); ws = tw(s, sz, bold)
            x = W / 2 - (wp + ws) / 2
            text(d, (x, y), pre, sz, pcol, a, True, 'lm')
            text(d, (x + wp, y), s, sz, col, a, bold, 'lm')
        else:
            text(d, (W / 2, y), s, sz, col, a, bold)

# ---------- Quadro ----------
def speech(d, s_, tip, left, by, a):
    if a <= 0.01: return
    w_ = tw(s_, 10, True) + 14
    d.polygon([P(left, by + 2), P(left, by + 7), P(*tip)], fill=mix(WHITE, a), outline=mix(PAT, a))
    d.rounded_rectangle([P(left, by - 9), P(left + w_, by + 9)], radius=int(6 * S), fill=mix(WHITE, a),
                        outline=mix(PAT, a), width=int(1.4 * S))
    text(d, (left + w_ / 2, by + 0.5), s_, 10, INK, a, True)

def flash_handoff(d, k, p, a):
    """Faixa Hoje no ato 2: pisca só o encaminhamento k (envelope percorre a seta)."""
    if a <= 0.01: return
    q0, q1 = env_arrow(MINI, k)
    dashed(d, q0, q1, WARN, a, w=1.3)
    arrowhead(d, q0, q1, WARN, a, size=4.5)
    e = ease(p)
    envelope(d, (lerp(q0[0], q1[0], e), lerp(q0[1], q1[1], e) - 6), WARN, a, 0.8)

def frame(t):
    img = Image.new('RGB', (W * S, H * S), BG)
    d = ImageDraw.Draw(img)
    a_in = prog(t, 0, 0.8)
    out = 1 - prog(t, *FADE)

    # Títulos (sem título no ato 3: o chamado fala sozinho)
    text(d, (24, 24), 'Hoje: cuidado em cascata', 20, INK, a_in * (1 - prog(t, 17.0, 17.4)), True, 'lm')
    text(d, (24, 24), 'E se o risco decidisse o caminho?', 20, INK, prog(t, 19.4, 20.0) * (1 - prog(t, 29.0, 29.4)), True, 'lm')

    # Eixo comum
    for x in (X0, X1):
        dashed(d, (x, 80), (x, 265), GRID, a_in, w=1.2)
    dashed(d, (XW, 80), (XW, 265), GRID, a_in * 0.8, w=1.0, dash=2, gap=4)
    text(d, (X0, 282), 'Indicação cirúrgica', 11, INK, a_in, True)
    text(d, (X1, 282), 'Cirurgia', 11, INK, a_in, True)
    text(d, (XW - 8, 282), '1 semana antes', 10, MUTED, a_in)
    d.line([P(X0, 265), P(X1, 265)], fill=mix(GRID, a_in), width=int(1.2 * S))
    arrowhead(d, (X1 - 10, 265), (X1, 265), GRID, a_in, 6)

    # ----- Faixa "Hoje" -----
    tc = tc_at(t)
    m = prog(t, 19.0, 19.7)
    m2 = prog(t, 19.4, 20.4)
    on_t = max(window(t, a, b) for a, b, _ in TBEAT)
    if t < 20.3:   # ato 1, virada 1, rebobinar e encolher
        G = FULL if t < 19.0 else gmix(m)
        a_c = a_in * (1 - prog(t, 19.7, 20.3))
        a_p = prog(t, 0.2, 0.7) * (1 - prog(t, 19.4, 19.6))
        focusA = prog(t, 13.9, 14.4) * (1 - prog(t, 16.6, 17.0))
        mp = draw_cascade(d, tc, G, a_c, a_p, focusA)
        text(d, (mp[0], mp[1] - 26), NAME, 11, INK, prog(t, 0.3, 0.7) * (1 - prog(t, 2.0, 2.4)), True)
        speech(d, WANT, (184, 96), 198, 80, window(t, 0.6, 2.6, 0.2))
    if t >= 19.7:  # cascata estática e esmaecida; só o encaminhamento da vez pisca
        a_ghost = prog(t, 19.7, 20.3) * (0.3 + 0.25 * on_t) * out
        draw_cascade(d, TC_END, MINI, a_ghost, 0.0)
        for a, b, ks in TBEAT:
            f = window(t, a, b, 0.12)
            for k in (ks or []):
                flash_handoff(d, k, (t - a) / (b - a - 0.2), f)
        fA = window(t, 28.2, 29.4, 0.15)
        bar(d, XW, 518, MINI['y']['A'], COL['A'], 0.85 * fA, MINI['th'])
        bar(d, 518, 572, MINI['y']['A'], COL['A'], 0.35 * fA, MINI['th'])
        dot(d, X1, MINI['y']['A'], MINI['pr'], PAT, '', max(fA, 0.5 * prog(t, 28.2, 28.6)) * out)

    # Virada 1: congela no anestesista
    a_late = prog(t, 13.9, 14.3) * (1 - prog(t, 16.6, 17.0))
    if a_late > 0.01:
        y = 241
        d.line([P(XW, y), P(X1, y)], fill=mix(WARN, a_late), width=int(1.5 * S))
        for x in (XW, X1):
            d.line([P(x, y - 4), P(x, y)], fill=mix(WARN, a_late), width=int(1.5 * S))
    rewind_icon(d, (322, 68), window(t, 17.0, 19.0, 0.2))

    # Contador único: nasce no canto (ato 1) e desliza para a faixa Hoje (ato 2)
    n_iso = delivered(tc) if t < 19.0 else sum(len(ks) for a, b, ks in TBEAT if ks and t >= a + 0.7)
    mv = prog(t, 19.0, 20.0)
    s1 = f'contatos isolados: {n_iso}'
    a_cnt = prog(t, 1.8, 2.2) * out * (max(1 - mv, 0.75) if t < 29.4 else 1)
    sz = 11 if mv < 0.5 else 10
    text(d, (lerp(616 - tw(s1, 11, True), 24, mv), lerp(20, 110, mv)), s1, sz, WARN, a_cnt, True, 'lm')

    # ----- Faixa "E se" -----
    if t >= 19.0:
        on_b = max(window(t, 19.0, 20.7), window(t, *STOP), window(t, 24.2, 25.8), window(t, 26.8, 28.2),
                   window(t, 28.0, 46.0))
        ab = (0.4 + 0.6 * on_b) * prog(t, 19.4, 19.7)
        cx = group_x(t)
        det = prog(t, 24.2, 24.8)                   # o cardiologista não precisa seguir junto
        if t >= 24.2:
            for i, k in enumerate(['C', 'A']):
                yy = HC_Y - 3 + i * 3
                d.rectangle([P(X0, yy), P(cx, yy + 3)], fill=mix(COL[k], 0.85 * ab * prog(t, 24.2, 24.6)))
        text(d, (190, 250), 'cirurgia de baixo risco · paciente sem fatores de risco', 10, MUTED,
             ab * window(t, 21.7, 23.9, 0.2), False, 'lm')
        amk = prog(t, STOP[0], STOP[0] + 0.3) * ab
        if amk > 0.01:
            dia = [P(X0, HC_Y - 5), P(X0 + 5, HC_Y), P(X0, HC_Y + 5), P(X0 - 5, HC_Y)]
            d.polygon(dia, fill=mix(WHITE, amk), outline=mix(INK, amk), width=int(1.2 * S))
            text(d, (X0, 251), '1', 10, INK, amk, True)
        pos = {}
        for k in ['C', 'Ca', 'A']:
            ang = math.radians({'C': -90, 'Ca': 150, 'A': 30}[k])
            ox = X0 if k == 'Ca' else cx
            hx, hy = ox + R * math.cos(ang), HC_Y + R * math.sin(ang)
            pos[k] = arc((MINI['dx'], MINI['y'][k]), (hx, hy), m2, 10) if m2 < 1 else (hx, hy)
        a_link = prog(t, 20.0, 20.5) * ab
        if a_link > 0.01:
            lv = window(t, *STOP)
            for k0, k1, keep in (('C', 'A', 1.0), ('C', 'Ca', 1 - det), ('Ca', 'A', 1 - det)):
                if keep <= 0.02: continue
                d.line([P(*pos[k0]), P(*pos[k1])], fill=mix(LINK, a_link * keep * (0.35 + 0.65 * lv)),
                       width=int((1.3 + 0.9 * lv) * S))
            for k in ['C', 'Ca', 'A']:
                if a_link * lv > 0.02: dashed(d, pos[k], (cx, HC_Y), LINK, a_link * lv * 0.9, w=1.1)
        a_ca = max(ab * (1 - 0.6 * det), prog(t, 34.4, 34.9))
        for k in ['C', 'Ca', 'A']:
            dot(d, *pos[k], 10, COL[k], k, a_ca if k == 'Ca' else ab, sz=9 if k == 'Ca' else 10)
        mb = (X0, lerp(MINI['y']['C'], HC_Y, m2)) if m2 < 1 else (cx, HC_Y)
        dot(d, *mb, 12, PAT, INI, ab, sz=11)
        speech(d, WANT, (mb[0] + 12, mb[1] - 4), 226, 190, window(t, 21.6, 23.2, 0.2) * ab)

        a_lab = prog(t, 20.0, 20.5)
        text(d, (24, 94), 'Hoje', 12, WARN, a_lab * out, True, 'lm')
        la_b = a_lab * max(ab, 0.6) * out
        n_c = 1 if t >= STOP[0] else 0
        text(d, (24, 228), 'E se…', 12, GO, la_b, True, 'lm')
        text(d, (24, 243), f'contatos: {n_c}', 10, INK, la_b, t >= 29.4, 'lm')

    narr(d, t)

    # Novo mundo (espelha a virada 1) + chamado à ação idêntico ao de Maria + ponte entre os vídeos
    text(d, (W / 2, 150), 'A vaga que ele não precisava pode ser a de Maria.', 12, INK, prog(t, 34.4, 34.9))
    text(d, (W / 2, 302), 'O anestesista conhece Lucas no primeiro dia.', 12, INK, prog(t, 32.2, 32.7))
    text(d, (W / 2, 325), 'Na indicação.', 20, GO, prog(t, 32.9, 33.4), True)
    text(d, (W / 2, 347), 'Estratifique o risco. Se ele pedir, converse em time, com o paciente.', 11, MUTED, prog(t, 33.5, 34.0))

    return img.resize((W, H), Image.LANCZOS)

if __name__ == '__main__':
    checks = [float(x) for x in sys.argv[1:]]
    if checks:
        for c in checks:
            frame(c).save(os.path.join(OUT, f'check_{c:05.1f}.png'))
        sys.exit()
    mp4 = os.path.join(OUT, 'lucas_cascata_para_caminho_proporcional_38s.mp4')
    gif = os.path.join(OUT, 'lucas_cascata_para_caminho_proporcional_38s.gif')
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                           '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-pix_fmt', 'yuv420p',
                           '-crf', '23', '-movflags', '+faststart', mp4], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        ff.stdin.write(frame(i / FPS).tobytes())
    ff.stdin.close(); ff.wait()
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', mp4, '-vf',
                    'fps=12,split[a][b];[a]palettegen=max_colors=64[p];[b][p]paletteuse=dither=none',
                    '-loop', '0', gif], check=True)
    print(mp4, gif)
