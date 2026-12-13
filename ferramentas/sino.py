"""Importa o pacote aprovado de Sino do Juízo. Uso: python ferramentas/sino.py caminho.zip"""
import json
from pathlib import Path
import subprocess
import sys
from zipfile import ZipFile

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SR = 44100


def fonte(zipfile, nome, segundos):
    data = subprocess.check_output(
        ['ffmpeg', '-v', 'error', '-i', 'pipe:0', '-ar', str(SR), '-ac', '2', '-f', 'f32le', '-'],
        input=zipfile.read(nome + '.wav'))
    x = np.frombuffer(data, '<f4').reshape(-1, 2)
    if len(x) != round(segundos * SR):
        raise ValueError(nome)
    return x


def emendar(a, b):
    # A cauda do compasso que precede b substitui os últimos 20 ms de a.
    z = a.copy()
    t = np.linspace(0, np.pi / 2, SR // 50)[:, None]
    z[-len(t):] = a[-len(t):] * np.cos(t) + b[-len(t):] * np.sin(t)
    return z


def importar(pacote):
    with ZipFile(pacote) as z:
        entrada = fonte(z, '01-Entrada', 4)
        a = fonte(z, '02-Combate-A', 16)
        b = fonte(z, '03-Combate-B', 16)
        critica = fonte(z, '04-Vida-critica', 16)
        boss = fonte(z, '05-Despertar', 16)
        v = fonte(z, '06-Vitoria', 7.5)
    # Remover seis tempos no meio, mantendo a resolução e sua reverberação.
    vitoria = np.concatenate([emendar(v[:2*SR], v[3*SR:5*SR]), v[5*SR:]])
    # Suavizar o ataque do sino e deslocar a volta para depois do ataque.
    # A extensão preserva o primeiro tempo e a duração exata de cada ciclo.
    a = a.copy()
    a[:SR//5] *= np.linspace(.58, 1, SR//5)[:, None]
    margem = SR // 5
    combate = np.concatenate([emendar(entrada, a), emendar(a, b), emendar(b, a), a[:margem]])
    margem_critica = 3 * SR // 10
    critica = np.concatenate([critica, critica[:margem_critica]])
    manifesto = ROOT / 'musicas/loops.json'
    loops = json.loads(manifesto.read_text('utf8'))
    pasta = 'motif/nazafight/musicas/'
    for chave, arquivo, audio, inicio in [
        ('boss_gbzin_grao_pastor', 'chars/gbzin/despertar.ogg', boss, 0),
        ('sino_combate', pasta+'sino_combate.ogg', combate, 4*SR+margem),
        ('sino_critica', pasta+'sino_critica.ogg', critica, margem_critica),
        (None, pasta+'sino_vitoria.ogg', vitoria, 0),
    ]:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR),
                        '-ac', '2', '-i', '-', '-c:a', 'libvorbis', '-q:a', '6', str(ROOT/arquivo)],
                       input=audio.astype('<f4').tobytes(), check=True)
        if chave:
            loops[chave] = dict(arquivo=arquivo, loopstart=inicio, loopend=len(audio),
                                amostras_por_segundo=SR)
    manifesto.write_text(json.dumps(loops, indent=1, ensure_ascii=False)+'\n', 'utf8', newline='\n')


if __name__ == '__main__':
    importar(sys.argv[1])
