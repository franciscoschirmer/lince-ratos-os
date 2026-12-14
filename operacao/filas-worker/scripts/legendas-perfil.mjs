// Puxa as últimas legendas postadas no Instagram de um cliente pela Graph API.
// Usa os tokens de página de operacao/filas-worker/contas-meta.json (fora do git). Nunca imprime token.
//
//   node operacao/filas-worker/scripts/legendas-perfil.mjs --listar          lista as contas alcançáveis
//   node operacao/filas-worker/scripts/legendas-perfil.mjs <nome> [qtd=15]   legendas mais recentes (nome = pedaço do nome da página)
import { readFileSync } from 'node:fs';
import dns from 'node:dns';
dns.setDefaultResultOrder('ipv4first'); // nesta máquina o node trava tentando IPv6 no graph.facebook.com

const G = 'https://graph.facebook.com/v21.0';
const norm = s => s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
const contas = Object.values(JSON.parse(readFileSync('operacao/filas-worker/contas-meta.json', 'utf8')))
  .filter(c => c?.instagram?.ig_user_id);

const [alvo, qtdArg] = process.argv.slice(2);
if (!alvo || alvo === '--listar') {
  for (const c of contas) console.log(`${c.pagina} · ig ${c.instagram.ig_user_id}`);
  process.exit(0);
}

const achadas = contas.filter(c => norm(c.pagina).includes(norm(alvo)));
if (achadas.length !== 1) {
  console.log(achadas.length ? 'Mais de uma conta bate com esse nome:' : 'Nenhuma conta bate com esse nome. Contas alcançáveis:');
  for (const c of achadas.length ? achadas : contas) console.log(`  ${c.pagina}`);
  process.exit(1);
}

const { pagina, instagram: { ig_user_id, token } } = achadas[0];
const qtd = Math.min(Number(qtdArg) || 15, 50);
const url = `${G}/${ig_user_id}/media?fields=caption,timestamp,media_type,media_product_type,permalink&limit=${qtd}&access_token=${token}`;
const r = await fetch(url);
const j = await r.json();
if (j.error) {
  console.log(`A Meta recusou (${j.error.code ?? '?'}): ${String(j.error.message || '').replaceAll(token, '***')}`);
  process.exit(1);
}

const perfil = await (await fetch(`${G}/${ig_user_id}?fields=username,biography,followers_count&access_token=${token}`)).json();
console.log(`# ${pagina} · @${perfil.username ?? '?'} · ${perfil.followers_count ?? '?'} seguidores`);
if (perfil.biography) console.log(`Bio: ${perfil.biography.replace(/\n/g, ' / ')}`);
console.log('');
for (const m of j.data || []) {
  const tipo = m.media_product_type === 'REELS' ? 'Reels' : m.media_type === 'CAROUSEL_ALBUM' ? 'Carrossel' : m.media_type;
  console.log(`## ${m.timestamp.slice(0, 10)} · ${tipo} · ${m.permalink}`);
  console.log((m.caption || '(sem legenda)').trim());
  console.log('');
}
