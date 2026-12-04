// Filas de aprovação e revisão no chat do ClickUp (mesma lógica de .claude/skills/fila-aprovacao/fila.mjs).
// Roda na Cloudflare por horário (wrangler.toml), seg-sex 10h e 16h30 de Brasília, com reenvio do que não sair.
// Também roda o Farol de Clientes (src/farol.js): todo dia às 7h e, em até 1 minuto, sempre que uma peça do Calendário
// entra ou sai de "postado/subido" (webhook do ClickUp → marca no KV → cron de 1 min dispara a recontagem numa invocação própria).
// E a postagem automática a cada 1 min (src/postar.js).
// Segredos: CLICKUP_API_TOKEN (token do Francisco) e PREVIEW_CHAVE (só pra ver a prévia sem postar).

import { farol } from './farol.js';
import { cronPostar, webhookPostar, servirMidia, publicarUma } from './postar.js';

const WS = '90132863446';
const LISTAS = ['901325858184', '901325858587', '901325858360'];
const F_CLIENTE = '35443fa6-1e27-466f-9a6b-a2d132237079', F_POST = 'd4806a40-74c1-45fb-9c36-972aca497d00';
const MODOS = {
  aprovacao: { canal: '2ky5cpep-5553', status: 'disponível para aprovação', assignee: '158419961', semCapa: true,
    titulo: '📤 **Fila de aprovação', cheio: 'peças pra enviar', vazio: 'nada pra enviar agora.' },
  revisao: { canal: '2ky5cpep-5533', status: 'revisão de social media', assignee: '81994084', semCapa: false,
    titulo: '🔎 **Fila de revisão', cheio: 'peças pra revisar', vazio: 'nada pra revisar agora.' },
};
const tz = 'America/Sao_Paulo';
const norm = s => s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
const dia = ms => new Date(Number(ms)).toLocaleDateString('pt-BR', { timeZone: tz, day: '2-digit', month: '2-digit' });
const espera = ms => new Promise(r => setTimeout(r, ms));

// chamada à API com até 3 tentativas; o erro nunca leva o token
async function api(env, url, opts = {}) {
  let ultimo;
  for (let t = 1; t <= 3; t++) {
    try {
      const r = await fetch(url, { ...opts, headers: { Authorization: env.CLICKUP_API_TOKEN, 'Content-Type': 'application/json' } });
      const txt = await r.text();
      if (r.ok) return JSON.parse(txt);
      ultimo = `HTTP ${r.status} ${txt.slice(0, 150)}`;
      if (r.status === 401 || r.status === 403) break; // token inválido: não adianta repetir
    } catch (e) { ultimo = String(e.message || e).slice(0, 150); }
    if (t < 3) await espera(15000);
  }
  throw new Error(ultimo);
}

