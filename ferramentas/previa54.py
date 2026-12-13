"""Comparação reproduzível no IKEMEN Linux. Só modifica a cópia temporária."""
from pathlib import Path
import sys

from PIL import Image, ImageDraw
import filmar_agachamento_gbzin as camera


class Cena:
    def configurar(self, copia, gancho, isolar):
        return 8, gancho.replace("if t > 82", """if t == 1 then
    setPower(1800)
    player(2)
    setLife(math.floor(lifeMax()*0.22))
    setGuardPoints(160)
    setPower(3000)
    player(1)
  end
  if t > 8""").replace(' .. anim()', ' .. anim() .. " " .. guardPoints()')

    def enquadrar(self, captura):
        return captura.convert("RGB")

    def validar(self, estados):
        assert len(estados) == 8

    def teclas(self, tick):
        pass


if __name__ == "__main__":
    nome = sys.argv[1]
    saida = Path("previa")
    saida.mkdir(exist_ok=True)
    for forma in (False,True):
        fotos = []
        for pasta in (Path("antes"),Path(".")):
            camera.__file__ = str((pasta/"ferramentas"/"filmar_agachamento_gbzin.py").resolve())
            quadros,_ = camera.filmar(pasta/"chars",nome,forma,roteiro=Cena())
            fotos.append(quadros[-1])
        w,h = fotos[0].size
        img = Image.new("RGB",(2*w,h+24),"#17172b")
        for i,foto in enumerate(fotos):
            img.paste(foto,(w*i,24))
            ImageDraw.Draw(img).text((w*i+10,5),("ANTES","DEPOIS")[i],fill="white")
        img.save(saida/f"{nome}-{int(forma)}.png")
