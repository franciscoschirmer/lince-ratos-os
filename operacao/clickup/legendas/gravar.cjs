// Grava legendas no campo Legenda (0171e116-...) do ClickUp sem nunca sobrescrever, e confere lendo de volta.
// Uso, na raiz do repo:  node operacao/clickup/legendas/gravar.cjs <arquivo.json>   ({"<task_id>": "<legenda>", ...})
// Texto puro: um parágrafo por linha, linha em branco entre eles. Marca a tarefa com a tag "legenda-ia" (a equipe sabe que é sugestão).
const fs = require('fs'), path = require('path'), { execFileSync } = require('child_process');
const LEG = '0171e116-f5c3-412c-9eb3-35a5121c7046';
const cu = (a, input) => execFileSync('node', [path.join(__dirname, '..', 'cu.mjs'), ...a], { input, encoding: 'utf8', maxBuffer: 64e6, env: { ...process.env, MSYS_NO_PATHCONV: '1' } });
const legendas = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const res = { gravadas: [], puladas: [], erros: [] };
// Linhas literais dos blocos de código dos guias (assinaturas, avisos) podem ter traço próprio do cliente (ex.: Piltcher).
// Essas linhas são ignoradas na checagem de travessão; o texto escrito pela IA continua sem travessão.
const raiz = path.join(__dirname, '..', '..', '..'), literais = new Set();
for (const c of fs.readdirSync(path.join(raiz, 'clientes'))) {
  const g = path.join(raiz, 'clientes', c, 'marca', 'legendas.md');
  if (!fs.existsSync(g)) continue;
  for (const bloco of fs.readFileSync(g, 'utf8').split('```').filter((_, i) => i % 2))
    for (const l of bloco.split('\n')) if (/—|–/.test(l)) literais.add(l.trim());
}
const corpo = txt => txt.split('\n').filter(l => !literais.has(l.trim())).join('\n');
for (const [id, txt] of Object.entries(legendas)) {
  try {
    const t = JSON.parse(cu(['api', 'GET', '/v2/task/' + id]));
    const atual = (t.custom_fields || []).find(c => c.id === LEG)?.value;
    if (atual && atual.trim()) { res.puladas.push({ id, nome: t.name.trim(), motivo: 'já tinha legenda' }); continue; }
    if (/—|–/.test(corpo(txt))) { res.puladas.push({ id, nome: t.name.trim(), motivo: 'legenda com travessão, reescrever' }); continue; }
    cu(['api', 'POST', `/v2/task/${id}/field/${LEG}`], JSON.stringify({ value: txt }));
    const volta = (JSON.parse(cu(['api', 'GET', '/v2/task/' + id])).custom_fields || []).find(c => c.id === LEG)?.value || '';
    if (volta !== txt) { res.erros.push({ id, nome: t.name.trim(), motivo: 'campo voltou diferente' }); continue; }
    try { cu(['tag', id, 'legenda-ia']); } catch { /* tag é só sinal; não derruba a gravação */ }
    res.gravadas.push({ id, nome: t.name.trim(), url: `https://app.clickup.com/t/${id}` });
  } catch (e) { res.erros.push({ id, motivo: String(e.message || e).slice(0, 200) }); }
}
console.log(JSON.stringify(res, null, 2));
