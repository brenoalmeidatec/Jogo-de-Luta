"""Reacoes a partir das poses do proprio lutador. A base permanece no eixo do SFF."""
from pathlib import Path
import re

import numpy as np
from PIL import Image

import conferir_sff
import efeitos
from agachamento_elenco import acao
from ligar_pecas import ler_remap, por_remap
from pengaro_todo import dobrar
from regua_sff import Sprites

GRUPO = 57536
LINHA = re.compile(r"^(\d+),\s*(\d+),\s*(-?\d+),\s*(-?\d+),\s*(-?\d+)[ \t]*$", re.M)


def aplicar(nome, pasta):
    air, cns, sff = (pasta / f"{nome}.{ext}" for ext in ("air", "cns", "sff"))
    texto = air.read_text(encoding="utf8")
    if "; reacoes elenco 53" in texto:
        return
    estados = cns.read_text(encoding="utf8")
    remap = ler_remap(estados)
    sp = Sprites(sff)
    grupo = 7910 if nome in ("gutto", "raiclaven") else GRUPO
    assert not any(g == grupo for g, _ in sp.nos)
    pal, nos, _ = conferir_sff.ler(sff)
    png, rle, novos = [], [], {}
    for no in nos:
        item = tuple(no[k] for k in ("g", "i", "w", "h", "x", "y", "px"))
        if no.get("png"):
            png.append(item)
        else:
            rle.append((*item, no["pi"]))

    inicio = len(png)

    def pose(linha, graus, tempo):
        g, k, x, y, _ = map(int, linha.groups())
        if not graus:
            return f"{g},{k}, {x},{y}, {tempo}"
        pixels, ax, ay = sp.rgba(g, k)
        margem = 80
        tela = np.pad(pixels, ((margem, margem), (margem, margem), (0, 0)))
        im = Image.fromarray(dobrar(tela, graus))
        caixa = im.getbbox()
        assert 0 < caixa[0] < caixa[2] < im.width and 0 < caixa[1] < caixa[3] < im.height
        arte = im.crop(caixa)
        chave = (grupo, len(png)-inicio)
        png.append((*chave, *arte.size, ax+margem-caixa[0], ay+margem-caixa[1], efeitos.blob_png(arte)))
        if (g, k) in remap:
            novos[chave] = remap[g, k]
        return f"{grupo},{chave[1]}, {x},{y}, {tempo}"

    def montar(n, receita):
        nonlocal texto
        m = acao(texto, n)
        linhas = list(LINHA.finditer(m[0]))
        assert linhas, (nome, n)
        inicio = 0
        partes = []
        for i, l in enumerate(linhas):
            prefixo = m[0][inicio:l.start()]
            partes.append(prefixo)
            # A caixa individual do Hazak precisa acompanhar cada subquadro.
            caixas = re.search(r"(?ms)^Clsn2:.*", prefixo)
            alternativas = receita(i, int(l[5]))
            for j, (graus, duracao) in enumerate(alternativas):
                if j:
                    partes.append("\n")
                    if caixas:
                        partes.append(caixas[0])
                partes.append(pose(l, graus, duracao))
            inicio = l.end()
        partes.append(m[0][inicio:])
        texto = texto[:m.start()] + "".join(partes) + texto[m.end():]

    def recuo(i, tempo):
        ang = (-6, -8, -10, -8)[i % 4]
        if nome == "gutto":
            return [(ang, 3), (ang-2, tempo-3)]
        return [(ang, tempo)]

    if nome != "pengaro":
        montar(21, recuo)
    if nome == "gutto":
        montar(20, lambda i, t: [(0, 3), (3 if i % 2 else -3, t-3)])
    if nome in ("gutto", "gbzin"):
        montar(100, lambda i, t: [(6, 2), (10, t-2)])
    if nome != "hazaki":
        montar(105, lambda i, t: [(0, t)] if t > 0 else [(-5, 3), (-10, 8), (0, -1)])
        montar(131, lambda i, t: [(-6, 3), (0, t)])
        montar(5030, lambda i, t: [(5, 3), (0, 4), (-7, t)])
    montar(132, lambda i, t: [(-7, 3), (0, t)])
    montar(5040, lambda i, t: [(0, 4), (-12, t)])
    if nome == "hazaki":
        for n, ang in [(5000, -10), (5010, 12), (5020, 9)]:
            montar(n, lambda i, t: [(ang, 3), (0, t-3)] if i == 0 else [(0, t)])
        montar(5300, lambda i, t: [(-7 if i else 9, 4), (0, t-4)])
    efeitos.gravar(sff, pal, rle, png)
    air.write_text(texto.rstrip()+"\n\n; reacoes elenco 53\n", encoding="utf8", newline="\n")
    cns.write_text(por_remap(estados, novos) if novos else estados, encoding="utf8", newline="\n")


if __name__ == "__main__":
    for lutador in ("gutto", "raiclaven", "pengaro", "gbzin", "hazaki"):
        aplicar(lutador, Path(__file__).resolve().parents[1] / "chars" / lutador)
        print(lutador, flush=True)

