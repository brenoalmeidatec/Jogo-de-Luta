"""Compara no IKEMEN isolado as duas formas de cada personagem."""
from pathlib import Path
import sys

from PIL import Image, ImageDraw
from filmar_ritmo_ck import Roteiro, filmar


class Revisao(Roteiro):
    def __init__(self,nome,forma):
        super().__init__(nome)
        self.cenas = []
        if nome in ('ck','gutto','raiclaven','gbzin'):
            self.cenas += [(100,28,'Corrida'),(105,18,'Recuo')]
        if nome in ('gutto','raiclaven','pengaro'):
            self.cenas += [(5020,19,'Impacto baixo')]
        if nome == 'hazaki':
            self.cenas += [(700,26,'Esquiva')]
        self.cenas += [(132,13,'Guarda no ar'),(5030,14,'Impacto'),(5040,12,'Queda')]
        self.forma = forma

    def configurar(self,copia,gancho,isolar):
        total, texto = super().configurar(copia,gancho,isolar)
        cmd = copia/f"chars/{self.nome}/{self.nome}.cns"
        trecho = """[Statedef -2]

[State -2, Oculta barras na previa]
type = AssertSpecial
trigger1 = 1
flag = nobardisplay
ignorehitpause = 1
"""
        cmd.write_text(cmd.read_text('utf8').replace('[Statedef -2]',trecho,1),'utf8')
        return total,texto.replace(' .. anim());',' .. anim() .. " " .. var(20));')

    def validar(self,estados):
        super().validar(estados)
        assert all((e[2]>0)==self.forma for e in estados[54:]), 'forma incorreta'

    @staticmethod
    def enquadrar(captura):
        # Incluir chifres, cabelo e aura do Raiclaven.
        w,h = captura.size
        lado = min(w,h)
        x = max(0,min(w-lado, int(.31*w)-lado//2))
        return captura.crop((x,h-lado,x+lado,h)).resize((320,320),Image.Resampling.NEAREST)


def comparar(antes,depois,destino,nome,forma):
    roteiro = Revisao(nome,forma)
    a,_ = filmar(antes,nome,forma,roteiro=roteiro)
    b,_ = filmar(depois,nome,forma,roteiro=roteiro)
    frames = []
    for t,(_,dur,titulo) in zip(roteiro.inicios,roteiro.cenas):
        for i in range(t,t+dur+4):
            img = Image.new('RGB',(644,348),'#171c29')
            d = ImageDraw.Draw(img)
            for x,filme,label in [(0,a,'ANTES'),(324,b,'AGORA')]:
                img.paste(filme[i],(x,28))
                d.text((x+10,7),label+'     '+titulo,fill='white')
            frames.append(img)
    arquivo = destino / ('endiabrado.gif' if forma else 'normal.gif')
    frames[0].save(arquivo,save_all=True,append_images=frames[1:],duration=40,loop=0)


if __name__ == '__main__':
    antes,depois,destino = map(Path,sys.argv[1:4])
    nome = sys.argv[4]
    destino.mkdir(parents=True,exist_ok=True)
    for forma in (True,False):
        if nome != 'ck' or forma:
            comparar(antes,depois,destino,nome,forma)