async function montar(env, nome) {
  const M = MODOS[nome];
  const avisos = [];
  // trava: o status ainda existe nas listas de conteúdo?
  try {
    const listas = await Promise.all(LISTAS.map(l => api(env, `https://api.clickup.com/api/v2/list/${l}`)));
    const existe = listas.some(l => (l.statuses || []).some(s => norm(s.status) === norm(M.status)));
    if (!existe) avisos.push(`status "${M.status}" não existe mais nas listas de conteúdo (renomeado?)`);
  } catch (e) { avisos.push(`conferência do status: ${e.message}`); }

  let tasks = [];
  const vistos = new Set();
  let buscaFalhou = false;
  for (let p = 0; ; p++) {
    let r;
    try { r = await api(env, `https://api.clickup.com/api/v2/team/${WS}/task?statuses[]=${encodeURIComponent(M.status)}&subtasks=true&page=${p}`); }
    catch (e) { avisos.push(`busca, página ${p + 1}: ${e.message}`); buscaFalhou = true; break; }
    for (const t of r.tasks) if (!vistos.has(t.id)) { vistos.add(t.id); tasks.push(t); }
    if (r.last_page !== false || !r.tasks.length) break;
  }
  tasks = tasks.filter(t => (!M.semCapa || !norm(t.name).includes('capa')) && !/calendario editorial$/.test(norm(t.name).trim()));

  const hojeStr = new Date().toLocaleDateString('en-CA', { timeZone: tz });
  const hoje0 = new Date(hojeStr + 'T00:00:00-03:00').getTime();
  const pecas = tasks.map(t => {
    const fc = (t.custom_fields || []).find(f => f.id === F_CLIENTE);
    const fp = (t.custom_fields || []).find(f => f.id === F_POST && f.value) || (t.custom_fields || []).find(f => /^data d[ea] postagem$/.test(norm(f.name || '').trim()) && f.value);
    let cliente = fc && fc.value != null ? (fc.type_config.options.find(o => o.orderindex == fc.value) || {}).name : null;
    if (!cliente) { const m = t.name.match(/^\s*\[([^\]]+)\]/); cliente = m ? m[1] : 'Sem cliente'; }
    if (!fc) avisos.push(`sem campo cliente: ${t.name.trim().slice(0, 60)}`);
    const extra = LISTAS.includes(t.list.id) ? '' : ` (lista: ${t.list.name})`;
    const ms = fp ? Number(fp.value) : null;
    const dias = ms ? Math.round((new Date(new Date(ms).toLocaleDateString('en-CA', { timeZone: tz }) + 'T00:00:00-03:00').getTime() - hoje0) / 864e5) : null;
    const quando = dias == null ? '' : dias < 0 ? ` · venceu há ${-dias} ${-dias === 1 ? 'dia' : 'dias'}` : dias === 0 ? ' · hoje' : dias === 1 ? ' · amanhã' : ` · em ${dias} dias`;
    const urg = ms && Number(ms) < hoje0 + 3 * 864e5;
    return { cliente, nome: t.name.replace(/\s+/g, ' ').trim(), url: t.url, ms, rot: (ms ? `posta ${dia(ms)}${quando}` : '⚠️ sem data de postagem') + extra, urg };
  });

  const ord = (a, b) => (a.ms ?? 9e15) - (b.ms ?? 9e15);
  const agora = new Date().toLocaleString('pt-BR', { timeZone: tz, day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit' }).replace(',', '');
  let out = `${M.titulo} · ${agora}** · ` + (pecas.length ? `${pecas.length} ${M.cheio}` : (buscaFalhou ? '⚠️ busca falhou, a lista pode estar incompleta' : M.vazio));
  const urg = pecas.filter(p => p.urg).sort(ord);
  if (urg.length) out += `\n\n**⚠️ Postagem vencida ou em até 2 dias**\n` + urg.map(p => `- ${p.cliente} · [${p.nome}](${p.url}) · ${p.rot}`).join('\n');
  const grupos = {};
  pecas.filter(p => !p.urg).forEach(p => (grupos[p.cliente] ||= []).push(p));
  for (const c of Object.keys(grupos).sort((a, b) => a.localeCompare(b, 'pt-BR')))
    out += `\n\n**${c}** (${grupos[c].length})\n` + grupos[c].sort(ord).map(p => `- [${p.nome}](${p.url}) · ${p.rot}`).join('\n');
  if (avisos.length) out += `\n\n**⚠️ Não consegui ler**\n` + avisos.map(a => `- ${a}`).join('\n');
  return out;
}

async function postar(env, nome, texto) {
  const M = MODOS[nome];
  return api(env, `https://api.clickup.com/api/v3/workspaces/${WS}/chat/channels/${M.canal}/messages`,
    { method: 'POST', body: JSON.stringify({ type: 'message', content: texto, content_format: 'text/md', assignee: M.assignee }) });
}

// ---------- Disparo das filas: uma invocação por fila, com registro e reenvio ----------
// Cada fila roda numa invocação própria (a CPU do plano grátis é curta). O KV guarda o que saiu em cada horário;
// a cada 5 min o cron confere e reenvia o que faltou: até 3 tentativas, 5 min entre elas, depois avisa no canal.
const SLOTS = [{ id: '10h', ini: 600, fim: 980 }, { id: '16h30', ini: 990, fim: 1200 }]; // minutos do dia em Brasília
const MAX_TENTATIVAS = 3, INTERVALO = 5 * 60000, TTL_FILA = 3 * 86400;
const agoraTxt = () => new Date().toLocaleString('pt-BR', { timeZone: tz });
function relogioBR() {
  const p = Object.fromEntries(new Intl.DateTimeFormat('en-CA', { timeZone: tz, year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', weekday: 'short', hourCycle: 'h23' }).formatToParts(new Date()).map(x => [x.type, x.value]));
  return { data: `${p.year}-${p.month}-${p.day}`, minutos: Number(p.hour) * 60 + Number(p.minute), util: !['Sat', 'Sun'].includes(p.weekday) };
}
const chaveFila = (data, slot, modo) => `fila:${data}:${slot}:${modo}`;

// primario = disparo do horário: posta mesmo se o KV falhar. Reenvio sem KV não posta, pra nunca duplicar.
async function executarFila(env, modo, slot, primario) {
  const k = chaveFila(relogioBR().data, slot, modo);
  let st = null;
  try { st = await env.POSTAR.get(k, 'json'); } catch (e) { if (!primario) return 'kv indisponível'; }
  if (st && (st.postada || st.avisado)) return 'já resolvida';
  if (st && Date.now() - st.at < INTERVALO) return 'aguardando intervalo';
  const n = ((st && st.n) || 0) + 1;
  if (n > MAX_TENTATIVAS) return 'tentativas esgotadas';
  try { await env.POSTAR.put(k, JSON.stringify({ n, at: Date.now() }), { expirationTtl: TTL_FILA }); }
  catch (e) { if (!primario) return 'kv indisponível'; }
  try {
    await postar(env, modo, await montar(env, modo));
    console.log(`fila ${modo} ${slot}: postada (tentativa ${n})`);
    try { await env.POSTAR.put(k, JSON.stringify({ postada: true, n, at: Date.now() }), { expirationTtl: TTL_FILA }); }
    catch (e) { console.error(`fila ${modo}: postou, mas não registrou · ${e.message}`); }
    return 'postada';
  } catch (e) {
    console.error(`fila ${modo} ${slot}: tentativa ${n} falhou · ${e.message}`);
    if (n >= MAX_TENTATIVAS) await avisarFalha(env, modo, slot, n, e.message);
    return 'falhou';
  }
}
async function avisarFalha(env, modo, slot, n, motivo) {
  await postar(env, modo, `⚠️ **Fila das ${slot} não rodou** · ${agoraTxt()}
${n} tentativas sem sucesso. Motivo: ${motivo}`);
  await env.POSTAR.put(chaveFila(relogioBR().data, slot, modo), JSON.stringify({ avisado: true, n, at: Date.now() }), { expirationTtl: TTL_FILA });
}
function dispararFila(env, modo, slot, primario) {
  return env.SELF.fetch(`${env.WORKER_URL.replace(/\/$/, '')}/?fila=${modo}&slot=${slot}${primario ? '&primario=1' : ''}`, { headers: { 'x-chave': env.PREVIEW_CHAVE } })
    .then(r => { if (!r.ok) throw new Error(`HTTP ${r.status}`); return r.text(); })
    .catch(e => console.error(`fila ${modo} ${slot}: invocação falhou · ${e.message}`));
}
// roda a cada 5 min no cron de 1 min: só age se a fila do horário não saiu
async function conferirFilas(env) {
  const { data, minutos, util } = relogioBR();
  if (!util || minutos % 5 !== 0) return;
  const slot = SLOTS.find(x => minutos >= x.ini + 5 && minutos <= x.fim);
  if (!slot) return;
  for (const modo of Object.keys(MODOS)) {
    const st = await env.POSTAR.get(chaveFila(data, slot.id, modo), 'json');
    if (st && (st.postada || st.avisado)) continue;
    if (st && Date.now() - st.at < INTERVALO) continue;
    // 3 tentativas sem resposta (a execução morreu antes de avisar): avisa daqui
    if (st && st.n >= MAX_TENTATIVAS) await avisarFalha(env, modo, slot.id, st.n, 'a execução foi interrompida antes de postar (ver os logs do Worker)');
    else await dispararFila(env, modo, slot.id, false);
  }
}

// ---------- Farol em tempo quase real ----------
const STATUS_POSTADO = 'postado/subido';
// roda o Farol numa invocação própria (no plano grátis cada invocação tem 50 subrequisições, e o Farol pode usar até 45)
async function dispararFarol(env) {
  if (!env.WORKER_URL || !env.PREVIEW_CHAVE || !env.SELF) return farol(env, api);
  const r = await env.SELF.fetch(`${env.WORKER_URL.replace(/\/$/, '')}/?farol=1`, { headers: { 'x-chave': env.PREVIEW_CHAVE } });
  if (!r.ok) throw new Error(`farol: HTTP ${r.status}`);
  return r.json();
}
// uma recontagem por vez: o lock dura 60 s; o que mudar enquanto ela roda fica marcado como pendente e o cron de 1 min repesca
async function recontarFarol(env) {
  await env.POSTAR.put('farol:lock', '1', { expirationTtl: 60 });
  await env.POSTAR.delete('farol:pendente');
  const avisos = await dispararFarol(env);
  if (avisos && avisos.length) console.error(`farol (status): ${avisos.join(' · ')}`);
}
// chamado pelo webhook do ClickUp a cada mudança de status no Calendário Editorial
async function pedirFarol(env, antes, depois) {
  if (antes !== STATUS_POSTADO && depois !== STATUS_POSTADO) return;
  await env.POSTAR.put('farol:pendente', '1', { expirationTtl: 3600 });
  if (await env.POSTAR.get('farol:lock')) return;
  await recontarFarol(env);
}

export default {
  async scheduled(evento, env, ctx) {
    if (evento.cron === '* * * * *') {
      ctx.waitUntil(cronPostar(env, api, texto => postar(env, 'aprovacao', texto)).catch(e => console.error(`postagem: ${e.message}`)));
      // Farol pendente (status mudou e a recontagem não saiu na hora, ou mudou durante a anterior)
      ctx.waitUntil(conferirFilas(env).catch(e => console.error(`conferência das filas: ${e.message}`)));
      ctx.waitUntil((async () => {
        if (await env.POSTAR.get('farol:pendente') && !(await env.POSTAR.get('farol:lock'))) await recontarFarol(env);
      })().catch(e => console.error(`farol pendente: ${e.message}`)));
      return;
    }
    if (evento.cron === '0 10 * * *') {
      ctx.waitUntil((async () => {
        const avisos = await farol(env, api);
        if (avisos.length) {
          try { await postar(env, 'aprovacao', `⚠️ **Farol de Clientes não atualizou direito** · ${new Date().toLocaleString('pt-BR', { timeZone: tz })}\n` + avisos.map(a => `- ${a}`).join('\n')); }
          catch (e) { console.error(`aviso do farol não saiu · ${e.message}`); }
        }
      })());
      return;
    }
    const slot = evento.cron === '0 13 * * 1-5' ? '10h' : '16h30';
    ctx.waitUntil((async () => { await dispararFila(env, 'aprovacao', slot, true); await dispararFila(env, 'revisao', slot, true); })());
  },
  // prévia sem postar, só com a chave: GET /?modo=revisao  (cabeçalho x-chave)
  async fetch(req, env, ctx) {
    // webhook do ClickUp (status -> "agendamento de postagem"): assinado com CLICKUP_WEBHOOK_SECRET
    if (req.method === 'POST' && new URL(req.url).pathname === '/webhook/clickup') return webhookPostar(req, env, api, ctx, (antes, depois) => pedirFarol(env, antes, depois));
    // arte da peça servida do Drive (URL secreta por peça, morre com o post)
    if (req.method === 'GET' && new URL(req.url).pathname.startsWith('/midia/')) return servirMidia(req, env);
    // publicação de uma peça (disparada pelo próprio cron, uma invocação por peça)
    if (req.method === 'POST' && new URL(req.url).pathname === '/publicar') return publicarUma(req, env, api, texto => postar(env, 'aprovacao', texto), ctx);
    if (!env.PREVIEW_CHAVE || req.headers.get('x-chave') !== env.PREVIEW_CHAVE) return new Response('não encontrado', { status: 404 });
    const q = new URL(req.url).searchParams;
    const modo = q.get('modo') === 'revisao' ? 'revisao' : 'aprovacao';
    // teste de postagem ponta a ponta no canal "Fila de Aprovação (antigo)", onde só o Francisco está
    if (q.get('teste') === '1') {
      const r = await api(env, `https://api.clickup.com/api/v3/workspaces/${WS}/chat/channels/2ky5cpep-5513/messages`,
        { method: 'POST', body: JSON.stringify({ type: 'message', content: '🧪 TESTE Cloudflare\n\n' + await montar(env, modo), content_format: 'text/md' }) });
      return new Response('postado no canal de teste: ' + ((r.data || r).id || 'sem id'));
    }
    if (q.get('fila') in MODOS) return new Response(await executarFila(env, q.get('fila'), q.get('slot') === '16h30' ? '16h30' : '10h', q.get('primario') === '1'));
    if (q.get('postar') === '1') { await cronPostar(env, api, null); return new Response('postagem: rodou'); }
    if (q.get('farol') === '1') return new Response(JSON.stringify(await farol(env, api)), { headers: { 'content-type': 'application/json' } });
    return new Response(await montar(env, modo), { headers: { 'content-type': 'text/plain; charset=utf-8' } });
  },
};
