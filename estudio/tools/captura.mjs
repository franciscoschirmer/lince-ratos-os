#!/usr/bin/env node
// Captura de tela de uma URL ou arquivo HTML com Chromium headless (playwright).
//
// Uso:
//   node tools/captura.mjs https://exemplo.com
//   node tools/captura.mjs projects/lp/index.html -o previews/lp.png
//   node tools/captura.mjs pagina.html --largura 1080 --altura 1920 --espera 500
//
// Caminhos locais viram file://. A captura é da página inteira (fullPage) a partir do viewport pedido.
// Padrão de saída: previews/captura.png. Imprime o caminho gerado. Nada aqui chama serviço externo
// além da própria URL pedida.

import { chromium } from "playwright";
import { existsSync, mkdirSync } from "node:fs";
import { dirname, isAbsolute, resolve } from "node:path";
import { pathToFileURL, fileURLToPath } from "node:url";

const ESTUDIO = resolve(dirname(fileURLToPath(import.meta.url)), "..");

function ajuda() {
  console.log(`uso: node tools/captura.mjs <url ou caminho.html> [-o previews/captura.png] [--largura 1080] [--altura 1920] [--espera 500]
  -o, --saida     PNG de saida (padrao previews/captura.png)
  --largura       largura do viewport em px (padrao 1080)
  --altura        altura do viewport em px (padrao 1920)
  --espera        milissegundos de espera depois de carregar (padrao 500)
  --sem-pagina-inteira   captura so o viewport, nao a pagina inteira`);
}

const args = process.argv.slice(2);
const opc = { saida: null, largura: 1080, altura: 1920, espera: 500, inteira: true };
let alvo = null;
for (let i = 0; i < args.length; i++) {
  const a = args[i];
  if (a === "-h" || a === "--help") { ajuda(); process.exit(0); }
  else if (a === "-o" || a === "--saida") opc.saida = args[++i];
  else if (a === "--largura") opc.largura = parseInt(args[++i], 10);
  else if (a === "--altura") opc.altura = parseInt(args[++i], 10);
  else if (a === "--espera") opc.espera = parseInt(args[++i], 10);
  else if (a === "--sem-pagina-inteira") opc.inteira = false;
  else if (!alvo) alvo = a;
  else { console.error(`argumento inesperado: ${a}`); ajuda(); process.exit(2); }
}
if (!alvo) { ajuda(); process.exit(2); }
if (!(opc.largura > 0 && opc.altura > 0 && opc.espera >= 0)) {
  console.error("largura e altura precisam ser maiores que zero; espera nao pode ser negativa");
  process.exit(2);
}

let url = alvo;
if (!/^[a-z][a-z0-9+.-]*:\/\//i.test(alvo)) {
  const caminho = isAbsolute(alvo) ? alvo : resolve(process.cwd(), alvo);
  if (!existsSync(caminho)) { console.error(`Nao achei ${caminho}`); process.exit(1); }
  url = pathToFileURL(caminho).href;
}
const saida = opc.saida ? resolve(process.cwd(), opc.saida) : resolve(ESTUDIO, "previews", "captura.png");
mkdirSync(dirname(saida), { recursive: true });

const browser = await chromium.launch();
try {
  const page = await browser.newPage({ viewport: { width: opc.largura, height: opc.altura } });
  await page.goto(url, { waitUntil: "load", timeout: 60000 });
  if (opc.espera) await page.waitForTimeout(opc.espera);
  await page.screenshot({ path: saida, fullPage: opc.inteira });
  console.log(`ok ${saida} (viewport ${opc.largura}x${opc.altura}, ${opc.inteira ? "pagina inteira" : "so viewport"})`);
} catch (e) {
  console.error(`Falhou a captura de ${url}: ${e.message}`);
  process.exitCode = 1;
} finally {
  await browser.close();
}
