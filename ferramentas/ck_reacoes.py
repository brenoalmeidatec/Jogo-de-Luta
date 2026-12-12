"""Segunda passagem do CK, depois de ritmo_ck. Coordenadas em pixels HD."""
from pathlib import Path
import re

import numpy as np
from PIL import Image

import conferir_sff
import efeitos
from agachamento_elenco import acao
from ck_combate_baixo import poses
from ck_guarda import KIT
from ligar_pecas import ler_remap, por_remap
from pengaro_todo import dobrar
from regua_sff import Sprites, rachaduras, soltos, _tapar

GRUPO = 7900
EIXO = (300, 420)
LINHA = re.compile(r"^(\d+),\s*(\d+),\s*0,\s*0,\s*(-?\d+)[ \t]*$", re.M)
# Primeiro elemento da sequencia repetida e rotacao do tronco por elemento.
# Mantemos a base, as caixas ativas, o avanco e o tempo de cada contato.
PESO = {
    311: (2, [-6, 0, 3, -4]), 312: (3, [0, 4, -5]),
    331: (3, [0, -4, 3]), 332: (3, [0, -5, 3]),
    341: (3, [0, -4, 3]), 343: (3, [0, 4, -4]),
    345: (3, [0, -5, 3]), 346: (3, [0, 3, -5]),
    349: (3, [0, -5, 4]), 830: (2, [0, 4, 1, -5]),
    840: (2, [0, 5, 1, -5]), 1501: (3, [0, -6]),
    1701: (6, [-6, 0, 4, -5]), 3200: (4, [0, -5]),
    3401: (3, [0, -5]), 3403: (3, [0, 5]),
    3423: (3, [0, 4, -5]), 3432: (3, [0, -5, 4]),
    3433: (4, [0, 5, -4]), 3435: (3, [0, -5, 4]), 3436: (3, [0, -7]),
}


