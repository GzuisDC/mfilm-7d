#!/bin/bash
# Recompila a base da 7D (Magic Lantern lua_fix, 28/12/2020) SEM nada do M-Film,
# de forma que duas compilações deem o mesmo resultado, byte a byte.
#
#   scripts/compilar_base.sh PASTA_NOVA
#
# Precisa de: hg, make, gcc, perl, zip, rst2html, python2 com docutils<0.19 e o
# compilador ARM GCC 5.4 (2016q3) em ~/gcc-arm-none-eabi-5_4-2016q3.
#
# Ajustes (variáveis de ambiente). Para comparar com um zip oficial, copie dele
# os valores de "Built on" (estão em texto dentro do autoexec.bin):
#   DATA="2020-12-28 18:00:00"  QUEM=usuario  MAQUINA=nome
#   FONTE=clone_local_ou_url    PYTHON2=caminho    HG="comando do mercurial"
#
# RISCO: este script não toca em câmera nem em cartão. O zip que ele gera ainda
# não foi testado em câmera: não copie para o cartão.
set -euo pipefail

AQUI="$(cd "$(dirname "$0")/.." && pwd)"
[ $# = 1 ] || { sed -n '2,17p' "$0"; exit 1; }
[ ! -e "$1" ] || { echo "$1 já existe; escolha uma pasta nova"; exit 1; }
REV=7e5067c0a8cf
VERSAO=lua_fix.2020Dec28.7D203
FONTE="${FONTE:-https://foss.heptapod.net/magic-lantern/magic-lantern}"
DATA="${DATA:-2020-12-28 00:00:00}"
QUEM="${QUEM:-mfilm7d}"
MAQUINA="${MAQUINA:-recompilado}"
HG="${HG:-hg}"
PYTHON2="${PYTHON2:-$(command -v python2 || true)}"
[ -x "$PYTHON2" ] || { echo "falta o python2 (use PYTHON2=caminho)"; exit 1; }
CC=~/gcc-arm-none-eabi-5_4-2016q3/bin/arm-none-eabi-gcc
"$CC" --version | grep -q '5\.4\.1 20160919' || { echo "compilador ARM ausente ou de outra versão"; exit 1; }

mkdir -p "$1"; DEST="$(cd "$1" && pwd)"
# Comandos falsos só para esta compilação: o ML grava data, usuário e máquina no
# binário, e isso faria cada compilação sair diferente.
mkdir "$DEST/bin"
printf '#!/bin/sh\nTZ=UTC exec /usr/bin/date -d "%s UTC" "$@"\n' "$DATA" > "$DEST/bin/date"
printf '#!/bin/sh\necho "%s"\n' "$QUEM" > "$DEST/bin/whoami"
printf '#!/bin/sh\necho "%s"\n' "$MAQUINA" > "$DEST/bin/hostname"
printf '#!/bin/sh\nexec %s "$@"\n' "$HG" > "$DEST/bin/hg"
printf '#!/bin/sh\nexec "%s" "$@"\n' "$PYTHON2" | tee "$DEST/bin/python" > "$DEST/bin/python2"
chmod +x "$DEST"/bin/*
export PATH="$DEST/bin:$PATH" TZ=UTC

hg clone -q -U "$FONTE" "$DEST/ml"
hg -R "$DEST/ml" update -q -r $REV
patch -d "$DEST/ml" -p1 < "$AQUI/patches/ml-lua_fix-make-4.3.patch"
# A ficha de cada módulo pega a data pelo Python, não pelo comando date.
sed -i "s/^build_date = datetime.utcnow()/build_date = datetime.strptime('$DATA', '%Y-%m-%d %H:%M:%S')/" \
    "$DEST/ml/modules/readme2modulestrings.py"
grep -q '^build_date = datetime.strptime' "$DEST/ml/modules/readme2modulestrings.py"

# Sem -j de propósito: em paralelo, várias tarefas escrevem version.bin ao mesmo
# tempo e o autoexec.bin sai com tamanho diferente a cada vez.
if ! make -C "$DEST/ml/platform/7D.203" zip SHELL=/bin/bash VERSION=$VERSAO > "$DEST/build.log" 2>&1; then
    tail -30 "$DEST/build.log"; echo "FALHOU: ver $DEST/build.log"; exit 1
fi
cp "$DEST/ml/platform/7D.203/magiclantern-$VERSAO.zip" "$DEST/RECOMPILADO-$VERSAO.zip"
sha256sum "$DEST/RECOMPILADO-$VERSAO.zip"
