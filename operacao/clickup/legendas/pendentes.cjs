// Peças do Calendário Editorial (901325858184) sem o campo Legenda, dos clientes que têm guia (clientes.json).
// Mecânico, sem IA: é o que a rotina de legendas roda primeiro, pra gastar token só com o que dá pra escrever.
// Uso, na raiz do repo:  node operacao/clickup/legendas/pendentes.cjs [--max 12] [--cliente <pasta>] [--resumo]
// Saída (JSON): { prontas: [{id,nome,cliente,pasta,status,data,descricao}], semRedacao: [...], legendaNaDescricao: [...], semGuia: {cliente: n} }
// Ordem das prontas: data de postagem mais próxima primeiro (atrasadas antes), depois as sem data, mais novas primeiro.
const fs = require('fs'), path = require('path'), { execFileSync } = require('child_process');
const LISTA = '901325858184', CL = '35443fa6-1e27-466f-9a6b-a2d132237079', LEG = '0171e116-f5c3-412c-9eb3-35a5121c7046', DP = 'd4806a40-74c1-45fb-9c36-972aca497d00';
const arg = (n, d) => { const i = process.argv.indexOf(n); return i > 0 ? process.argv[i + 1] : d; };
const MAX = Number(arg('--max', 12)), SO = arg('--cliente', null), RESUMO = process.argv.includes('--resumo');
const mapa = JSON.parse(fs.readFileSync(path.join(__dirname, 'clientes.json'), 'utf8'));
const api = u => JSON.parse(execFileSync('node', [path.join(__dirname, '..', 'cu.mjs'), 'api', 'GET', u], { encoding: 'utf8', maxBuffer: 64e6, env: { ...process.env, MSYS_NO_PATHCONV: '1' } }));
const tarefas = [], vistos = new Set();
for (let p = 0; p < 60; p++) {
  const r = api(`/v2/list/${LISTA}/task?subtasks=true&page=${p}`);
  for (const t of r.tasks || []) if (!vistos.has(t.id)) { vistos.add(t.id); tarefas.push(t); }
  if (r.last_page !== false || !(r.tasks || []).length) break;
}
const cf = (t, id) => (t.custom_fields || []).find(c => c.id === id);
const opcoes = cf(tarefas[0], CL)?.type_config?.options || [];
const opcaoDe = v => opcoes.find(o => o.id === v || o.orderindex === v);
const FORA_STATUS = /^(travado|em stand-by|pendente|concluido|postado\/subido|postagem cadastrada|cancelad)/i; // pendente = decisão CFM em aberto
const CONTAINER = /^(janeiro|fevereiro|mar[cç]o|abril|maio|junho|julho|agosto|setembro|outubro|novembro|dezembro)\b|calend[aá]rio editorial|sess[aã]o de extra[cç][aã]o|roteiros para gravar|^\s*\[?banco/i;
const SEM_LEGENDA = /(^|[\s\[|\-])(capa|story|stories|thumb|miniatura)\b/i;
const texto = d => String(d || '').replace(/https?:\/\/\S+/g, '').replace(/[*_#>`\\|]/g, '').replace(/\s+/g, ' ').trim();
const hoje = Date.now();
const prontas = [], semRedacao = [], legendaNaDescricao = [], semGuia = {};
for (const t of tarefas) {
  if (FORA_STATUS.test(t.status?.status?.trim() || '')) continue;
  if (CONTAINER.test(t.name) || (SEM_LEGENDA.test(t.name) && !/carross/i.test(t.name))) continue;
  if ((cf(t, LEG)?.value || '').trim()) continue;
  const op = opcaoDe(cf(t, CL)?.value);
  if (!op) continue;
  const c = mapa[op.id];
  if (!c) { semGuia[op.name] = (semGuia[op.name] || 0) + 1; continue; }
  if (SO && !c.pasta.endsWith(SO)) continue;
  const dp = cf(t, DP)?.value ? Number(cf(t, DP).value) : null;
  const item = { id: t.id, nome: t.name.trim(), cliente: c.nome, pasta: c.pasta, status: t.status.status, data: dp ? new Date(dp).toISOString().slice(0, 10) : null, criada: Number(t.date_created), url: `https://app.clickup.com/t/${t.id}` };
  const d = t.description || '';
  if (/(^|\n)\s*[#*_>|\s]*(sugest[aã]o de )?legenda\s*(nova|sugerida|final|aprovada)?\s*[:(*]/i.test(d)) { legendaNaDescricao.push(item); continue; }
  if (texto(d).length < 300) { semRedacao.push({ ...item, tamanho: texto(d).length }); continue; }
  prontas.push({ ...item, descricao: d });
}
prontas.sort((a, b) => (a.data && b.data) ? a.data.localeCompare(b.data) : a.data ? -1 : b.data ? 1 : b.criada - a.criada);
const lote = prontas.slice(0, MAX);
const out = { geradoEm: new Date(hoje).toISOString(), totalProntas: prontas.length, lote: RESUMO ? lote.map(({ descricao, ...x }) => x) : lote, semRedacao, legendaNaDescricao, semGuia };
process.stdout.write(JSON.stringify(out, null, 2) + '\n');
