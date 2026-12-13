"""Verifica o SFF final, inclusive as acoes de movimento abaixo de 200."""
from pathlib import Path
import re

import cv2
import numpy as np

from regua_sff import Sprites, acoes, rachaduras


def conferir(pasta):
    sp = Sprites(pasta / 'ck.sff')
    air = acoes(pasta / 'ck.air')
    cns = (pasta / 'ck.cns').read_text('utf8')

    def valor(k):
        return float(re.search(rf'^{re.escape(k)} = ([-.0-9]+)', cns, re.M)[1])

    total = 0
    for n in (20, 21, 100, 700, 1701, 5000, 5010, 5020, 5030, 5040, 5120):
        alturas, anterior = [], {}
        for i, (g, k, dx, dy, t) in enumerate(air[n]):
            assert g == 7920, (n, i, g, k)
            im, ax, ay = sp.rgba(g, k)
            alturas.append(im.shape[0])
            total += 1
            mask = (im[:, :, 3] > 0).astype('uint8')
            stats = cv2.connectedComponentsWithStats(mask)[2]
            assert sum(stats[1:, 4] > 5) == 1, (n, i, 'parte solta')
            assert not rachaduras(im).any(), (n, i, 'costura aberta')
            if n not in (20, 21):
                continue
            assert t == 1 and im.shape[0] - ay + dy == 1, (n, i, 'chao')
            velocidade = valor('walk.fwd' if n == 20 else 'walk.back') / valor('xscale')
            # Medir a sola no mundo usando o deslocamento real do CNS.
            x = np.flatnonzero(mask[-2]) - ax + dx
            apoio = {lado: pontos.min() + i*velocidade
                     for lado, pontos in enumerate((x[x < 0], x[x >= 0])) if len(pontos)}
            if anterior:
                comuns = apoio.keys() & anterior.keys()
                assert comuns and all(abs(apoio[p]-anterior[p]) <= 1 for p in comuns), (n, i, apoio)
            anterior = apoio
        if n in (20, 21, 100):
            assert max(alturas) / min(alturas) < 1.05, (n, alturas)
    print(f'CK: {total} quadros, apoio e continuidade verificados')


if __name__ == '__main__':
    conferir(Path(__file__).resolve().parents[1] / 'chars/ck')
