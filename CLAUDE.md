# CLAUDE.md: contexto do projeto mfilm-7d

Objetivo: portar o [M-Film](https://github.com/HNGSeries/mfilm-canon-film-simulation)
para a **Canon EOS 7D original** (2009, não a Mark II).

## Com quem você está falando

O dono do projeto é fotógrafo, não programador, mas mexe com embarcados
(ESP32, Arduino, CAN).

- Responder sempre em **português**.
- Explicar as decisões, com analogias de embarcados quando ajudarem.
- Passar links para estudo.

## Regras que não se quebram

1. **Nunca subir `ROM*.BIN`, `*.FIR` ou qualquer arquivo da Canon.** O
   repositório é público. O `.gitignore` bloqueia, mas `git add -f` e o upload
   pelo site do GitHub passam por cima dele: não usar nenhum dos dois para
   binários. Conferir `git status` antes de cada commit.
2. **Nada vai para a câmera sem dizer o risco e como voltar atrás**, por
   escrito, antes de entregar o arquivo.
3. Um build com `CONFIG_QEMU=y` **trava a câmera real** (relatado pelo
   eos7d-magiclantern-lab). Nunca vai para o cartão.
4. Todo teste na câmera é registrado no `DIARIO.md`.
5. Separar sempre o que foi **medido aqui**, o que **outra pessoa relatou** e o
   que é **suposição**.

## A câmera

- Dois DIGIC 4 (mestre e escravo). O Magic Lantern roda no **escravo**.
- Firmware Canon exigido: **2.0.3**, exatamente.
- O emulador (qemu-eos) não emula o mestre e para antes da interface. Só serve
  para conferir o começo do boot. O teste final é na câmera do dono.

## Base

| Item | Valor |
|---|---|
| Build oficial que funciona | `magiclantern-lua_fix.2020Dec28.7D203.zip` |
| Fonte | Mercurial `https://foss.heptapod.net/magic-lantern/magic-lantern`, branch `lua_fix` |
| Changeset | `7e5067c0a8cf` |
| Plataforma | `platform/7D.203` |
| Compilador | GCC ARM 5.4.1, `gcc-arm-none-eabi-5_4-2016q3-20160926` |
| MD5 do compilador (Linux, publicado no Launchpad) | `f7004b904541c09a8a0a7a52883c9e5b` |

O M-Film é feito sobre outra árvore, o `magiclantern_simplified` (commit
`ed3e7c0`), que não compila para a 7D. O port é, portanto, levar o M-Film
para a árvore antiga, e não apenas acrescentar uma câmera à lista dele.

## Compilar e comparar

```
scripts/compilar_base.sh PASTA_NOVA                    # cerca de 2 minutos
python3 -I scripts/comparar.py OFICIAL.zip NOSSO.zip   # só lê
```

- **Não usar `make -j`** para gerar o `autoexec.bin`: há uma corrida na escrita
  de `version.bin` e o resultado muda a cada vez (ver `DIARIO.md`).
- No Ubuntu 24.04 não há pacote `python2`; foi usado o Python 2.7 do Miniconda2,
  passado em `PYTHON2=`.
- O zip oficial só pode ser baixado por uma pessoa no navegador. Ele contém um
  `.FIR`: guardar fora do repositório.

## Referências

- [PORTING.md do M-Film](https://github.com/HNGSeries/mfilm-canon-film-simulation/blob/main/PORTING.md)
- [eos7d-magiclantern-lab](https://github.com/marcpauner/eos7d-magiclantern-lab): compilação reproduzível da base
- [souper7d](https://github.com/thebakers-club/souper7d): revelação dentro da 7D

## Etapas

Uma de cada vez: parar no fim de cada uma e mostrar o resultado.

1. Proteger o repositório, documentar, recompilar a base sem M-Film e comparar
   com a oficial. Estado e números: `DIARIO.md`.
2. A combinar com o dono.
