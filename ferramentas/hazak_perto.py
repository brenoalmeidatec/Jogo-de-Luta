"""Ataques curtos do Hazak. Usa o cotovelo e o joelho do proprio lutador."""
import re

CURTOS = {
    # Estado distante, botao, preparo, altura, quatro poses e duracoes.
    215: (210, "y", 4, 80, [(1194, 0, 4), (1196, 0, 4), (1197, 0, 5), (1199, 0, 7)]),
    245: (240, "b", 5, 59, [(1129, 0, 5), (48007, 6, 4), (1133, 0, 6), (1134, 0, 7)]),
}


def aplicar(pasta):
    air, cns, cmd = (pasta / f"hazaki.{ext}" for ext in ("air", "cns", "cmd"))
    anim = air.read_text(encoding="utf8")
    estados = cns.read_text(encoding="utf8")
    comandos = cmd.read_text(encoding="utf8")
    for n, (longe, botao, inicio, altura, desenhos) in CURTOS.items():
        if f"[Statedef {n}]" not in estados:
            original = re.search(rf"(?ms)^\[Statedef {longe}\].*?(?=^\[Statedef )", estados)[0]
            novo = original.replace(f" {longe}", f" {n}")
            novo = re.sub(r"(?ms)^\[State \d+, [^\n]*\]\ntype = VelSet\n.*?(?=^\[State )", "", novo)
            novo = re.sub(r"type = HitDef\ntrigger1 = Time = \d+", f"type = HitDef\ntrigger1 = Time = {inicio}", novo)
            novo = re.sub(r"sparkxy = .*", f"sparkxy = -8, -{altura}", novo)
            volta = sum(t for _, _, t in desenhos[2:])
            novo = re.sub(r"ground.hittime = .*", f"ground.hittime = {volta+4}", novo)
            novo = re.sub(r"guard.hittime = .*", f"guard.hittime = {volta+2}", novo)
            estados = estados.replace(original, novo+original, 1)
        if f"[Begin Action {n}]" not in anim:
            quadro = f"\n[Begin Action {n}]\nClsn2Default: 1\n Clsn2[0] = -66, 0, 78, -294\n"
            for i, (g, k, t) in enumerate(desenhos):
                if i == 1:
                    quadro += f"Clsn1: 1\n Clsn1[0] = 18, {-3*altura-24}, 102, {-3*altura+24}\n"
                quadro += f"{g},{k}, 0,0, {t}\n"
            anim += quadro
        if f"\nvalue = {n}\n" not in comandos:
            trecho = f"""[State -1, Forte curto {n}]
type = ChangeState
value = {n}
triggerall = var(20) <= 0
triggerall = command = "{botao}"
triggerall = statetype = S
triggerall = p2bodydist x < 14
trigger1 = ctrl

"""
            alvo = re.search(rf"(?m)^\[State -1, .*\]\ntype = ChangeState\ntriggerall = var\(20\) <= 0\nvalue = {longe}\n", comandos)
            comandos = comandos[:alvo.start()] + trecho + comandos[alvo.start():]
            comandos = comandos.replace(f"trigger1 = stateno = {longe} && movecontact",
                                        f"trigger1 = (stateno = {longe} || stateno = {n}) && movecontact")
            comandos = comandos.replace(f"stateno = {longe} ||", f"stateno = {longe} || stateno = {n} ||", 1)
    for arquivo, texto in [(air, anim), (cns, estados), (cmd, comandos)]:
        arquivo.write_text(texto, encoding="utf8", newline="\n")
