#!/usr/bin/env bash
# Publica no repositório da empresa (github.com/operacional-briolab/lince-automacoes) só o que as
# rotinas na nuvem usam: scripts do ClickUp, mapa de clientes, guias de legenda e as instruções da rotina.
# O RatosOS continua sendo a fonte; este script copia e sobe. Rodar da raiz do RatosOS:
#   bash sistema/scripts/publicar-automacoes.sh
# Nunca copia .env, diário, contexto, conversas ou trabalho de cliente que não seja guia.
set -euo pipefail
RAIZ="$(cd "$(dirname "$0")/../.." && pwd)"
DEST="${AUTOMACOES_DIR:-$HOME/lince-automacoes}"
REPO="https://github.com/operacional-briolab/lince-automacoes.git"

[ -d "$DEST/.git" ] || git clone -q "$REPO" "$DEST" 2>/dev/null || { mkdir -p "$DEST"; git -C "$DEST" init -q -b main; git -C "$DEST" remote add origin "$REPO"; }
git -C "$DEST" pull -q --ff-only origin main 2>/dev/null || true
git -C "$DEST" config user.name "Lince & Co (automações)"
git -C "$DEST" config user.email "operacional-briolab@users.noreply.github.com"

# limpa o que é espelho (mantém .git e os arquivos próprios do repo da empresa)
rm -rf "$DEST/operacao" "$DEST/clientes"
mkdir -p "$DEST/operacao/clickup/legendas"
cp "$RAIZ/operacao/clickup/cu.mjs" "$DEST/operacao/clickup/"
cp "$RAIZ/operacao/clickup/legendas/"{pendentes.cjs,gravar.cjs,clientes.json} "$DEST/operacao/clickup/legendas/"

# só clientes que estão no mapa da rotina: AGENTS.md da pasta + os .md de marca/
for pasta in $(node -e "const m=require(process.argv[1]);console.log([...new Set(Object.values(m).map(c=>c.pasta))].join(' '))" "$RAIZ/operacao/clickup/legendas/clientes.json"); do
  [ -f "$RAIZ/$pasta/marca/legendas.md" ] || continue
  mkdir -p "$DEST/$pasta/marca"
  cp "$RAIZ/$pasta/marca/"*.md "$DEST/$pasta/marca/"
  [ -f "$RAIZ/$pasta/AGENTS.md" ] && cp "$RAIZ/$pasta/AGENTS.md" "$DEST/$pasta/"
done

# arquivos próprios do repo da empresa (moram em sistema/automacoes/ no RatosOS)
cp "$RAIZ/sistema/automacoes/"* "$DEST/"
cp "$RAIZ/sistema/automacoes/.gitignore" "$DEST/" 2>/dev/null || true

# trava de segurança: nada com cara de segredo sobe
if grep -rlE "sk-[A-Za-z0-9]{10}|ghp_|pk_[0-9]+_[A-Z0-9]{10}|-----BEGIN|AKIA[0-9A-Z]{12}" "$DEST" --exclude-dir=.git; then
  echo "PAREI: arquivo acima tem cara de segredo. Nada foi enviado."; exit 1
fi

cd "$DEST"
git add -A
if git diff --cached --quiet; then echo "lince-automacoes: nada mudou."; exit 0; fi
git commit -q -m "atualiza a partir do RatosOS ($(date +%Y-%m-%d))"
git push -q -u origin main
echo "lince-automacoes: subiu $(git diff --stat HEAD~1 2>/dev/null | tail -1)"
