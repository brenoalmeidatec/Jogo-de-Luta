"""Integração #53/54 no IKEMEN Linux. Não requer instalações no computador do jogador."""
from pathlib import Path

from PIL import Image, ImageDraw
import filmar_agachamento_gbzin as camera
from previa54 import Cena
from testar_pengaro import injetar, INI_LINUX


class Entrada(Cena):
    def __init__(self, chefe):
        self.chefe = chefe

    def configurar(self, copia, gancho, isolar):
        # Quick match ignora a seleção. Entregar os mesmos maps usados pelo módulo.
        preparar = 'setAILevel(8); mapSet("chefe_final",1)' if self.chefe else 'mapSet("breu_secreto",1)'
        gancho = gancho.replace('local t = 0','local t = 0\nlocal entrou = 0; local n = 0')
        gancho = gancho.replace('if roundState() ~= 2 then return end', '''
  player(1)
  if roundState() < 2 then
    '''+preparar+'''
    n = n + 1
    if n % 60 == 1 then print("INTRO",n,stateNo(),anim(),time(),var(20),var(58)) end
    if stateNo() == 2000 then entrou = 1 end
    return
  end''')
        gancho = gancho.replace(' .. anim()', ' .. anim() .. " " .. entrou .. " " .. var(20)')
        return 5, gancho

    def validar(self, estados):
        print("Entrada",self.chefe,estados,flush=True)
        assert estados[0][2] == int(self.chefe) and estados[0][3] > 0, estados


class Defesa(Cena):
    def configurar(self,copia,gancho,isolar):
        for nome in ('ck','hazaki'):
            injetar(copia/'chars'/nome/f'{nome}.cmd',nome=='hazaki')
        gancho = gancho.replace('if t > 82', '''if t == 1 then
    mapSet("t_pos",1); mapSet("t_posx",975)
    player(2); mapSet("t_pos",1); mapSet("t_posx",1025)
    player(1)
  elseif t == 3 then
    mapSet("t_pos",0)
    player(2); mapSet("t_pos",0); mapSet("t_defende",1); mapSet("t_holdback",1)
    setGuardPoints(1); player(1)
  elseif t == 5 then
    changeState(200)
  end
  player(2)
  if t > 55''').replace(' .. anim()', ' .. anim() .. " " .. guardPoints()')
        return 55,gancho

    def validar(self,estados):
        print('Estados de guarda',sorted(set(estados)),flush=True)
        assert any(150 <= e[0] <= 155 for e in estados)


if __name__ == '__main__':
    raiz = Path('previa')
    raiz.mkdir(exist_ok=True)
    original = camera.__file__
    filmes = []
    for pasta in [Path('antes'),Path('.')]:
        camera.__file__ = str((pasta/'ferramentas'/'filmar_agachamento_gbzin.py').resolve())
        INI_LINUX['GuardBreak'] = '0' if pasta.name == 'antes' else '1'
        frames,estados = camera.filmar(pasta/'chars','ck',False,roteiro=Defesa())
        filmes.append(frames)
    assert any(e[0]==6565400 for e in estados)
    gif = []
    for a,b in zip(*filmes):
        f = Image.new('RGB',(1280,384),'#17172b')
        for j,img in enumerate((a,b)):
            ImageDraw.Draw(f).text((j*640+10,4),('ANTES','DEPOIS')[j],fill='white')
            f.paste(img.resize((640,360),Image.Resampling.LANCZOS),(640*j,24))
        gif.append(f)
    gif[0].save(raiz/'guarda.gif',save_all=True,append_images=gif[1:],duration=50,loop=0)
    camera.__file__ = original
    amostras = []
    for chefe in (False,True):
        frames,_ = camera.filmar(Path('chars'),'pengaro',False,roteiro=Entrada(chefe))
        frames[-1].save(raiz/('chefe.png' if chefe else 'secreto.png'))
        # A área após o nome só deve conter letras claras no chefe.
        placa = frames[-1].crop((266,48,360,67))
        amostras.append(sum(1 for r,g,b in placa.getdata() if min(r,g,b)>180))
    print('Pixels claros na marca do chefe',amostras)
    assert amostras[0] == 0 and amostras[1] > 30
