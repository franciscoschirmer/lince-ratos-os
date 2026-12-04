# ANIMATION_GUIDE · <nome da peça>

> Como as coisas se movem nesta peça. Números, não adjetivos. Preenche-se antes de animar e atualiza-se quando uma revisão muda o caráter.

## Caráter do movimento
- Descrição em uma linha:
- Referência medida (vídeo em `refs/`, tempos observados):

## Entradas
| elemento | tipo (blur-in por palavra, slide, mola, escala) | duração | easing / amortecimento | stagger | observação |
|---|---|---|---|---|---|
| título | | 0.13–0.2 s | expo.out / power4.out | 60–120 ms por palavra | parado depois que pousa |
| cartão | | 0.3–0.6 s | spring, amortecimento 0.7–0.85 | | |
| legenda | | 0.12–0.14 s | power3.out | | some com corte seco no fim |

## Saídas
40–50% mais curtas que as entradas; um movimento só, nunca "para e depois sai".
| elemento | tipo | duração | easing |
|---|---|---|---|
| | | | |

## Câmera e ênfase
- Soco de zoom / punch-in: escala e duração:
- Zoom contínuo: de → até, em quantos segundos:
- Motion blur: (desligado na prévia; ligado só no acabamento, quando o movimento for rápido)

## Transições entre cenas
Até 3 a 5 tipos por vídeo, cada uma com causa na tela.
| de → para | tipo | duração | o que causa |
|---|---|---|---|
| | | | |

## Sincronia com som
- Efeito 1 frame depois da imagem.
- Lista: `tempo → evento visual → efeito (arquivo em assets/efeitos/) → ganho`:

## Determinismo (checagem antes do render)
- [ ] nenhum `Math.random()` sem semente, nenhum `Date.now()`, nenhum fetch
- [ ] fontes e imagens carregadas antes do frame 0
- [ ] mesmo frame igual em duas passagens (snapshot / still duas vezes e comparar)

## Prévia x acabamento
| parâmetro | prévia | exportação final |
|---|---|---|
| qualidade de render | draft | delivery |
| motion blur / subframes | off | conforme a cena |
| resolução | 50% | 100% |
