import { loadFont } from "@remotion/google-fonts/Inter";

// loadFont() usa delayRender/continueRender por dentro: o quadro só renderiza
// com a fonte carregada, o que mantém o resultado determinístico.
export const { fontFamily } = loadFont("normal", {
  weights: ["400", "700"],
  subsets: ["latin", "latin-ext"],
});
