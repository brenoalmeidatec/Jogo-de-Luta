"""Ritmo do CK depois da montagem das pecas. Tempos em ticks de 60 Hz."""
import re

# Indices de desenho na folha montada e duracao de cada pose. Cada quadro
# ativo leva suas proprias caixas. O Ratao tem outra folha e o mesmo contato.
POSES = {
    200: [(0, 2), (2, 2), (3, 2), (4, 3), (6, 3), (8, 3), (9, 3)],
    230: [(0, 3), (1, 2), (2, 2), (3, 3), (5, 3), (7, 4), (9, 4)],
    400: [(0, 2), (2, 2), (3, 2), (4, 3), (6, 3), (8, 3), (9, 3)],
    430: [(0, 3), (1, 2), (2, 2), (3, 3), (5, 3), (6, 4), (7, 4)],
    215: [(0, 2), (2, 2), (3, 2), (4, 3), (6, 3), (10, 5), (14, 6)],
    245: [(0, 3), (2, 2), (3, 2), (4, 3), (6, 3), (11, 6), (16, 6)],
    210: [(0, 3), (2, 4), (3, 2), (4, 2), (5, 2), (8, 4), (13, 7), (17, 7)],
    240: [(0, 4), (3, 5), (4, 2), (5, 2), (6, 2), (9, 5), (14, 7), (19, 7)],
    410: [(0, 3), (1, 4), (2, 2), (3, 2), (4, 2), (5, 2), (10, 8), (17, 10)],
    440: [(0, 5), (3, 5), (4, 2), (5, 2), (6, 2), (9, 5), (16, 7), (22, 7)],
    610: [(0, 3), (1, 2), (3, 2), (4, 15), (5, 2), (6, -1)],
    10215: [(0, 2), (1, 2), (2, 2), (3, 3), (4, 3), (5, 5), (7, 6)],
    10245: [(0, 3), (1, 2), (2, 2), (3, 3), (4, 3), (5, 6), (7, 6)],
    10210: [(0, 4), (1, 3), (2, 2), (3, 4), (4, 4), (5, 7), (7, 7)],
    10240: [(0, 5), (1, 4), (2, 2), (3, 4), (4, 5), (5, 7), (6, 7)],
    10410: [(0, 3), (1, 4), (2, 2), (3, 6), (4, 3), (6, 5), (9, 5), (12, 5)],
    10440: [(0, 5), (1, 5), (2, 2), (3, 4), (4, 3), (5, 5), (6, 6), (7, 5)],
    10430: [(0, 3), (1, 2), (2, 2), (3, 3), (4, 2), (5, 4), (7, 5)],
    700: [(i, 2 if i in (0, 1, 8, 9, 10, 11, 18, 19) else 1) for i in range(20)],
    5120: [(i, 4 if i < 3 else 2) for i in range(10)],
}

# ground.hittime e guard.hittime calibrados contra o Hazak em vantagem.py.
TRAVAS = {
    200: (15, 14), 230: (17, 16), 400: (15, 14), 430: (17, 16),
    215: (19, 17), 245: (20, 18), 210: (22, 20), 240: (23, 21),
    410: (23, 22), 440: (18, 19), 260: (18, 35),
}


def animacao(match):
    numero = int(match[1])
    if numero not in POSES or "; ritmo CK" in match[0]:
        return match[0]
    linhas = match[0].splitlines()
    cabecalho = [linhas[0], "; ritmo CK"]
    quadros = []
    caixas = []
    for linha in linhas[1:]:
        if linha.startswith("Clsn2Default") or linha.startswith(" Clsn2["):
            cabecalho.append(linha)
        elif linha.startswith(("Clsn1:", " Clsn1[")):
            caixas.append(linha)
        elif re.match(r"^\d+,", linha):
            quadros.append((caixas, linha.split(",")))
            caixas = []
        elif linha.strip() and not linha.startswith(";"):
            raise ValueError((numero, linha))
    for indice, tempo in POSES[numero]:
        caixas, dados = quadros[indice]
        dados[4] = f" {tempo}"
        cabecalho.extend(caixas)
        cabecalho.append(",".join(dados))
    return "\n".join(cabecalho) + "\n\n"


def estado(match):
    numero = int(match[1])
    bloco = match[0]
    if numero not in TRAVAS:
        return bloco
    if numero in (215, 245):
        inicio = 4 if numero == 215 else 5
        bloco = bloco.replace("type = HitDef\ntrigger1 = Time = 7\n",
                              f"type = HitDef\ntrigger1 = Time = {inicio}\n")
    acerto, guarda = TRAVAS[numero]
    bloco = re.sub(r"(?m)^guard\.hittime = .*\n", "", bloco)
    return re.sub(r"(?m)^ground\.hittime = .*", f"ground.hittime = {acerto}\nguard.hittime = {guarda}", bloco)


def aplicar(pasta):
    for ext, titulo, ajustar in [("air", "Begin Action", animacao), ("cns", "Statedef", estado)]:
        arquivo = pasta / f"ck.{ext}"
        texto = arquivo.read_text(encoding="utf-8")
        texto = re.sub(rf"(?ms)^\[{titulo} (\d+)\].*?(?=^\[{titulo} |\Z)", ajustar, texto)
        arquivo.write_text(texto, encoding="utf-8", newline="\n")
