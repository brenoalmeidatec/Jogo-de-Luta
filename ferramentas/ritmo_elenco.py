"""Ajusta o ritmo no fim dos geradores. Cada pose continua com suas caixas."""
import re
from pathlib import Path

# Duracao da volta depois do ultimo quadro ativo. Gutto tem mais peso que Raiclaven.
VOLTA = {
    #       200 230 400 430 215 245 210 240 410 440 700
    "gutto":     (11, 12, 11, 12, 17, 19, 20, 20, 20, 22, 30),
    "raiclaven": ( 9, 10,  9, 10, 13, 14, 16, 17, 16, 17, 29),
    "pengaro":   (10, 11, 10, 11, 15, 16, 18, 19, 18, 19, 28),
    "gbzin":     (10, 12, 10, 12, 16, 17, 19, 20, 19, 20, 29),
}
ORDEM = (200, 230, 400, 430, 215, 245, 210, 240, 410, 440, 700)
# Diferenca entre hittime do motor e a volta, medida contra Hazak em vantagem.py.
TRAVA = {200: (6, 5), 230: (6, 5), 400: (6, 5), 430: (6, 5),
         215: (5, 3), 245: (5, 3), 210: (4, 2), 240: (4, 2),
         410: (5, 4), 440: (None, 0)}
HAZAK = {200: (11, 10), 230: (13, 12), 400: (11, 10), 430: (11, 10),
         210: (16, 14), 240: (16, 14), 410: (20, 18), 440: (20, 13), 260: (12, 24)}
LINHA = re.compile(r"^(-?\d+,\s*-?\d+,\s*-?\d+,\s*-?\d+,\s*)(-?\d+)(.*)$", re.M)


def distribuir(quadros, limite, ticks):
    """Conserva as extremidades da fase e amostra o movimento entre elas."""
    n = min(limite, len(quadros), ticks)
    assert n > 0
    partes = []
    for i in range(n):
        pos = round(i * (len(quadros)-1) / max(1, n-1))
        caixas, linha = quadros[pos]
        tempo = round((i+1)*ticks/n) - round(i*ticks/n)
        partes.append(f"{caixas}{linha[1]}{tempo}{linha[3]}\n")
    return "".join(partes)


def ajustar_air(bloco, numero, volta, preparo, nome):
    if "; ritmo 53" in bloco:
        return bloco
    linhas = list(LINHA.finditer(bloco))
    inicio = re.search(r"(?im)^(?:Clsn[12]:|-?\d+,)", bloco).start()
    cab = bloco[:inicio] + "; ritmo 53\n"
    quadros = []
    for linha in linhas:
        caixas = bloco[inicio:linha.start()]
        quadros.append((caixas, linha))
        inicio = linha.end()+1
    if numero == 700 and nome == "raiclaven":
        # Conservar os desenhos consecutivos da nuvem no centro do rolamento.
        indices = [0, 3, 6, 9, *range(12, 31), 32, 34, 36, 37, 38, 39]
        quadros = [quadros[i] for i in indices]
    if numero in (700, 5120):
        return cab + distribuir(quadros, len(quadros), volta) + "\n"
    ativos = [i for i, (c, _) in enumerate(quadros) if "Clsn1:" in c]
    assert ativos and ativos == list(range(ativos[0], ativos[-1]+1)), numero
    antes, depois = quadros[:ativos[0]], quadros[ativos[-1]+1:]
    if preparo is None:
        preparo = sum(int(l[2]) for _, l in antes)
    if volta is None:
        volta = sum(int(l[2]) for _, l in depois)
    contato = "".join(quadros[i][0] + quadros[i][1][0] + "\n" for i in ativos)
    # Recolher logo o membro quando a primeira pose de volta repete o contato.
    if (nome, numero) == ("gbzin", 210):
        # Os dois desenhos centrais da volta sao identicos.
        retorno = (distribuir(depois[:1], 1, 2) + distribuir(depois[1:-1], 2, 9)
                   + distribuir(depois[-1:], 1, volta-11))
    elif (nome, numero) == ("gutto", 245):
        retorno = distribuir(depois[:1], 1, 2) + distribuir(depois[1:], 3, volta-2)
    else:
        retorno = distribuir(depois, 4, volta)
    return cab + distribuir(antes, 2, preparo) + contato + retorno + "\n"


def aplicar(nome, pasta):
    air, cns = (pasta / f"{nome}.{ext}" for ext in ("air", "cns"))
    texto = air.read_text(encoding="utf8")
    estados = cns.read_text(encoding="utf8")
    tempos = dict(zip(ORDEM, VOLTA[nome])) if nome != "hazaki" else {210: None, 240: None, 440: None}
    tempos[5120] = 26
    curtos = {215: 5 if nome == "gutto" else 4, 245: 5}

    def animacao(m):
        numero = int(m[1])
        if numero >= 10000:
            numero -= 10000
        if numero not in tempos:
            return m[0]
        return ajustar_air(m[0], numero, tempos[numero], curtos.get(numero), nome)

    def estado(m):
        n = int(m[1])
        bloco = m[0]
        if nome == "hazaki":
            if n not in HAZAK:
                return bloco
            hit, guarda = HAZAK[n]
        elif n == 260:
            hit = None
            guarda = {"gutto": 38, "raiclaven": 35, "pengaro": 36, "gbzin": 37}[nome]
        elif n in TRAVA:
            a, b = TRAVA[n]
            hit = None if a is None else tempos[n] + a
            guarda = tempos[n] + b
        else:
            return bloco
        if n in curtos:
            bloco = bloco.replace("type = HitDef\ntrigger1 = Time = 7\n",
                                  f"type = HitDef\ntrigger1 = Time = {curtos[n]}\n")
        bloco = re.sub(r"(?m)^guard\.hittime = .*\n", "", bloco)
        if hit is not None:
            bloco = re.sub(r"(?m)^ground\.hittime = .*", f"ground.hittime = {hit}", bloco)
        return re.sub(r"(?m)^ground\.hittime = .*", lambda h: h[0]+f"\nguard.hittime = {guarda}", bloco)

    texto = re.sub(r"(?ms)^\[Begin Action (\d+)\].*?(?=^\[Begin Action |\Z)", animacao, texto)
    estados = re.sub(r"(?ms)^\[Statedef (\d+)\].*?(?=^\[Statedef |\Z)", estado, estados)
    air.write_text(texto, encoding="utf8", newline="\n")
    cns.write_text(estados, encoding="utf8", newline="\n")


if __name__ == "__main__":
    for nome in (*VOLTA, "hazaki"):
        aplicar(nome, Path(__file__).resolve().parents[1] / "chars" / nome)
