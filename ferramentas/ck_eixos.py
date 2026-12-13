"""CK: ossos rigidos, apoio no solo e poses do kit HD."""
import math
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from ck_passada import montar_camadas, passada
from agachamento_elenco import acao
from regua_sff import Sprites, acoes
from ligar_pecas import ler_remap, por_remap
import re
import efeitos
import conferir_sff

# Quadril, joelho e tornozelo medidos na guarda HD.
OSSOS = [((133, 193), (120, 249), (89, 320)),
         ((170, 193), (208, 252), (212, 320))]
EIXO = (300, 420)
TAMANHO = (600, 520)


def girar(img, origem, fim, graus):
    m = cv2.getRotationMatrix2D(tuple(origem), graus, 1)
    m[:, 2] += np.subtract(fim, origem)
    return Image.fromarray(cv2.warpAffine(img, m, TAMANHO, flags=cv2.INTER_NEAREST))


def ang(v):
    return math.degrees(math.atan2(v[1], v[0]))


class Base:
    def __init__(self):
        camadas = montar_camadas()
        self.tronco = np.array(camadas['tronco_guarda'])
        self.partes = []
        y, x = np.indices((370, 340))
        for lado, (_, (jx, jy), (ax, ay)) in zip(('tras','frente'), OSSOS):
            arte = np.array(camadas['quadril_perna_'+lado])
            sapato = np.array(camadas['tenis_'+lado])
            junta = (x-jx)**2+(y-jy)**2 <= 16**2
            coxa = np.where(((y <= jy) | junta | ((y<=257) & (x<158)))[...,None], arte, 0)
            canela = np.where(((y > jy) | junta)[...,None], arte, 0)
            # Sobrepor a boca do tenis ao tornozelo sem esticar a canela.
            if lado == 'tras':
                canela[y < 252 + (x-120)*0.14] = 0
            else:
                canela[y < 245 - (x-208)*0.42] = 0
            canela[319:325] = sapato[319:325]
            sapato[313:319] = arte[313:319]
            self.partes.append((coxa,canela,sapato))
        bermuda = Image.alpha_composite(camadas['quadril_perna_tras'],camadas['quadril_perna_frente'])
        self.cinto = np.array(bermuda)
        self.cinto[(y>208) & ((x<127) | (x>182) | (y>221))] = 0

    def pose(self, pes, abaixar=0, inclinar=0, deslocar=0):
        mov = np.array([150+deslocar,68+abaixar],float)
        out = Image.new('RGBA',TAMANHO)
        for i, (dx,dy) in enumerate(pes):
            q,j,a = np.array(OSSOS[i],float)
            alvo = a + [150+dx,68+dy]
            c, s = j-q, a-j
            raiz = q+mov
            v = alvo-raiz
            d = np.linalg.norm(v)
            # Quando o alcance acaba, baixar o quadril sob a camisa.
            alcance = np.linalg.norm(c)+np.linalg.norm(s)-0.15
            if d > alcance:
                raiz[1] = alvo[1]-math.sqrt(alcance**2-v[0]**2)
                v = alvo-raiz
                d = np.linalg.norm(v)
            proj = (c@c-s@s+d*d)/(2*d)
            h = math.sqrt(max(0,c@c-proj**2))
            k = raiz + (v*proj + np.array([v[1],-v[0]])*h)/d
            assert abs(np.linalg.norm(alvo-k)-np.linalg.norm(s)) < 0.01
            coxa, canela, tenis = self.partes[i]
            out.alpha_composite(girar(canela,j,k,ang(s)-ang(alvo-k)))
            out.alpha_composite(girar(coxa,q,raiz,ang(c)-ang(k-raiz)))
            out.alpha_composite(girar(tenis,a,alvo,0))
        out.alpha_composite(Image.fromarray(self.cinto),tuple(mov.astype(int)))
        cintura = np.array([150.,179.])
        out.alpha_composite(girar(self.tronco,cintura,cintura+mov+[0,3+abs(inclinar)*.42],-inclinar))
        return out

    def andar(self,t,v):
        pes = passada(t,v)
        return self.pose(pes,round(max(abs(x+v) for x,y in pes)*.32),0,-round(v))

    def correr(self,i):
        # O apoio muda de lado na metade do ciclo.
        fases = [
            (((-15,-12),(25,0)),12),
            (((-29,-31),(-2,0)),6),
            (((-10,-22),(-28,-6)),5),
            (((24,0),(-32,-23)),12),
            (((0,0),(-13,-33)),8),
            (((-11,-4),(12,-16)),6)]
        pes, altura = fases[i]
        return self.pose(pes,altura,14)

