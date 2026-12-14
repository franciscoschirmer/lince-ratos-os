// Migra a legenda que está na descrição da tarefa pro campo "Legenda" (workspace, 0171e116-...),
// um parágrafo por linha, com linha em branco entre eles (é assim que o portal e a postagem lêem).
// Uso, na raiz do repo:  node operacao/clickup/legendas/migrar-legendas.cjs <list_id> [<list_id> ...] [--todas-menos 901325858184] [--seco]
// Pula tarefa que já tem o campo preenchido. Duas legendas na descrição: usa a última (a mais nova) e lista no relatório.
// Relatório e log em operacao/clickup/legendas/<data>-<lista>.txt. Usa o token do .env pelo cu.mjs (não conta no limite do conector).
const fs=require('fs');
const strip=s=>s.replace(/<br\s*\/?>/gi,'\n').replace(/\\([\\`*_{}\[\]()#+\-.!|>~])/g,'$1');
const clean=l=>l.replace(/^[\s#>*_|◆📝\-•]+/u,'').replace(/[*_|\s]+$/,'').trim();
const HEAD=/^(sugest[aã]o de )?legenda(\s*(nova|sugerida|final|de publica[cç][aã]o|da equipe|aprovada))?\s*(\([^)]*\))?\s*:?\s*/i;
function extrai(md){
  md=strip(md);
  const L=md.split(/\r?\n/);const caps=[];
  for(let i=0;i<L.length;i++){
    const raw=L[i];const c=clean(raw.replace(/\*\*/g,''));
    const m=c.match(HEAD); if(!m) continue;
    if(/^legenda(s)? din[aâ]mica/i.test(c)||/^legendas\b/i.test(c)) continue;
    let rest=c.slice(m[0].length).trim();
    // heading line must be short or "Legenda:" inline
    const isHeading=/^\s*#/.test(raw)||/^\s*\*\*/.test(raw)||/^\s*\|/.test(raw)||/^legenda\s*:/i.test(c)||rest==='';
    if(!isHeading) continue;
    const out=[]; if(rest) out.push(rest);
    // table cell: content in same raw line after the label, already split by <br>
    for(let k=i+1;k<L.length;k++){
      const r=L[k];const t=r.trim();
      if(/^#{1,6}\s/.test(t)||/^(\* \* \*|---+|\*\*\*+|___+)$/.test(t)) break;
      const tem=out.some(x=>x.trim()); if(/^_\s*(j[aá] existe|a legenda acima|legenda provis|conferir antes|transcri|nota|obs)/i.test(t)){ if(tem) break; else continue; }
      if(/^\|/.test(t)&&/\|\s*$/.test(t)&&tem) break;
      if(/^\*\*[^*]{2,40}:\*\*\s*$/.test(t)&&tem) break; // novo rótulo
      if(tem&&/^\W{0,4}\s*(\*\*)?(NOTA\b|Obs[.:]|⚠)/i.test(t)) break;
      out.push(r);
    }
    caps.push({at:i,head:c.slice(0,60),txt:out.join('\n')});
  }
  return caps;
}
function formata(t){
  t=t.replace(/^\s*>\s?/gm,'').replace(/\|/g,' ').replace(/\[([^\]]+)\]\((https?:[^)]+)\)/g,'$1').replace(/\*\*([^*]+)\*\*/g,'$1').replace(/(^|\s)_([^_\n]+)_(?=\s|$|[.,!?])/g,'$1$2').replace(/\*\*/g,'');
  const ls=t.split(/\n/).map(l=>l.replace(/^\s*([*\-]|\d+\.)\s+(?=\S)/,m=>/\d/.test(m)?m.trim()+' ':'').replace(/\s+$/,'').trim()).filter(l=>l);
  return ls.join('\n\n').trim();
}
const {execFileSync}=require('child_process');
const F='0171e116-f5c3-412c-9eb3-35a5121c7046';
const api=(m,u,body)=>{const o=execFileSync('node',['operacao/clickup/cu.mjs','api',m,u],{input:body?JSON.stringify(body):'',env:{...process.env,MSYS_NO_PATHCONV:'1'},stdio:['pipe','pipe','pipe'],maxBuffer:64e6,encoding:'utf8'});return o.trim()?JSON.parse(o):{};};
const sleep=ms=>Atomics.wait(new Int32Array(new SharedArrayBuffer(4)),0,0,ms);
const args=process.argv.slice(2);const seco=args.includes('--seco');
let listas=args.filter(a=>/^\d+$/.test(a));
const ti=args.indexOf('--todas-menos');
if(ti>=0){const fora=new Set(args.slice(ti+1).filter(a=>/^\d+$/.test(a)));listas=[];
  for(const sp of api('GET','/v2/team/90132863446/space?archived=false').spaces){
    for(const l of api('GET',`/v2/space/${sp.id}/list?archived=false`).lists)listas.push(l.id);
    for(const f of api('GET',`/v2/space/${sp.id}/folder?archived=false`).folders)for(const l of f.lists)listas.push(l.id);}
  listas=listas.filter(l=>!fora.has(l));}
const hoje=new Date().toISOString().slice(0,10);
for(const lista of listas){
  const log=`operacao/clickup/legendas/${hoje}-${lista}.txt`;let ok=0,er=0,ja=0,multi=[];
  for(let p=0;p<100;p++){
    const r=api('GET',`/v2/list/${lista}/task?include_closed=true&subtasks=true&include_markdown_description=true&page=${p}`);
    for(const t of r.tasks||[]){
      const cf=(t.custom_fields||[]).find(f=>f.id===F);if(cf&&cf.value){ja++;continue;}
      const d=t.markdown_description||t.description||'';if(!/legenda/i.test(d))continue;
      const cs=extrai(d).map(c=>({...c,f:formata(c.txt)})).filter(c=>c.f.length>=20&&!/whisper|^a produzir/i.test(c.f));
      if(!cs.length)continue; if(cs.length>1)multi.push(t.id+' '+t.name.trim());
      if(seco){fs.appendFileSync(log,`seco ${t.id} ${t.name.trim()}\n${cs.at(-1).f}\n---\n`);ok++;continue;}
      try{api('POST',`/v2/task/${t.id}/field/${F}`,{value:cs.at(-1).f});fs.appendFileSync(log,`ok ${t.id} ${t.name.trim()}\n`);ok++;}
      catch(e){fs.appendFileSync(log,`erro ${t.id} ${String(e.stderr).slice(0,200)}\n`);er++;sleep(5000);}
      sleep(700);
    }
    if(r.last_page!==false||!(r.tasks||[]).length)break;
  }
  fs.appendFileSync(log,`\nlista ${lista}: gravadas ${ok}, erros ${er}, já tinham ${ja}\nduas legendas (usei a última):\n${multi.join('\n')}\n`);
  console.log(lista,'gravadas',ok,'erros',er,'já tinham',ja,'multi',multi.length);
}
