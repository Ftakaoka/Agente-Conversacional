"""Animação: cuidado fragmentado (Gantt em cascata, com tarefas) -> cuidado integrado.
640x360, 24 fps, 24 s. Desenha em 2x e reduz (antialiasing)."""
import math, subprocess, os, sys
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.dirname(os.path.abspath(__file__))
W, H, S, FPS, DUR = 640, 360, 2, 24, 32.0

BG = (247, 247, 244); INK = (34, 34, 34); MUTED = (115, 115, 110)
GRID = (205, 205, 198); LINK = (150, 150, 144); WARN = (190, 95, 15)
PAT = (45, 45, 45); WHITE = (255, 255, 255)
COL = {'C': (47, 109, 181), 'Ca': (200, 65, 59), 'Ex': (128, 128, 122), 'A': (40, 140, 108)}
LABEL = {'C': 'Cirurgião', 'Ca': 'Cardiologista', 'Ex': 'Exames', 'A': 'Anestesista'}
ROW = {'C': 105, 'Ca': 145, 'Ex': 185, 'A': 225}
X0, X1, XW = 170, 580, 496            # indicação, cirurgia, 1 semana antes
DOTX = 146
DOT_R, PAT_R = 13, 16

# Barras da cascata: (linha, x0, x1, t_inicio, t_fim, opacidade)
BARS = [
    ('C',  X0,  228, 1.0, 2.2, 0.85),   # consulta / indicação
    ('Ca', 262, 318, 4.4, 5.6, 0.85),   # avaliação cardiológica
    ('Ex', 340, 420, 7.0, 8.4, 0.85),   # exames
    ('Ca', 440, 468, 9.0, 9.8, 0.85),   # retorno: relatório
    ('A',  XW,  518, 11.4, 12.2, 0.85), # avaliação pré-anestésica
    ('A',  518, 572, 12.2, 13.0, 0.35), # planejamento (sem o paciente)
]
ACTIVE = {'C': 1.0, 'Ca': 4.4, 'Ex': 7.0, 'A': 11.4}
# Setas de passagem: (de, para, t)
HANDOFF = [((228, 105), (262, 145), 3.6), ((318, 145), (340, 185), 6.6),
           ((420, 185), (440, 145), 8.6), ((468, 145), (XW, 225), 11.0)]
# Narração no rodapé
NARR = [
    (1.0, 2.4, 'Cirurgião indica a cirurgia'),
    (2.4, 4.4, '…e encaminha ao cardiologista para avaliar o risco cirúrgico'),
    (4.4, 7.0, 'Cardiologista avalia e solicita exames'),
    (7.0, 9.0, 'Paciente realiza os exames'),
    (9.0, 11.4, 'Cardiologista emite o relatório de risco cirúrgico'),
    (11.4, 12.2, 'Anestesista avalia o paciente 1 semana antes'),
    (12.2, 13.0, 'Anestesista faz o planejamento'),
    (13.0, 15.6, '…e reencontra o paciente no dia da cirurgia'),
    (18.4, 21.6, 'Ciclo 1, na indicação: o time define o plano e os exames necessários'),
    (21.6, 27.3, 'Micro-paradas: o time revisa e ajusta o plano'),
    (27.4, 30.0, 'Última parada, 1 semana antes: ajustes finais'),
]
HC_Y, R = 180, 44
# Ciclo ágil: posição do grupo no tempo e paradas de interação
KEYS = [(18.2, X0), (21.6, X0), (23.0, 290), (24.0, 290), (25.2, 395), (26.2, 395),
        (27.4, XW), (28.4, XW), (30.0, X1)]
STOPS = [(18.4, 21.6, True, X0, '1'), (23.0, 24.0, False, 290, '2'),
         (25.2, 26.2, False, 395, '3'), (27.4, 28.4, False, XW, '4')]
ANG = {'C': -90, 'Ca': 150, 'A': 30}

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
    while n < L:
        e = min(n + dash, L)
        d.line([P(lerp(x0, x1, n / L), lerp(y0, y1, n / L)), P(lerp(x0, x1, e / L), lerp(y0, y1, e / L))],
               fill=mix(col, a), width=int(w * S))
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
    d.text(P(x, y + 0.5), label, font=font(sz, True), fill=mix(txt, a, mix(col, a)), anchor='mm')

