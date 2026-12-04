// Constantes do estúdio. Mudar aqui muda as duas composições.

export const FPS = 30;
export const LARGURA = 1080;
export const ALTURA = 1920;

// TesteEstudio
export const DURACAO_S = 5;
export const DURACAO_QUADROS = DURACAO_S * FPS; // 150

// AmostraLegendas (mesma duração do vídeo original: 16 s)
export const DURACAO_LEGENDAS_S = 16;
export const DURACAO_LEGENDAS_QUADROS = DURACAO_LEGENDAS_S * FPS; // 480

// Marcas de tempo do TesteEstudio, em quadros.
// O evento visual e o <Audio from=...> do efeito sonoro usam a MESMA constante,
// então o sincronismo é explícito no código.
export const QUADRO_WHOOSH = 0; // headline começa a entrar
export const QUADRO_POP = 24; // forma animada aparece (0,8 s)
export const QUADRO_TRANSICAO = Math.round(2.5 * FPS); // 75: centro do crossfade A -> B + ding
export const DUR_TRANSICAO = 20; // quadros do crossfade, centrado em QUADRO_TRANSICAO

// Cena A termina meio crossfade depois da marca; cena B começa meio crossfade antes.
export const DUR_CENA_A = QUADRO_TRANSICAO + DUR_TRANSICAO / 2; // 85
export const DUR_CENA_B = DURACAO_QUADROS - QUADRO_TRANSICAO + DUR_TRANSICAO / 2; // 85
// Total = DUR_CENA_A + DUR_CENA_B - DUR_TRANSICAO = 150
