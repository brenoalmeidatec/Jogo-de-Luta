"""Compara animacoes reais do AIR no IKEMEN remoto, isolando a pose do deslocamento."""
import sys
from pathlib import Path

from PIL import Image, ImageDraw
from filmar_agachamento_gbzin import filmar

CENAS = [
    (200, 18, "Jab"), (215, 32, "Forte de perto"), (210, 37, "Forte de longe"),
    (440, 47, "Rasteira"), (700, 48, "Rolamento"), (21, 25, "Recuo"),
    (100, 30, "Corrida"), (105, 18, "Passo para tras"), (131, 15, "Defesa baixa"),
    (132, 15, "Defesa aerea"), (5030, 14, "Impacto"), (5040, 12, "Queda"),
    (311, 29, "Corrente"), (1701, 35, "Esquiva e gancho"),
]


class Roteiro:
    def __init__(self, nome):
        self.nome = nome
        self.cenas = list(CENAS if nome == "ck" else CENAS[:12])
        if nome == "hazaki":
            self.cenas[1] = (215, 32, "Cotovelo de perto")
            self.cenas.insert(2, (245, 32, "Joelhada de perto"))

    def configurar(self, copia, gancho, isolar):
        cmd = copia / f"chars/{self.nome}/{self.nome}.cmd"
        texto = cmd.read_text(encoding="utf8")
        marca = "[Statedef -1]"
        trecho = """
[State -1, Ensaio de poses]
type = ChangeState
trigger1 = map(ensaio) > 0 && StateNo != 29990
value = 29990

"""
        cmd.write_text(texto.replace(marca, marca + "\n" + trecho, 1), encoding="utf8")
        with (copia / f"chars/{self.nome}/{self.nome}.cns").open("a", encoding="utf8") as estados:
            estados.write("""
[Statedef 29990]
type = S
physics = N
movetype = I
ctrl = 0
velset = 0,0

[State 29990, Pose]
type = ChangeAnim
trigger1 = map(ensaio) > 0
value = map(ensaio) - 1

[State 29990, Recuperou]
type = ChangeAnim
trigger1 = AnimTime = 0 && Anim != 0
value = 0
""")
        self.inicios = {}
        t = 55
        eventos = []
        air = cmd.with_suffix(".air").read_text(encoding="utf8")
        for numero, duracao, _ in self.cenas:
            # Antes dos fortes curtos, o mesmo botao soltava o ataque distante.
            exibido = numero
            if self.nome == "hazaki" and numero in (215, 245) and f"[Begin Action {numero}]" not in air:
                exibido -= 5
            self.inicios[t] = exibido
            eventos.append(f"[{t}]={exibido+1}")
            eventos.append(f"[{t+duracao}]=1")
            t += duracao+7
        codigo = "local eventos = {" + ",".join(eventos) + "}\n"
        codigo += '  mapSet("ensaio", eventos[t] or 0)'
        return t, gancho.replace("if t > 82 then return end", f"if t > {t} then return end\n  " + codigo)

    def teclas(self, tick):
        pass

    def validar(self, estados):
        for t, numero in self.inicios.items():
            assert numero in [e[1] for e in estados[t:t+5]], (numero, estados[t:t+5])


def main():
    antes, depois, destino = map(Path, sys.argv[1:4])
    destino.mkdir(exist_ok=True, parents=True)
    lutador = sys.argv[4] if len(sys.argv) > 4 else "ck"
    roteiro = Roteiro(lutador)
    a, _ = filmar(antes, lutador, False, roteiro=roteiro)
    b, _ = filmar(depois, lutador, False, roteiro=roteiro)
    corte = 7 if lutador == "hazaki" else 6
    inicio = dict(zip([n for n, _, _ in roteiro.cenas], roteiro.inicios))
    for nome, cenas in [("golpes", roteiro.cenas[:corte]), ("reacoes", roteiro.cenas[corte:])]:
        frames = []
        for numero, duracao, titulo in cenas:
            t = inicio[numero]
            for i in range(t, t+duracao+5, 2):
                img = Image.new("RGB", (644, 312), "#171c29")
                draw = ImageDraw.Draw(img)
                for x, filme, label in [(0, a, "ANTES"), (324, b, "AGORA")]:
                    img.paste(filme[i].crop((12, 0, 332, 284)), (x, 28))
                    draw.text((x+12, 7), label + "     " + titulo, fill="white")
                frames.append(img)
        frames[0].save(destino / f"{nome}.gif", save_all=True, append_images=frames[1:],
                       duration=70, loop=0)


if __name__ == "__main__":
    main()
