// Converte a transcrição do estúdio (palavras com inicio/fim em segundos)
// para o formato Caption do @remotion/captions (startMs/endMs/timestampMs).
//
// Uso: node scripts/converter-legendas.mjs [entrada.json] [saida.ts]
// Padrão: ../../transcricoes/amostra-fala-pt/amostra-fala-pt.json
//      -> src/AmostraLegendas/legendas-amostra-fala-pt.ts

import { readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { dirname, relative, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const raiz = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const entrada = resolve(
  raiz,
  process.argv[2] ??
    "../../transcricoes/amostra-fala-pt/amostra-fala-pt.json",
);
const saida = resolve(
  raiz,
  process.argv[3] ?? "src/AmostraLegendas/legendas-amostra-fala-pt.ts",
);

const json = JSON.parse(readFileSync(entrada, "utf8"));
const palavras = json.palavras ?? json.segmentos.flatMap((s) => s.palavras);

// Fim de cada bloco de "legendas" vira quebra de página (pageBreakAfter),
// pra respeitar as frases da transcrição quando o createTikTokStyleCaptions agrupa.
const finsDeBloco = new Set((json.legendas ?? []).map((l) => Math.round(l.fim * 1000)));

const captions = palavras.map((p, i) => {
  const startMs = Math.round(p.inicio * 1000);
  const endMs = Math.round(p.fim * 1000);
  const caption = {
    // Espaço antes de cada palavra (menos a primeira): o formato é sensível a espaços.
    text: (i === 0 ? "" : " ") + p.palavra,
    startMs,
    endMs,
    timestampMs: Math.round((startMs + endMs) / 2),
    confidence: typeof p.probabilidade === "number" ? p.probabilidade : null,
  };
  if (finsDeBloco.has(endMs)) {
    caption.pageBreakAfter = true;
  }
  return caption;
});

const conteudo = `// Gerado por scripts/converter-legendas.mjs a partir de
// ${relative(raiz, entrada).replaceAll("\\", "/")}
// Não editar à mão: rode o script de novo.
import type { Caption } from "@remotion/captions";

export const legendasAmostraFalaPt: Caption[] = ${JSON.stringify(captions, null, 2)};
`;

mkdirSync(dirname(saida), { recursive: true });
writeFileSync(saida, conteudo, "utf8");
console.log(`${captions.length} palavras -> ${saida}`);