# Balões de tarefa: (texto, cor do remetente, origem, t_aparece, t_voo_fim, âncora de pouso)
BSZ = 10
def _bw(s): return tw(s, BSZ, True) + 12
B = [
    ('Avaliar risco cirúrgico', COL['C'], (228, 105), 2.2, 3.5),
    ('Solicita exames', COL['Ca'], (318, 145), 5.6, 6.6),
    ('Relatório de risco cirúrgico', COL['Ca'], (468, 145), 9.8, 11.0),
]
PARK = [(266 + _bw(B[0][0]) / 2, 125), (318 - _bw(B[1][0]) / 2, 165), (482 - _bw(B[2][0]) / 2, 205)]

def bubble(d, s, col, c, a):
    if a <= 0.01: return
    w, h = _bw(s), 16
    x, y = c
    d.rounded_rectangle([P(x - w / 2, y - h / 2), P(x + w / 2, y + h / 2)], radius=int(5 * S),
                        fill=mix(WHITE, a), outline=mix(col, a), width=int(1.5 * S))
    d.text(P(x, y + 0.5), s, font=font(BSZ, True), fill=mix(INK, a, mix(WHITE, a)), anchor='mm')

def envelope(d, c, col, a):
    if a <= 0.01: return
    x, y = c; w, h = 6, 4.5
    d.rectangle([P(x - w, y - h), P(x + w, y + h)], fill=mix(WHITE, a), outline=mix(col, a), width=int(1.3 * S))
    d.line([P(x - w, y - h), P(x, y + 1), P(x + w, y - h)], fill=mix(col, a), width=int(1.3 * S))

def group_x(t):
    if t <= KEYS[0][0]: return X0
    for (t0, x0), (t1, x1) in zip(KEYS, KEYS[1:]):
        if t < t1: return lerp(x0, x1, ease((t - t0) / (t1 - t0)))
    return X1

def stop_level(t):
    return max(prog(t, a - 0.1, a + 0.2) * (1 - prog(t, b - 0.2, b + 0.05)) for a, b, *_ in STOPS)

def cycle(d, c, r, w, a, ang0, col):
    if a <= 0.01: return
    x, y = c; sweep = 290
    d.arc([P(x - r, y - r), P(x + r, y + r)], ang0, ang0 + sweep, fill=mix(col, a), width=int(w * S))
    e = math.radians(ang0 + sweep)
    tip = (x + r * math.cos(e), y + r * math.sin(e))
    base = (tip[0] + math.sin(e) * 7, tip[1] - math.cos(e) * 7)
    arrowhead(d, base, tip, col, a, size=7)

def patient_pos(t, move, cx):
    if t >= 16.4:
        return arc((580, 225), (X0, HC_Y), move, 30) if move < 1 else (cx, HC_Y)
    path = [  # (t0, t1, tipo, args)
        (0.0, 1.0, 'stay', (X0, 105)),
        (1.0, 2.2, 'bar', 0), (2.2, 3.6, 'stay', (228, 105)), (3.6, 4.2, 'hop', ((228, 105), (262, 145))),
        (4.2, 4.4, 'stay', (262, 145)), (4.4, 5.6, 'bar', 1), (5.6, 6.6, 'stay', (318, 145)),
        (6.6, 7.0, 'hop', ((318, 145), (340, 185))), (7.0, 8.4, 'bar', 2), (8.4, 8.6, 'stay', (420, 185)),
        (8.6, 9.0, 'hop', ((420, 185), (440, 145))), (9.0, 9.8, 'bar', 3), (9.8, 11.0, 'stay', (468, 145)),
        (11.0, 11.4, 'hop', ((468, 145), (XW, 225))), (11.4, 12.2, 'bar', 4), (12.2, 13.0, 'stay', (518, 225)),
        (13.0, 13.4, 'hop', ((518, 225), (X1, 225))), (13.4, 99, 'stay', (X1, 225)),
    ]
    for t0, t1, kind, arg in path:
        if t0 <= t < t1:
            if kind == 'stay': return arg
            p = ease((t - t0) / (t1 - t0))
            if kind == 'hop': return arc(arg[0], arg[1], p, 16)
            k, x0, x1, ta, tb, _ = BARS[arg]
            return (lerp(x0, x1, clamp((t - ta) / (tb - ta))), ROW[k])
    return (X1, 225)