def aplicar(pasta):
    air, cns, sff = [pasta / f"ck.{ext}" for ext in ("air", "cns", "sff")]
    texto = air.read_text(encoding="utf8")
    if "; CK reacoes 53" in texto:
        return
    estados = cns.read_text(encoding="utf8")
    remap = ler_remap(estados)
    sp = Sprites(sff)
    assert not any(g == GRUPO for g, i in sp.nos)
    pal, nos, _ = conferir_sff.ler(sff)
    png, rle, novos = [], [], {}
    for no in nos:
        item = tuple(no[k] for k in ("g", "i", "w", "h", "x", "y", "px"))
        if no.get("png"):
            png.append(item)
        else:
            rle.append((*item, no["pi"]))

    def tela(chave):
        pixels, x, y = sp.rgba(*chave)
        im = Image.new("RGBA", (600, 500))
        im.alpha_composite(Image.fromarray(pixels), (EIXO[0]-x, EIXO[1]-y))
        return im

    def inserir(im, original=None):
        caixa = im.getbbox()
        assert 0 < caixa[0] < caixa[2] < im.width and 0 < caixa[1] < caixa[3] < im.height
        arte = im.crop(caixa)
        chave = (GRUPO, len(png) - inicio)
        png.append((*chave, *arte.size, EIXO[0]-caixa[0], EIXO[1]-caixa[1], efeitos.blob_png(arte)))
        if original in remap:
            novos[chave] = remap[original]
        return f"{chave[0]},{chave[1]}"

    inicio = len(png)

    def quadro(linha, im, tempo=None):
        original = tuple(map(int, linha.group(1, 2)))
        return f"{inserir(im, original)}, 0,0, {tempo if tempo is not None else linha[3]}"

    def substituir(numero, funcao):
        nonlocal texto
        bloco = acao(texto, numero)
        linhas = iter(enumerate(LINHA.finditer(bloco[0]), 1))
        novo = LINHA.sub(lambda _: funcao(*next(linhas)), bloco[0])
        texto = texto[:bloco.start()] + novo + texto[bloco.end():]

    def inclinar(im, graus):
        return Image.fromarray(dobrar(np.asarray(im), graus))

    for numero, (primeiro, angulos) in PESO.items():
        def acompanhar(i, linha):
            if numero == 1701 and i <= 5:
                return quadro(linha, tela((48079, (1, 5, 9, 14, 18)[i-1])))
            if not primeiro <= i < primeiro + len(angulos):
                return linha[0]
            ang = angulos[i-primeiro]
            if not ang:
                return linha[0]
            return quadro(linha, inclinar(tela((int(linha[1]), int(linha[2]))), ang))
        substituir(numero, acompanhar)

    def costura(i, linha):
        if i not in (2, 3, 4):
            return linha[0]
        im = np.array(tela((7600, i+2)))
        return quadro(linha, Image.fromarray(_tapar(im, rachaduras(im))))
    substituir(761, costura)

    # O desenho antigo inclui riscos, estrelas e cacos no sprite do corpo.
    # O efeito tem sua propria camada, exatamente no mesmo eixo e pelo mesmo tempo.
    for numero, elementos in [(765, (1, 3, 4)), (2000, (12, 14))]:
        controladores = []
        def separar(i, linha):
            if i not in elementos:
                return linha[0]
            corpo = np.array(tela((int(linha[1]), int(linha[2]))))
            mascara = np.logical_or.reduce(soltos(corpo[..., 3] > 0))
            efeito = np.zeros_like(corpo)
            efeito[mascara] = corpo[mascara]
            corpo[mascara] = 0
            anim = 28600 + len(controladores) + (10 if numero == 2000 else 0)
            sprite = inserir(Image.fromarray(efeito))
            camadas.append(f"[Begin Action {anim}]\n{sprite}, 0,0, {linha[3]}\n\n")
            controladores.append(f"""[State {numero}, Detalhe {i}]
type = Explod
triggerall = Anim = {numero}
trigger1 = AnimElem = {i}
anim = {anim}
postype = p1
pos = 0,0
bindtime = -1
scale = .333333,.333333
removetime = -2
removeongethit = 1
pausemovetime = 150
sprpriority = 3

""")
            return quadro(linha, Image.fromarray(corpo))
        camadas = []
        substituir(numero, separar)
        texto += "\n" + "".join(camadas)
        marca = f"[State {numero}, "
        estados = estados.replace(marca, "".join(controladores) + marca, 1)

    def sequencia(numero, quadros):
        def montar(i, linha):
            assert i == 1
            return "\n".join(quadro(linha, im, tempo) for im, tempo in quadros)
        substituir(numero, montar)

    def corrida(i, linha):
        if i != 5:
            return linha[0]
        return quadro(linha, tela((48003, 4)), 2) + "\n" + quadro(linha, inclinar(tela((48003, 0)), 6), 1)
    substituir(100, corrida)
    sequencia(105, [(inclinar(tela((57534, 4001)), -5), 3),
                     (inclinar(tela((57534, 4303)), -10), 9),
                     (inclinar(tela((57534, 4700)), -7), -1)])

    base, frente, _, variantes = poses()
    base.alpha_composite(frente)
    def baixa(tronco, ang):
        im = Image.new("RGBA", (600, 500))
        im.alpha_composite(base, (150, 68))
        im.alpha_composite(tronco, (150, 68))
        return inclinar(im, ang)
    bloqueio = baixa(variantes["bloqueio"], 0)
    sequencia(131, [(baixa(variantes["bloqueio"], -6), 3), (bloqueio, -1)])
    # A guarda no ar usa o quadril recolhido do salto e a dupla de luvas fechada.
    salto = tela((57534, 4103))
    altura = 287
    defesa = Image.open(KIT / "guarda/agachado-bloqueio.png").convert("RGBA")
    salto.paste((0, 0, 0, 0), (0, 0, salto.width, altura-8))
    salto.alpha_composite(defesa, (260, altura-defesa.height))
    sequencia(132, [(inclinar(salto, -7), 3), (salto, -1)])
    for n in (122, 142, 152):
        substituir(n, lambda i, l: quadro(l, salto))

    sequencia(5030, [(tela((48006, 0)), 3), (tela((48018, 3)), 4),
                      (inclinar(tela((48018, 3)), -9), -1)])
    sequencia(5040, [(tela((48065, 3)), 4), (tela((48066, 2)), -1)])
    efeitos.gravar(sff, pal, rle, png)
    air.write_text(texto.rstrip() + "\n\n; CK reacoes 53\n", encoding="utf8", newline="\n")
    cns.write_text(por_remap(estados, novos), encoding="utf8", newline="\n")


if __name__ == "__main__":
    aplicar(Path(__file__).resolve().parents[1] / "chars/ck")
