#!/usr/bin/env python3
"""Compara dois zips do Magic Lantern, arquivo por arquivo.

    python3 -I scripts/comparar.py OFICIAL.zip NOSSO.zip

Só lê: nada é extraído para o disco nem executado.
- .mo (módulos, formato ELF): compara seção por seção. Seções "carregadas"
  são as que a câmera põe na memória, mais as relocações.
- autoexec.bin e outros: compara byte a byte e mostra os trechos diferentes.
"""
import hashlib
import struct
import sys
import zipfile

SHF_ALLOC = 2


def secoes(d):
    """{nome: (carregada?, bytes)} de um ELF de 32 bits little-endian."""
    if d[:6] != b"\x7fELF\x01\x01":
        raise ValueError("não é ELF32 little-endian")
    shoff, = struct.unpack_from("<I", d, 0x20)
    entsize, n, istr = struct.unpack_from("<HHH", d, 0x2E)
    cab = [struct.unpack_from("<10I", d, shoff + i * entsize) for i in range(n)]
    tab = d[cab[istr][4]:cab[istr][4] + cab[istr][5]]
    saida, vistos = {}, {}
    for c in cab[1:]:
        nome = tab[c[0]:tab.index(b"\0", c[0])].decode("latin1")
        k = vistos[nome] = vistos.get(nome, 0) + 1
        if k > 1:
            nome += "#%d" % k
        # tipo 8 = NOBITS (.bss): não tem bytes no arquivo, só tamanho
        corpo = struct.pack("<I", c[5]) if c[1] == 8 else d[c[4]:c[4] + c[5]]
        alvo_carregado = c[1] in (4, 9) and c[7] < n and cab[c[7]][2] & SHF_ALLOC
        saida[nome] = (bool(c[2] & SHF_ALLOC or alvo_carregado), corpo)
    return saida


def trechos(a, b, folga=8):
    """Intervalos [ini, fim) onde a e b diferem, juntando os vizinhos."""
    r = []
    for i in (i for i, (x, y) in enumerate(zip(a, b)) if x != y):
        if r and i - r[-1][1] <= folga:
            r[-1][1] = i + 1
        else:
            r.append([i, i + 1])
    return r


def deslocamento(a, b, n=64):
    """Quantos bytes o conteúdo de b está à frente do de a (voto da maioria)."""
    votos = {}
    for i in range(0, len(a) - n, max(n, len(a) // 200)):
        t = a[i:i + n]
        if len(set(t)) > 16 and a.count(t) == 1 and b.count(t) == 1:
            d = b.index(t) - i
            votos[d] = votos.get(d, 0) + 1
    return max(votos, key=votos.get) if votos else 0


def legivel(d, i, f):
    return "".join(chr(c) if 32 <= c < 127 else "." for c in d[max(0, i - 12):f + 12])


def mostra(a, b, recuo="      ", limite=40):
    if len(a) != len(b):
        print("%stamanhos: %d e %d (daí em diante os bytes podem estar só deslocados)"
              % (recuo, len(a), len(b)))
    t = trechos(a, b)
    print("%s%d bytes diferentes em %d trechos"
          % (recuo, sum(x != y for x, y in zip(a, b)), len(t)))
    for i, f in t[:limite]:
        print("%s0x%06x +%-4d A|%s|" % (recuo, i, f - i, legivel(a, i, f)[:90]))
        print("%s               B|%s|" % (recuo, legivel(b, i, f)[:90]))
    if len(t) > limite:
        print("%s... mais %d trechos" % (recuo, len(t) - limite))


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    zs = []
    for p in sys.argv[1:]:
        with open(p, "rb") as f:
            print("%s  %s" % (hashlib.sha256(f.read()).hexdigest(), p))
        z = zipfile.ZipFile(p)
        zs.append({n: z.read(n) for n in z.namelist() if not n.endswith("/")})
    A, B = zs
    for n in sorted(A.keys() - B.keys()):
        print("SÓ EM A   ", n)
    for n in sorted(B.keys() - A.keys()):
        print("SÓ EM B   ", n)
    iguais = mods = mods_ok = 0
    for n in sorted(A.keys() & B.keys()):
        a, b = A[n], B[n]
        mods += n.endswith(".mo")
        if a == b:
            iguais += 1
            mods_ok += n.endswith(".mo")
            continue
        if n.endswith(".mo"):
            sa, sb = secoes(a), secoes(b)
            dif = [s for s in sorted(sa.keys() | sb.keys()) if sa.get(s) != sb.get(s)]
            carreg = [s for s in dif if (sa.get(s) or sb.get(s))[0]]
            # .module_strings é a ficha do módulo (nome, data, autor do build)
            cod = [s for s in carreg if ".module_strings" not in s]
            mods_ok += not cod
            print("DIFERENTE ", n, "| código e dados:", "DIFEREM" if cod else "iguais",
                  "| seções diferentes:", ", ".join(dif) or "nenhuma (só cabeçalhos)")
            for s in carreg:
                print("   ", s)
                mostra(sa.get(s, (0, b""))[1], sb.get(s, (0, b""))[1])
        else:
            print("DIFERENTE ", n)
            if len(a) != len(b):
                # No autoexec.bin o texto da versão fica no começo; se ele muda de
                # tamanho, desloca o resto. Descobre o deslocamento e o desfaz.
                d = deslocamento(a, b)
                print("      tamanhos %d e %d; conteúdo deslocado em %d bytes" % (len(a), len(b), d))
                print("      início de A|%s|" % legivel(a, 0, 260))
                print("      início de B|%s|" % legivel(b, 0, 260))
                print("      comparando com o deslocamento desfeito:")
                a, b = a[max(0, -d):], b[max(0, d):]
                k = min(len(a), len(b))
                a, b = a[:k], b[:k]
            mostra(a, b)
    comuns = len(A.keys() & B.keys())
    print("\nRESUMO: %d arquivos em A, %d em B, %d em comum, %d idênticos"
          % (len(A), len(B), comuns, iguais))
    print("        módulos com código e dados idênticos: %d de %d" % (mods_ok, mods))


main()