GRUPO = 7920


def aplicar(pasta):
    air, cns, sff = (pasta / f'ck.{ext}' for ext in ('air','cns','sff'))
    texto, estados = (p.read_text('utf8') for p in (air,cns))
    remap = ler_remap(estados)
    sp = Sprites(sff)
    dados = acoes(air)
    pal, nos, _ = conferir_sff.ler(sff)
    png, rle, novos = [], [], {}
    for no in nos:
        if no['g'] == GRUPO:
            continue
        item = tuple(no[k] for k in ('g','i','w','h','x','y','px'))
        if no.get('png'):
            png.append(item)
        else:
            rle.append((*item, no['pi']))

    def sprite(n, i):
        pixels,x,y = sp.rgba(*dados[n][i][:2])
        im = Image.new('RGBA',TAMANHO)
        im.alpha_composite(Image.fromarray(pixels),(300-x,420-y))
        return im

    def instalar(n, poses):
        nonlocal texto
        bloco = acao(texto,n)
        linhas = list(re.finditer(r'^(\d+),(\d+),',bloco[0],re.M))
        assert len(linhas) >= len(poses) > 0
        s = bloco[0]
        for i in reversed(range(len(poses))):
            im = poses[i]
            l = linhas[i]
            chave = GRUPO, n*100+i if n < 500 else 20000+100*extras.index(n)+i
            origem = tuple(map(int,l.groups()))
            if origem in remap:
                novos[chave] = remap[origem]
            x,y,r,b = im.getbbox()
            assert 0 < x < r < im.width and 0 < y < b < im.height
            arte = im.crop((x,y,r,b))
            png.append((*chave,*arte.size,300-x,420-y,efeitos.blob_png(arte)))
            s = s[:l.start()] + f'{chave[0]},{chave[1]},' + s[l.end():]
        texto = texto[:bloco.start()] + s + texto[bloco.end():]

    extras = (700,1701,5000,5010,5020,5030,5040,5120)
    base = Base()
    for n, direcao in [(20,'fwd'),(21,'back')]:
        def valor(k):
            return float(re.search(rf'^{re.escape(k)} = ([-.0-9]+)',estados,re.M)[1])
        v = valor('walk.'+direcao)/valor('xscale')
        ciclo = [base.andar(t,v) for t in range(10)]
        instalar(n,ciclo*4)
    instalar(100,[base.correr(i) for i in range(6)])

    def virar(im, angulo, solo=False):
        x,y,r,b = im.getbbox()
        meio = ((x+r)/2,(y+b)/2)
        foto = girar(np.array(im),meio,(300,260),angulo)
        if not solo:
            return foto
        out = Image.new('RGBA',TAMANHO)
        out.alpha_composite(foto,(0,421-foto.getbbox()[3]))
        return out

    neutro = ((0,0),(0,0))
    def peso(ang,dy=4):
        return base.pose(neutro,dy,ang)
    baixa = sprite(11,0)
    tuck = sprite(41,3)
    fechado = sprite(132,1)
    instalar(700,[peso(4),peso(9,18),baixa]+
             [virar(fechado,-24*i,True) for i in range(1,15)]+[baixa,peso(10,18),peso(4)])
    instalar(1701,[peso(1),peso(-8,13),baixa,peso(-10,16),peso(3,7),peso(6,4)] +
             [sprite(200,i) for i in (2,3,4,5)] + [peso(0)])
    for n in (5000,5010):
        instalar(n,[peso(a) for a in (-7,-15,-18,-10,-5,0)])
    instalar(5020,[baixa,sprite(131,0),sprite(131,1),sprite(131,0),baixa])
    instalar(5030,[virar(tuck,a) for a in (9,19,32)])
    instalar(5040,[virar(tuck,a) for a in (48,71)])
    instalar(5120,[sprite(5100,0),sprite(5100,1),virar(tuck,65,True),
                   virar(tuck,34,True),virar(tuck,12,True),baixa,baixa,
                   peso(8,23),peso(4,12),peso(0)])
    efeitos.gravar(sff,pal,rle,png)
    air.write_text(texto,'utf8',newline='\n')
    cns.write_text(por_remap(estados,novos),'utf8',newline='\n')


if __name__ == '__main__':
    aplicar(Path(__file__).resolve().parents[1]/'chars/ck')
