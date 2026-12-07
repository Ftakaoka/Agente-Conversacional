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

---

# Série Maria e Lucas: a mesma regra, respostas proporcionais

Duas animações (640×360, 24 fps, PT-BR, público: clínicos) em três atos (Nancy Duarte): o que é hoje → "E se…?" → novo mundo e chamado à ação. As duas terminam com o mesmo chamado: *"Estratifique o risco. Se ele pedir, converse em time, com o paciente."* A versão de Maria foi revisada pelos crivos da diretriz perioperatória AHA/ACC 2026 (Thompson et al.), de John Maeda e do IOM (*Crossing the Quality Chasm*, 2001).

## Maria, 72 anos, coronariopata (44 s)

- **Ato 1:** encaminhamento de rotina ao cardiologista, fila, exames de rotina, Maria carrega resultados e relatório; o anestesista a conhece 1 semana antes.
- **Ato 2:** faixa "Hoje" (cascata esmaecida) contra "E se" (time na indicação): risco calculado primeiro, plano com Maria, BNP/NT-proBNP revisto pelo time, mais exames só se mudarem a conduta, ajuste de medicações. Rótulo fixo "plano compartilhado com Maria".
- **Ato 3:** "Mesmos 4 contatos. Outra conversa." → "O anestesista conhece Maria no primeiro dia. Na indicação."

## Lucas, 28 anos, maratonista, artroscopia de joelho (38 s)

- **Ato 1:** a mesma cascata de rotina; o ECG de atleta (bradicardia sinusal, adaptação ao treino) é lido como "alterado?" e puxa um eco: 5 contatos isolados.
- **Ato 2:** risco calculado na indicação (cirurgia de baixo risco, paciente sem fatores de risco) → 1 contato, nenhum exame de rotina; o cardiologista não precisa seguir junto.
- **Ato 3:** "Mesma regra. Menos contatos." + ponte: "A vaga que ele não precisava pode ser a de Maria."

Nos dois vídeos, a data da cirurgia é a mesma nos dois modelos: não há afirmação de redução de tempo nem de desfecho.

**Pressupostos sem fonte local:** encaminhamento de rotina ao cardiologista e avaliação anestésica 1 semana antes refletem prática local; o BNP/NT-proBNP pressupõe cirurgia de risco elevado; a frequência com que o ECG de atleta dispara exames adicionais não foi medida; a ponte Lucas → Maria é uma inferência sobre capacidade de agenda.

## Arquivos

- `maria_cascata_para_time_iom_44s.mp4` / `.gif` e `render_maria_44s.py`.
- `lucas_cascata_para_caminho_proporcional_38s.mp4` / `.gif` e `render_lucas_38s.py`.

```bash
python3 render_maria_44s.py          # gera MP4 e GIF nesta pasta
python3 render_lucas_38s.py 22.3     # só salva um quadro de conferência no instante (s)
```
