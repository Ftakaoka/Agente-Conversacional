# Slide estático: Maria, da espera ao preparo (Vera Aizomé, para projeção)

Dois slides 1600×900 no design system **Vera Aizomé**: índigo como marca e "em ordem", marrom (cha) como atenção, sem verde, Atkinson Hyperlegible. Revisados por um crivo de UX/UI simulando o fundo da sala com tela de baixa nitidez: mensagem em 24 px e nenhum texto de conteúdo abaixo de 18 px.

**Slide para projetar: `slide2_maria_espera_para_preparo.png`.** "O tempo é o mesmo. O que acontece nele muda": espera × preparação, fundido com a mensagem do slide 1 (o anestesista conhece Maria 1 semana antes × na indicação) e com a chamada. Um slide fala ao gestor do centro cirúrgico (tempo vazio × tempo ocupado) e ao anestesista (quando conhece a paciente).

`slide1_maria_contraste_cascata_x_time.png` ("Mesmos profissionais. Outra conversa.") fica como alternativa para uma plateia só de anestesistas; sem a chamada, que foi para o slide 2.

Chamada: *"Estratifique o risco. Se o risco pedir, converse em time, com o paciente."*

**Ressalvas:** a data da cirurgia é a mesma nos dois modelos; o eixo não está em escala; as proporções do slide 2 são ilustrativas, não medidas. O encaminhamento de rotina e a avaliação "1 semana antes" refletem prática local.

## Gerar

```bash
python3 slide1_contraste.py
python3 slide2_espera_preparo.py
```

Requer Python com Pillow. `aizome.py` guarda os tokens de cor (tema claro) e os utilitários. As fontes em `fonts/` são as do design system Vera Aizomé, sem alteração: Atkinson Hyperlegible Next e Mono, Braille Institute, licença SIL OFL 1.1, com os textos da licença na mesma pasta.
