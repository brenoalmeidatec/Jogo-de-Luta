"""Arranjo MIDI alternativo da trilha #55. Requer mido, tinysoundfont, numpy, scipy e FFmpeg."""
import argparse
from pathlib import Path
import re
import subprocess
import tempfile

import mido
import numpy as np
from scipy import signal
from tinysoundfont import Synth
import compor_trilha as original

SR = 44100
PPQ = 480
# canal, programa GM (base zero), volume, panorama
PARTES = {
    'baixo': (0, 34, 108, 64),
    'orgao': (1, 19, 77, 50),
    'sino': (2, 14, 84, 44),
    'metal': (3, 61, 83, 72),
    'corda': (4, 48, 68, 79),
    'palheta': (5, 25, 84, 42),
    'coro': (6, 52, 55, 56),
    'trompa': (7, 60, 75, 49),
    'bateria': (9, 0, 106, 64)
}
PELES = {'bumbo':(36,115),'caixa':(38,103),'repique':(50,76),
         'surdo':(41,97),'medio':(45,85),'xeque':(82,61),'aberto':(46,70),'aro':(37,82)}


class Partitura:
    def __init__(self,bpm,compassos,loop):
        self.bpm, self.loop = bpm,loop
        self.n = round(compassos*4*60/bpm*SR)
        self.fim = compassos*4*PPQ
        self.eventos = []
        self.rng = np.random.default_rng(55)

    def escrever(self,voz,midi,beat,dur,vel):
        inicio = max(0,round(beat*PPQ))
        fim = min(self.fim,round((beat+dur)*PPQ))
        if fim<=inicio:
            return
        v = int(np.clip(vel+self.rng.integers(-3,4),1,124))
        c = PARTES[voz][0]
        self.eventos.extend([(inicio,c,midi,v),(fim,c,midi,0)])

    def nota(self,voz,midi,beat,dur,vol,pan=0):
        vel = {'baixo':102,'orgao':72,'sino':76 if vol>.12 else 56,'metal':94 if vol>.2 else 74,
               'corda':71,'palheta':83}[voz]
        if voz=='sino' and self.loop and 48<=beat<64:
            midi -= 12
        self.escrever(voz,midi,beat,dur*.96,vel)
        if voz=='corda' and (not self.loop or beat<32 or beat>=96):
            self.escrever('coro',midi,beat+.025,dur*.91,67)
        if voz=='metal' and midi<72 and dur>.52:
            self.escrever('trompa',midi,beat+.012,dur*.93,83)

    def tambor(self,tipo,beat,ganho,pan=0):
        key,v = PELES[tipo]
        if tipo=='xeque':
            v = 36+ganho*260
        elif tipo=='caixa' and ganho<.4:
            v -= 17
        self.escrever('bateria',key,beat,.17 if tipo=='xeque' else .42,v)

    def prato(self,beat,reverso=False):
        if reverso:
            for i in range(6):
                self.escrever('bateria',38,beat-1+i/6,.12,30+i*10)
        else:
            self.escrever('bateria',49,beat,1.6,83)

    def finalizar(self,destino):
        self.eventos.sort(key=lambda e:(e[0],e[3]))
        self.nome = 'Grao-Pastor' if self.loop else 'Vitoria'
        self.salvar_midi()
        self.renderizar()

    def salvar_midi(self):
        mid = mido.MidiFile(type=1,ticks_per_beat=PPQ)
        maestro = mid.add_track('Nazafights')
        maestro.append(mido.MetaMessage('set_tempo',tempo=mido.bpm2tempo(self.bpm)))
        maestro.append(mido.MetaMessage('end_of_track',time=self.fim))
        for nome,(c,p,v,pan) in PARTES.items():
            tr = mid.add_track(nome)
            tr.append(mido.Message('program_change',program=p,channel=c))
            for ctrl,valor in [(7,v),(10,pan)]:
                tr.append(mido.Message('control_change',control=ctrl,value=valor,channel=c))
            pos = 0
            for tick,ch,key,vel in self.eventos:
                if ch==c:
                    tr.append(mido.Message('note_on' if vel else 'note_off',note=key,velocity=vel,
                                           time=tick-pos,channel=c))
                    pos = tick
        mid.save(OUT/(self.nome+'.mid'))

    def renderizar(self):
        for c,p,v,pan in PARTES.values():
            synth.program_select(c,sfid,0,p,is_drums=c==9)
            synth.control_change(c,7,v)
            synth.control_change(c,10,pan)
        blocos = []
        pos = 0
        for tick,c,key,vel in self.eventos:
            i = round(tick*60*SR/(PPQ*self.bpm))
            if i>pos:
                blocos.append(np.frombuffer(synth.generate_simple(i-pos),np.float32).copy())
            if vel:
                synth.noteon(c,key,vel)
            else:
                synth.noteoff(c,key)
            pos = i
        synth.notes_off()
        blocos.append(np.frombuffer(synth.generate_simple(self.n+SR*4-pos),np.float32).copy())
        x = np.concatenate(blocos).reshape(-1,2)
        rng = np.random.default_rng(55)
        for c in (0,1):
            t = np.arange(SR*2)/SR
            ir = rng.normal(size=len(t))*np.exp(-4.6*t)*(t>.026)
            ir = signal.sosfilt(signal.butter(2,[250,6000],btype='bandpass',fs=SR,output='sos'),ir)
            ir *= .21/np.linalg.norm(ir)
            x[:,c] += signal.fftconvolve(x[:,c],ir)[:len(x)]
        x = signal.sosfilt(signal.butter(2,32,btype='highpass',fs=SR,output='sos'),x,axis=0)
        if self.loop:
            x[:SR*4] += x[self.n:]
            x = np.roll(x[:self.n],round(.36*SR*60/self.bpm),axis=0)
        else:
            x = x[:self.n]
            x[-SR//2:] *= np.linspace(1,0,SR//2)[:,None]
        assert np.isfinite(x).all() and np.max(np.abs(x))>.0001
        x = np.tanh(x*(.36/np.percentile(abs(x),99.5)))
        bruto = x.astype('<f4').tobytes()
        cmd = ['ffmpeg','-hide_banner','-nostats','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-']
        analise = subprocess.run(cmd+['-af','ebur128=peak=true','-f','null','-'],input=bruto,
                                 capture_output=True,check=True).stderr.decode(errors='replace')
        lufs = float(re.findall(r'I:\s+(-?[\d.]+) LUFS',analise)[-1])
        ganho = -14-lufs
        for ext,codec in [('mp3',['libmp3lame','-b:a','256k']),('ogg',['libvorbis','-q:a','6'])]:
            subprocess.run(cmd+['-v','error','-af',f'volume={ganho}dB,alimiter=limit=0.81:level=false:latency=true',
                                '-c:a',*codec,str(OUT/(self.nome+'.'+ext))],input=bruto,check=True)
        print(self.nome,len(self.eventos)//2,'notas',flush=True)


if __name__=='__main__':
    import os
    import leve
    leve.aliviar(os.getpid())
    ap = argparse.ArgumentParser()
    ap.add_argument('sf2',type=Path)
    ap.add_argument('saida',type=Path)
    args = ap.parse_args()
    OUT = args.saida.resolve()
    OUT.mkdir(parents=True,exist_ok=True)
    synth = Synth(gain=-8,samplerate=SR)
    sfid = synth.sfload(str(args.sf2.resolve()))
    for nome,(c,p,_,_) in PARTES.items():
        print(nome,synth.sfpreset_name(sfid,128 if c==9 else 0,p),flush=True)
    original.Estudio = Partitura
    # O gerador original também escreve loops.json. Isolar o manifesto das prévias.
    with tempfile.TemporaryDirectory(dir=OUT) as tmp:
        original.ROOT = Path(tmp)
        (original.ROOT/'musicas').mkdir()
        (original.ROOT/'musicas/loops.json').write_text('{}')
        original.tema()
        original.vitoria()
