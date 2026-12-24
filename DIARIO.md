# Diário de testes: mfilm-7d

Uma entrada por teste, a mais nova em cima. Registrar também o que deu errado.

Situação de cada afirmação: **medido** (visto aqui), **relatado** (outra pessoa
disse), **suposição**.

## Modelo para teste na câmera

```
## AAAA-MM-DD: título
- Arquivo testado (nome e SHA-256):
- Firmware Canon / cartão / lente / bateria:
- Risco avisado antes:
- Como voltar atrás:
- O que fiz, passo a passo:
- O que esperava:
- O que aconteceu (foto da tela, mensagem Err, luz do cartão):
- Voltou ao normal? Como:
- Conclusão e próximo passo:
```

---

## 2026-12-24: recompilar a base da 7D, sem M-Film

**Nada foi posto na câmera. Nenhum arquivo deste teste é para o cartão.**

| Pergunta | Resposta | Situação |
|---|---|---|
| A base compila? | Sim, a partir do changeset `7e5067c0a8cf` | medido |
| Compilar de novo dá o mesmo resultado? | Sim: 54 de 54 arquivos idênticos, em pastas diferentes | medido |
| É igual à oficial? | **Ainda não comparado.** `builds.magiclantern.fm` exige verificação anti-robô e o zip oficial não pôde ser baixado daqui | pendente |
| Outra pessoa já comparou? | Sim: o eos7d-magiclantern-lab relata os 19 módulos com código idêntico ao oficial e 448 bytes diferentes no `autoexec.bin`, não investigados | relatado |

### Resultado

- Compilador: GCC ARM 5.4.1 20160919, MD5 conferido com o do Launchpad.
- `autoexec.bin`: 472.160 bytes, SHA-256
  `528e594c9630a5455801998b33c5153e0e6488aaa98d3fdf926b39c95c7f9573`.
- 19 módulos `.mo`. O `ML-SETUP.FIR` não é compilado: vem pronto na fonte.
- O zip em si muda de SHA-256 a cada build, porque guarda o horário dos
  arquivos. Vale comparar o conteúdo, com `scripts/comparar.py`.

### O que descobri no caminho

Compilando em paralelo (`make -j8`, como nas instruções do lab), o
`autoexec.bin` saiu com tamanhos diferentes (472.480 e 472.512 bytes) a partir
da mesma fonte. Várias tarefas escrevem ao mesmo tempo o texto com a versão
(`version.bin`) e as linhas saem repetidas. O programa em si era igual, fora 3
bytes do horário. Compilando em série o problema some.

Isso *pode* explicar os 448 bytes do lab (suposição; só o zip oficial confirma).

### Alterações feitas na fonte

1. `patches/ml-lua_fix-make-4.3.patch`, do eos7d-magiclantern-lab: uma linha,
   para o GNU Make 4.3. Por isso o changeset aparece com `+` no binário.
2. Data, usuário e máquina fixos, para o resultado ser repetível.

### Avisos do log, sem efeito no zip

- `luac: command not found`: só pula a checagem de sintaxe dos scripts Lua.
- `installdoc Error 1 (ignored)`: a pasta `doc/cam` não existe nesta fonte.

### Falta para fechar

Comparar com `magiclantern-lua_fix.2020Dec28.7D203.zip`, baixado pelo dono:

```
python3 -I scripts/comparar.py OFICIAL.zip RECOMPILADO.zip
```
