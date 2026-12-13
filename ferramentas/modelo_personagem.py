"""Compara cada lutador com o modelo de personagem do Nazafights (estudo do KOF, docs/modelo-de-personagem.md).

Lê só o .air e o .cns de chars/<lutador>/ e não muda nada. Para cada golpe normal mede:
preparo (ticks até a primeira Clsn1), ativo, total, quantos desenhos diferentes e o congelamento (pausetime).
Para o corpo (parado, andar, pulo, reações) conta desenhos e ticks, e diz se o andar para trás é próprio.

    python3 ferramentas/modelo_personagem.py               # os 6
    python3 ferramentas/modelo_personagem.py gutto hazaki  # só esses
    python3 ferramentas/modelo_personagem.py --json SAIDA.json

Cada linha sai com OK ou com o que está fora do modelo. Fora do modelo não é erro de jogo: é o que o plano de
conversão do documento manda olhar.
"""
import json
import os
import re
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LUTADORES = ["ck", "gbzin", "gutto", "hazaki", "pengaro", "raiclaven"]

# Modelo dos golpes (ticks a 60 por segundo, igual ao frame do KOF). (min, max); None = não confere.
# desenhos = desenhos diferentes na ação. Os quadros do meio entram na conta, por isso o teto é 8:
# até 6 poses-chave mais 1 ou 2 de meio na volta.
GOLPES = {
    200: ("soco fraco", dict(preparo=(3, 5), total=(13, 20), desenhos=(3, 8))),
    230: ("chute fraco", dict(preparo=(3, 6), total=(14, 22), desenhos=(3, 8))),
    400: ("agachado soco fraco", dict(preparo=(3, 5), total=(13, 20), desenhos=(3, 8))),
    430: ("agachado chute fraco", dict(preparo=(3, 6), total=(14, 22), desenhos=(3, 8))),
    215: ("soco forte perto", dict(preparo=(3, 5), total=(18, 28), desenhos=(3, 8))),
    245: ("chute forte perto", dict(preparo=(3, 6), total=(20, 30), desenhos=(3, 8))),
    210: ("soco forte longe", dict(preparo=(7, 13), total=(24, 36), desenhos=(4, 8))),
    240: ("chute forte longe", dict(preparo=(7, 12), total=(24, 36), desenhos=(4, 8))),
    410: ("antiaéreo agachado", dict(preparo=(5, 8), total=(26, 36), desenhos=(4, 8))),
    440: ("rasteira", dict(preparo=(9, 12), total=(28, 38), desenhos=(4, 8))),
    600: ("no ar soco fraco", dict(preparo=(3, 7), total=None, desenhos=(2, 5))),
    610: ("no ar soco forte", dict(preparo=(4, 9), total=None, desenhos=(3, 6))),
}

# Corpo: (nome, desenhos mín, ticks (min,max) ou None)
CORPO = {
    0: ("parado", 6, (36, 64)),
    20: ("andar frente", 6, None),
    21: ("andar trás", 6, None),
    100: ("correr", 6, None),
    105: ("passo para trás", 3, None),
    41: ("pulo", 4, None),
    130: ("defesa em pé", 2, None),
    131: ("defesa agachado", 2, None),
    132: ("defesa no ar", 2, None),
    5000: ("apanha alto", 3, None),
    5010: ("apanha baixo", 3, None),
    5020: ("apanha agachado", 3, None),
    5030: ("voando depois do golpe", 2, None),
    5040: ("caindo do ar", 2, None),
    5050: ("caindo", 3, None),
    5100: ("bate no chão", 2, None),
    5120: ("levanta", 4, (20, 32)),
    5300: ("tonto", 4, None),
    700: ("rolamento", 4, (20, 32)),
    181: ("vitória", 6, None),
    195: ("provocação", 4, None),
}


def ler_air(caminho):
    acoes, atual, pend, padrao = {}, None, False, False
    with open(caminho, encoding="latin-1") as f:
        for linha in f:
            s = linha.split(";")[0].strip()
            if not s:
                continue
            m = re.match(r"\[begin action\s+(-?\d+)\]", s, re.I)
            if m:
                atual = int(m.group(1))
                acoes[atual] = []
                pend = padrao = False
                continue
            if atual is None:
                continue
            m = re.match(r"clsn1default\s*:\s*(\d+)", s, re.I)
            if m:
                padrao = int(m.group(1)) > 0
                continue
            m = re.match(r"clsn1\s*:\s*(\d+)", s, re.I)
            if m:
                pend = int(m.group(1)) > 0
                continue
            if re.match(r"(clsn|loopstart|interpolate)", s, re.I):
                continue
            p = [x.strip() for x in s.split(",")]
            if len(p) >= 5 and re.match(r"-?\d+$", p[0]) and re.match(r"-?\d+$", p[4]):
                acoes[atual].append((int(p[0]), int(p[1]), int(p[4]), pend or padrao))
                pend = False
    return acoes


