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
    def configurar(self, copia, gancho, isolar):
        cmd = copia / "chars/ck/ck.cmd"
        texto = cmd.read_text(encoding="utf8")
        marca = "[Statedef -1]"
        trecho = """
[State -1, Ensaio de poses]
type = ChangeState
trigger1 = map(ensaio) > 0 && StateNo != 29990
value = 29990

"""
        cmd.write_text(texto.replace(marca, marca + "\n" + trecho, 1), encoding="utf8")
        with (copia / "chars/ck/ck.cns").open("a", encoding="utf8") as estados:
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
        for numero, duracao, _ in CENAS:
            self.inicios[numero] = t
            eventos.append(f"[{t}]={numero+1}")
            eventos.append(f"[{t+duracao}]=1")
            t += duracao+7
        codigo = "local eventos = {" + ",".join(eventos) + "}\n"
        codigo += '  mapSet("ensaio", eventos[t] or 0)'
        return t, gancho.replace("if t > 82 then return end", f"if t > {t} then return end\n  " + codigo)

    def teclas(self, tick):
        pass

    def validar(self, estados):
        for numero, t in self.inicios.items():
            assert numero in [e[1] for e in estados[t:t+5]], (numero, estados[t:t+5])


def main():
    antes, depois, destino = map(Path, sys.argv[1:4])
    destino.mkdir(exist_ok=True, parents=True)
    roteiro = Roteiro()
    a, _ = filmar(antes, "ck", False, roteiro=roteiro)
    b, _ = filmar(depois, "ck", False, roteiro=roteiro)
    for nome, cenas in [("golpes", CENAS[:6]), ("reacoes", CENAS[6:])]:
        frames = []
        for numero, duracao, titulo in cenas:
            t = roteiro.inicios[numero]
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