def frame(t):
    img = Image.new('RGB', (W * S, H * S), BG)
    d = ImageDraw.Draw(img)

    a_in = prog(t, 0, 0.8)
    a_frag = a_in * (1 - prog(t, 15.6, 16.1))
    a_integ = prog(t, 16.8, 17.4)

    text(d, (24, 24), 'Cuidado fragmentado', 20, INK, a_frag, True, 'lm')
    text(d, (24, 47), 'sequencial, em cascata: cada etapa espera a anterior', 11, MUTED, a_frag, False, 'lm')
    text(d, (24, 24), 'Cuidado integrado', 20, INK, a_integ, True, 'lm')
    text(d, (24, 47), 'ciclo ágil: decisões em time desde a indicação, com paradas para ajuste', 11, MUTED, a_integ, False, 'lm')

    # Eixo
    for x in (X0, X1):
        dashed(d, (x, 80), (x, 265), GRID, a_in, w=1.2)
    dashed(d, (XW, 80), (XW, 265), GRID, a_in * 0.8, w=1.0, dash=2, gap=4)
    text(d, (X0, 282), 'Indicação cirúrgica', 11, INK, a_in, True)
    text(d, (X1, 282), 'Cirurgia', 11, INK, a_in, True)
    text(d, (XW - 8, 282), '1 semana antes', 10, MUTED, a_in, False)
    d.line([P(X0, 265), P(X1, 265)], fill=mix(GRID, a_in), width=int(1.2 * S))
    arrowhead(d, (X1 - 10, 265), (X1, 265), GRID, a_in, 6)

    for k, y in ROW.items():
        d.line([P(X0, y), P(X1, y)], fill=mix(GRID, a_frag * 0.5), width=int(1 * S))
        text(d, (DOTX - 20, y), LABEL[k], 12, INK, a_frag, False, 'rm')

    # Barras (recolhem na transição)
    retract = prog(t, 15.6, 16.6)
    for k, x0, x1, ta, tb, op in BARS:
        if t >= ta:
            front = lerp(x0, x1, clamp((t - ta) / (tb - ta)))
            bar(d, x0, lerp(front, x0, retract), ROW[k], COL[k], op * (1 - retract))

    a_out = 1 - prog(t, 15.6, 16.0)
    for p0, p1, ts in HANDOFF:
        a = prog(t, ts - 0.2, ts + 0.1) * a_out
        dx = 1 if p1[0] > p0[0] else -1
        dy = 1 if p1[1] > p0[1] else -1
        q0 = (p0[0] + 4, p0[1] + 9 * dy); q1 = (p1[0] - 5, p1[1] - 10 * dy)
        dashed(d, q0, q1, MUTED, a)
        arrowhead(d, q0, q1, MUTED, a)

    # Anestesista tardio
    a_late = prog(t, 13.6, 14.1) * a_out
    if a_late > 0.01:
        y = 241
        d.line([P(XW, y), P(X1, y)], fill=mix(WARN, a_late), width=int(1.5 * S))
        for x in (XW, X1):
            d.line([P(x, y - 4), P(x, y)], fill=mix(WARN, a_late), width=int(1.5 * S))
        text(d, (585, 254), 'anestesista conhece o paciente tarde', 11, WARN, a_late, True, 'rm')

    # Plano conjunto + deslocamento do grupo
    cx = group_x(t)
    a_plan = prog(t, 21.4, 21.8)
    if t >= 21.4:
        for i, k in enumerate(['C', 'Ca', 'A']):
            yy = HC_Y - 6 + i * 4
            d.rectangle([P(X0, yy), P(cx, yy + 4)], fill=mix(COL[k], 0.85 * a_plan))
    text(d, ((X0 + X1) / 2, 94), 'Plano de preparo conjunto', 12, INK, a_plan, True)
    text(d, ((X0 + X1) / 2, 110), 'risco cirúrgico · exames · plano anestésico', 10, MUTED, a_plan)

    move = prog(t, 16.4, 18.2)
    pos = {}
    for k, y in ROW.items():
        if k == 'Ex':
            pos[k] = (DOTX, y); continue
        hx = cx + R * math.cos(math.radians(ANG[k]))
        hy = HC_Y + R * math.sin(math.radians(ANG[k]))
        pos[k] = arc((DOTX, y), (hx, hy), move, 12) if move < 1 else (hx, hy)

    # Marcos das paradas no plano
    for a, b, big, sx, n in STOPS:
        am = prog(t, a, a + 0.3)
        if am > 0.01:
            dia = [P(sx, HC_Y - 6), P(sx + 6, HC_Y), P(sx, HC_Y + 6), P(sx - 6, HC_Y)]
            d.polygon(dia, fill=mix(WHITE, am), outline=mix(INK, am), width=int(1.3 * S))
            text(d, (sx, 210), n, 10, INK, am, True)

    # Ciclos de interação (grande na indicação, micro nas demais)
    for a, b, big, sx, n in STOPS:
        al = prog(t, a, a + 0.25) * (1 - prog(t, b - 0.25, b))
        cycle(d, (cx, HC_Y), 66 if big else 58, 2.6 if big else 1.8, al * (0.9 if big else 0.75),
              (t - a) * (170 if big else 320) - 90, (70, 70, 66))

    a_link = prog(t, 18.2, 18.8)
    if a_link > 0.01:
        lv = stop_level(t)
        ks = ['C', 'Ca', 'A']
        for i in range(3):
            d.line([P(*pos[ks[i]]), P(*pos[ks[(i + 1) % 3]])], fill=mix(LINK, a_link * (0.45 + 0.55 * lv)),
                   width=int(1.6 * S))
        for k in ks:
            dashed(d, pos[k], (cx, HC_Y), LINK, a_link * lv * 0.9, w=1.2)

    for k in ['C', 'Ca', 'Ex', 'A']:
        act = lerp(0.22, 1.0, prog(t, ACTIVE[k] - 0.2, ACTIVE[k] + 0.1))
        if k == 'Ex':
            a = a_in * act * (1 - prog(t, 15.6, 16.4))
        else:
            a = a_in * max(act, move)
        x, y = pos[k]
        dot(d, x, y, DOT_R, COL[k], k, a, sz=10 if len(k) > 1 else 11)

    # Balões de tarefa (desenhados sobre as setas)
    for (s, col, src, ta, tb), park in zip(B, PARK):
        if t < ta: continue
        if t < tb:
            envelope(d, arc(src, park, ease((t - ta) / (tb - ta)), 14), col, prog(t, ta, ta + 0.2))
        bubble(d, s, col, park, prog(t, tb - 0.05, tb + 0.3) * a_out)

    pp = patient_pos(t, move, cx)
    dot(d, pp[0], pp[1], PAT_R, PAT, 'P', prog(t, 0.2, 0.7), sz=13)
    a_tag = prog(t, 0.3, 0.7) * (1 - prog(t, 1.2, 1.6))
    text(d, (pp[0], pp[1] - 26), 'paciente', 11, INK, a_tag, True)

    # Narração
    for t0, t1, s in NARR:
        a = prog(t, t0, t0 + 0.3) * (1 - prog(t, t1 - 0.25, t1))
        text(d, (W / 2, 320), s, 13, INK, a)

    a_end = prog(t, 30.0, 30.4)
    text(d, (W / 2, 316), 'Paciente no centro', 16, INK, a_end, True)
    text(d, (W / 2, 336), 'do momento da indicação até a cirurgia', 11, MUTED, a_end)

    return img.resize((W, H), Image.LANCZOS)

if __name__ == '__main__':
    checks = [float(x) for x in sys.argv[1:]]
    if checks:
        for c in checks:
            frame(c).save(os.path.join(OUT, f'check_{c:05.1f}.png'))
        sys.exit()
    mp4 = os.path.join(OUT, 'cuidado_fragmentado_para_agil_32s.mp4')
    gif = os.path.join(OUT, 'cuidado_fragmentado_para_agil_32s.gif')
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