def ler_cns(caminho):
    estados, atual = {}, None
    with open(caminho, encoding="latin-1") as f:
        for linha in f:
            s = linha.split(";")[0].strip()
            m = re.match(r"\[statedef\s+(-?\d+)", s, re.I)
            if m:
                atual = int(m.group(1))
                estados[atual] = {"anim": None, "pausa": None}
                continue
            if atual is None:
                continue
            m = re.match(r"anim\s*=\s*(\d+)$", s, re.I)
            if m and estados[atual]["anim"] is None:
                estados[atual]["anim"] = int(m.group(1))
            m = re.match(r"pausetime\s*=\s*(\d+)", s, re.I)
            if m and estados[atual]["pausa"] is None:
                estados[atual]["pausa"] = int(m.group(1))
    return estados


def medir_golpe(elems):
    t, preparo, ativo = 0, None, 0
    for _, _, d, bate in elems:
        d = max(d, 0)
        if bate and preparo is None:
            preparo = t
        if bate:
            ativo += d
        t += d
    return dict(preparo=preparo, ativo=ativo, total=t, desenhos=len({(g, i) for g, i, _, _ in elems}))


def fora(valor, faixa):
    if faixa is None or valor is None:
        return None
    lo, hi = faixa
    if valor < lo:
        return f"{valor} < {lo}"
    if valor > hi:
        return f"{valor} > {hi}"
    return None


def avaliar(lutador):
    pasta = os.path.join(RAIZ, "chars", lutador)
    air = ler_air(os.path.join(pasta, f"{lutador}.air"))
    cns = ler_cns(os.path.join(pasta, f"{lutador}.cns"))
    golpes, corpo = {}, {}
    for est, (nome, alvo) in GOLPES.items():
        if est not in cns:
            golpes[est] = dict(nome=nome, falta=True, avisos=["não existe"])
            continue
        elems = air.get(cns[est]["anim"] or est)
        if not elems:
            golpes[est] = dict(nome=nome, falta=True, avisos=["sem animação"])
            continue
        m = medir_golpe(elems)
        m["pausa"] = cns[est]["pausa"]
        avisos = []
        for chave, faixa in alvo.items():
            r = fora(m[chave], faixa)
            if r:
                avisos.append(f"{chave} {r}")
        golpes[est] = dict(nome=nome, **m, avisos=avisos)
    for acao, (nome, min_des, faixa) in CORPO.items():
        elems = air.get(acao)
        if not elems:
            corpo[acao] = dict(nome=nome, avisos=["não existe"])
            continue
        des = len({(g, i) for g, i, _, _ in elems})
        tic = sum(max(d, 0) for _, _, d, _ in elems)
        avisos = []
        if des < min_des:
            avisos.append(f"{des} desenhos < {min_des}")
        r = fora(tic, faixa)
        if r:
            avisos.append(f"ticks {r}")
        corpo[acao] = dict(nome=nome, desenhos=des, ticks=tic, avisos=avisos)
    frente = [(g, i) for g, i, _, _ in air.get(20, [])]
    tras = [(g, i) for g, i, _, _ in air.get(21, [])]
    if tras and (tras == frente or tras == frente[::-1]):
        corpo[21]["avisos"].append("é o andar para a frente " + ("igual" if tras == frente else "tocado ao contrário"))
    return dict(golpes=golpes, corpo=corpo)


def imprimir(lutador, r):
    print(f"\n== {lutador} ==")
    print(f"{'golpe':24} prep ativ total des pausa  situação")
    for est, g in r["golpes"].items():
        if g.get("falta"):
            print(f"{est:>4} {g['nome']:19} {'-':>4} {'-':>4} {'-':>5} {'-':>3} {'-':>5}  FALTA ({g['avisos'][0]})")
            continue
        sit = "OK" if not g["avisos"] else "; ".join(g["avisos"])
        print(f"{est:>4} {g['nome']:19} {str(g['preparo']):>4} {g['ativo']:>4} {g['total']:>5} {g['desenhos']:>3} "
              f"{str(g['pausa']):>5}  {sit}")
    print(f"{'corpo':24} des ticks  situação")
    for acao, c in r["corpo"].items():
        sit = "OK" if not c["avisos"] else "; ".join(c["avisos"])
        print(f"{acao:>4} {c['nome']:19} {str(c.get('desenhos', '-')):>3} {str(c.get('ticks', '-')):>5}  {sit}")


def main(args):
    saida = None
    if "--json" in args:
        i = args.index("--json")
        saida = args[i + 1]
        args = args[:i] + args[i + 2:]
    lutadores = args or LUTADORES
    tudo = {}
    for lut in lutadores:
        tudo[lut] = avaliar(lut)
        imprimir(lut, tudo[lut])
    print("\nResumo (itens fora do modelo):")
    for lut, r in tudo.items():
        ng = sum(1 for g in r["golpes"].values() if g["avisos"])
        nc = sum(1 for c in r["corpo"].values() if c["avisos"])
        print(f"  {lut:10} golpes {ng:2} de {len(r['golpes'])}   corpo {nc:2} de {len(r['corpo'])}")
    if saida:
        with open(saida, "w", encoding="utf-8") as f:
            json.dump(tudo, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main(sys.argv[1:])
