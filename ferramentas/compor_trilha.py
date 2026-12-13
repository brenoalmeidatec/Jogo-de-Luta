"""Trilha instrumental da #55. Python, NumPy, SciPy e FFmpeg. Sem samples externos."""
import json
import os
from pathlib import Path
import subprocess
import numpy as np
from scipy import signal

ROOT = Path(__file__).resolve().parents[1]
SR = 44100
TAU = 2*np.pi


def filtro(x, hz, tipo='lowpass'):
    return signal.sosfilt(signal.butter(2, hz, btype=tipo, fs=SR, output='sos'), x)


class Estudio:
    def __init__(self, bpm, compassos, loop):
        self.pulso = 60/bpm
        self.loop = loop
        self.n = round(compassos*4*self.pulso*SR)
        self.mix = np.zeros((self.n, 2), np.float32)
        self.sala = np.zeros(self.n, np.float32)
        self.rng = np.random.default_rng(55033)
        self.cache = {}

    def tocar(self, beat, x, ganho, pan=0, sala=.1):
        i = round(beat*self.pulso*SR)
        if self.loop:
            i %= self.n
        for j in range(2 if self.loop else 1):
            n = min(len(x), self.n-i)
            if n <= 0:
                return
            y = x[:n]*ganho
            self.mix[i:i+n,0] += y*np.sqrt(1-pan)
            self.mix[i:i+n,1] += y*np.sqrt(1+pan)
            self.sala[i:i+n] += y*sala
            x, i = x[n:], 0

    def nota(self, voz, midi, beat, dur, vol, pan=0):
        key = (voz,midi,dur)
        if key not in self.cache:
            f = 440*2**((midi-69)/12)
            seg = dur*self.pulso
            ataque, cauda, sala = {
                'baixo':(.003,.038,.015), 'orgao':(.009,.11,.25),
                'sino':(.002,.94,.43), 'metal':(.023,.12,.22),
                'corda':(.13,.32,.36), 'palheta':(.002,.1,.18)
            }[voz]
            t = np.arange(round((seg+cauda)*SR))/SR
            p = TAU*f*t
            env = np.minimum(1,t/ataque)*np.clip(1-(t-seg)/cauda,0,1)**2
            if voz=='baixo':
                p += .48*(1-np.exp(-t*80))
                x = np.tanh(1.4*np.sin(p)+.48*np.sin(2*p)+.32*np.sin(3*p)*np.exp(-t*12))
                x *= .72+.28*np.exp(-t*12)
            elif voz=='orgao':
                p += .06*np.sin(38*t)
                x = sum(a*np.sin(r*p) for r,a in [(1,.65),(2,.42),(3,.31),(4,.15),(6,.09),(8,.06)])
                x = np.tanh(1.3*x)*(.88+.12*np.sin(32*t))
            elif voz=='sino':
                x = sum(a*np.sin(p*r)*np.exp(-t*k) for r,a,k in
                        [(1,.63,2),(2.01,.29,3),(2.71,.17,5),(4.13,.16,7),(5.42,.08,12)])
            elif voz=='palheta':
                x = np.sin(p+2.8*np.sin(2*p)*np.exp(-t*19))*np.exp(-t*7)
            else:
                metal = voz=='metal'
                p += (.14 if metal else .3)*np.sin(t*34) - (3 if metal else .12)*(1-np.exp(-t*66))
                x = np.zeros_like(t)
                for k in range(1,min(17,int(14500/f))):
                    x += (np.sin(p*k)+np.sin(p*k*1.005+.36*k))*(.41/k**.9)
                if metal:
                    x = np.tanh(1.75*x)*(.65+.35*np.exp(-t*7))
                else:
                    x = filtro(x,2200)
            self.cache[key] = ((x*env).astype(np.float32),sala)
        x,s = self.cache[key]
        self.tocar(beat,x,vol,pan,s)
        if voz=='sino':
            self.tocar(beat+.75,x,vol*.21,-pan,.21)

    def tambor(self, tipo, beat, ganho, pan=0):
        t = np.arange(int(SR*.55))/SR
        r = self.rng.normal(size=len(t))
        if tipo=='bumbo':
            x = np.sin(TAU*(51*t+2.5*(1-np.exp(-55*t))))*np.exp(-10*t)
            x = np.tanh(x*1.6)+.17*r*np.exp(-500*t)
        elif tipo=='caixa':
            x = .52*np.sin(TAU*193*t+1.4*(1-np.exp(-50*t)))*np.exp(-25*t)
            x += .59*filtro(r,[1100,10500],'bandpass')*np.exp(-16*t)
            for d in (.009,.018):
                x += .23*filtro(r,2200,'highpass')*(t>d)*np.exp(-45*(t-d))
        elif tipo in ('xeque','aberto'):
            x = filtro(r,7300,'highpass')*np.exp(-t*(22 if tipo=='aberto' else 74))
        elif tipo=='aro':
            x = (np.sin(t*TAU*448)+.5*np.sin(t*TAU*865)+.2*r)*np.exp(-52*t)
        else:
            f = {'surdo':73,'repique':164,'medio':110}[tipo]
            p = TAU*f*t+1.25*(1-np.exp(-38*t))
            x = (np.sin(p)+.38*np.sin(p*1.59)+.24*r*np.exp(-150*t))*np.exp(-t*12)
        self.tocar(beat,x*np.minimum(t*2200,1),ganho,pan,.035 if tipo=='bumbo' else .16)

    def prato(self, beat, reverso=False):
        t = np.arange(SR)/SR
        x = filtro(self.rng.normal(size=SR),4600,'highpass')*np.exp(-4*t)
        self.tocar(beat-1/self.pulso if reverso else beat,x[::-1] if reverso else x,.12,.24,.28)

    def finalizar(self, destino):
        # Reflexões estéreo. As caudas cruzam a volta do compasso no tema de luta.
        t = np.arange(SR*2)/SR
        for c in (0,1):
            ir = filtro(self.rng.normal(size=len(t)),4600)*np.exp(-4.1*t)*(t>.028)
            ir *= .8/np.linalg.norm(ir)
            y = signal.fftconvolve(self.sala,ir)
            self.mix[:,c] += y[:self.n]
            if self.loop:
                self.mix[:len(y)-self.n,c] += y[self.n:]
            a = self.mix[:,c]
            pre = a[-SR:] if self.loop else np.zeros(SR)
            a[:] = filtro(np.r_[pre,a],32,'highpass')[SR:]
        x = np.tanh(self.mix*.86)
        if self.loop:
            # Corte na sustentação, fora dos ataques do primeiro tempo.
            x = np.roll(x,round(.36*self.pulso*SR),axis=0)
        else:
            x[-SR//3:] *= np.linspace(1,0,SR//3)[:,None]
        destino.parent.mkdir(parents=True,exist_ok=True)
        cmd = ['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-',
               '-af','volume=-4dB' if self.loop else 'volume=-4.6dB','-c:a','libvorbis','-q:a','6',str(destino)]
        subprocess.run(cmd,input=x.astype('<f4').tobytes(),check=True)


# Baixo e vozes de órgão. Ré menor, com o mi bemol da segunda menor no refrão.
ACORDES = {
    'd':(38,[53,57,62,64]), 'b':(34,[53,57,58,62]), 'g':(31,[53,55,58,62]),
    'a':(33,[52,55,57,61]), 'c':(36,[52,55,60,62]), 'f':(41,[53,57,60,65]),
    'e':(39,[51,55,58,63]), 'D':(38,[54,57,62,66])
}
FRASE = [
    [(0,74,.7),(.75,77,.4),(1.5,81,.85),(2.75,79,.4),(3.5,77,.4)],
    [(0,74,1.12),(1.5,72,.42),(2,74,.72),(3,69,.7)],
    [(0,70,.68),(.75,74,.5),(1.5,79,.94),(2.75,77,.42),(3.5,74,.38)],
    [(0,73,1.22),(1.5,69,.35),(2.25,76,.42),(3,73,.85)],
    [(0,74,.72),(.75,77,.38),(1.5,81,.7),(2.5,84,.46),(3.25,81,.55)],
    [(0,79,.93),(1.25,76,.38),(2,72,.44),(2.75,76,.46),(3.5,79,.38)],
    [(0,82,.98),(1.5,79,.7),(2.5,75,.43),(3.25,70,.53)],
    [(0,69,.44),(.75,73,.44),(1.5,76,.44),(2.25,79,.44),(3,81,.69)]
]


def tema():
    s = Estudio(144,40,True)
    for i,ac in enumerate('dbgadcea'*2+'bgdcfgba'+'dbgadcea'*2):
        t = i*4
        sec,k = divmod(i,8)
        raiz, notas = ACORDES[ac]
        vazio = sec==3 and k<4
        virada = k in (3,7)
        if k==0:
            s.prato(t)
        if k==7:
            s.prato(t+4,True)
        for j,m in enumerate(notas):
            pan = (-1)**j*.47
            s.nota('corda',m,t,3.76,.068 if not vazio else .105,pan)
            for u in ([0,2.75] if vazio else [0,.75,1.5,2.75,3.5]):
                s.nota('orgao',m,t+u,.26 if not vazio else 1.14,.079,pan)
        baixo = [(0,0,.57),(.75,12,.24),(1.5,0,.46),(2,7,.39),(2.75,0,.41),(3.5,12,.31)]
        if sec==2:
            baixo = [(0,0,.9),(1,7,.31),(1.5,12,.48),(2.5,0,.62),(3.25,7,.42)]
        for u,n,d in baixo[:2] if vazio else baixo:
            s.nota('baixo',raiz+n,t+u,d,.46)
        if sec==2:
            m = [77,79,81,79,84,82,81,76][k]
            frase = [(0,m,1.42),(1.75,m-2,.38),(2.5,notas[-1]+12,1.2)]
        else:
            frase = FRASE[k]
        for u,m,d in frase:
            if sec in (0,2,3,4):
                s.nota('metal' if sec!=3 else 'orgao',m-12,t+u,d,.235,.04)
            if sec in (0,1,3,4):
                s.nota('sino',m,t+u,d,.19 if sec!=1 else .11,-.23)
            if sec==4:
                s.nota('metal',m,t+u,d,.108,.22)
        if sec in (1,2,4) or (sec==3 and k>=4):
            for j,v in enumerate([0,2,1,3,2,1,0,2]):
                s.nota('palheta',notas[v]+12,t+j*.5+.24,.21,.116,(-1)**j*.48)
        for u in ([0] if vazio else [0,1.5,2,2.75] if i%2==0 else [0,.75,2,3.5]):
            s.tambor('bumbo',t+u,.75)
        for u in ([2] if vazio else [1,3]):
            s.tambor('caixa',t+u,.43,-.06)
        for u in [1,3]:
            s.tambor('surdo',t+u,.29,-.11)
        if not vazio:
            for j in range(16):
                if virada and j>=12:
                    break
                s.tambor('aberto' if j in (6,14) else 'xeque',t+j*.25+(j%2)*.018,
                         [.092,.044,.128,.058][j%4],.32)
            for u in [.75,1.75,2.5,3.25]:
                s.tambor('aro',t+u,.114,-.47)
            for u in [.5,1.25,2.5,3.75]:
                s.tambor('repique',t+u,.135,.36)
        if virada:
            for j,tipo in enumerate(['caixa','repique','medio','surdo']):
                s.tambor(tipo,t+3+j*.25,.31,.5-j*.3)
    destino = ROOT/'chars/gbzin/despertar.ogg'
    s.finalizar(destino)
    arquivo = ROOT/'musicas/loops.json'
    loops = json.loads(arquivo.read_text('utf8'))
    loops['boss_gbzin_grao_pastor'] = dict(arquivo=destino.relative_to(ROOT).as_posix(),
                                         loopstart=0,loopend=s.n,amostras_por_segundo=SR)
    arquivo.write_text(json.dumps(loops,indent=1,ensure_ascii=False)+'\n','utf8',newline='\n')


def vitoria():
    s = Estudio(150,3,False)
    for t,ac,d in [(0,'D',2.3),(2.5,'g',1.35),(4,'b',1.35),(5.5,'c',1.35),(7,'D',2.75)]:
        baixo,notas = ACORDES[ac]
        for j,m in enumerate(notas):
            s.nota('orgao',m,t,d,.123,(-1)**j*.47)
            s.nota('corda',m+12,t,d,.078,(-1)**j*.38)
        s.nota('baixo',baixo,t,d,.4)
        s.tambor('bumbo',t,.72)
    for u,m,d in [(0,74,.59),(.75,78,.45),(1.5,81,.85),(2.5,82,.55),(3.25,79,.5),
                  (4,77,.62),(4.75,74,.54),(5.5,76,.62),(6.25,79,.5),(7,86,2.36)]:
        s.nota('metal',m-12,u,d,.29)
        s.nota('metal',m,u,d,.153,.14)
        s.nota('sino',m,u,d,.19,-.21)
    for j in range(6):
        s.tambor('caixa',j+.5,.255)
        s.tambor('repique',j+.75,.175,.27)
    for j,tipo in enumerate(['caixa','caixa','medio','surdo','caixa']):
        s.tambor(tipo,6+j*.25,.38)
    s.prato(0)
    s.prato(7)
    s.finalizar(ROOT/'motif/nazafight/musicas/vitoria.ogg')


if __name__=='__main__':
    import leve
    leve.aliviar(os.getpid())
    # O arranjo antigo só deve substituir o XL mediante pedido explícito.
    import sys
    if '--tema-antigo' in sys.argv:
        tema()
    vitoria()
