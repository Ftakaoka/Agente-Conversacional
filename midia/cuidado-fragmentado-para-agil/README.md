# Cuidado fragmentado → ciclo ágil (animação, 32 s)

Animação de baixa resolução (640×360, 24 fps) que contrasta duas jornadas pré-operatórias.

- **0–15,6 s, cuidado fragmentado (cascata):** cirurgião indica a cirurgia → tarefa "avaliar risco cirúrgico" → cardiologista solicita exames → paciente faz os exames → retorno ao cardiologista → relatório de risco cirúrgico → anestesista avalia 1 semana antes, planeja e reencontra o paciente no dia da cirurgia.
- **15,6–18,2 s, transição:** a cascata recolhe e os três especialistas se alinham em volta do paciente no momento da indicação.
- **18,2–32 s, ciclo ágil:** 4 paradas de interação. A primeira é o grande ciclo na indicação, com plano e exames decididos em time; as três seguintes são micro-paradas de ajuste, a última 1 semana antes. Depois, chegada à cirurgia.

Os dois modelos usam o mesmo eixo e a mesma duração, da indicação à cirurgia: o vídeo não afirma redução de tempo. O eixo não está em escala.

## Arquivos

- `cuidado_fragmentado_para_agil_32s.mp4`: vídeo final.
- `cuidado_fragmentado_para_agil_32s.gif`: mesma animação em GIF em loop (12 fps).
- `render.py`: gera os dois arquivos (requer Python com Pillow e ffmpeg).

```bash
python3 render.py              # gera MP4 e GIF nesta pasta
python3 render.py 15.0 27.9    # só salva quadros de conferência nesses instantes (s)
```
