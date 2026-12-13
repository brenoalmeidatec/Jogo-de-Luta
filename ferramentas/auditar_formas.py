"""Audita cada elemento de corpo e identifica as duas formas pelo preset real."""
import json
import sys
from pathlib import Path

import numpy as np
from revisao_corpo import Arquivo, NOMES
from regua_sff import rachaduras, soltos


def auditar(pasta, destino):
    ar = Arquivo(pasta)
    saida = {}
    for f in (0,1):
        vistos, ausentes, lacunas, partes = set(), [], {}, {}
        total = 0
        for n, elementos in ar.acoes.items():
            if not (0 <= n < 8000 or f and 10000 <= n < 18000):
                continue
            if not f and ar.nome == 'hazaki' and 4200 <= n < 4700:
                continue
            for i,e in enumerate(elementos):
                if e[0] < 0 or 8000 <= e[0] < 10000:
                    continue
                k = ar.chave(n,i,f)
                total += 1
                if k not in ar.chaves:
                    ausentes.append([n,i,*k])
                    continue
                if k in vistos:
                    continue
                vistos.add(k)
                im = np.asarray(ar.ler(k)[0])
                if len(im)<90 or max(im.shape)>1100:
                    continue
                buracos = int(rachaduras(im).sum())
                solto = soltos(im[:,:,3]>0)
                if buracos:
                    lacunas[str(k)] = [n,i,buracos]
                if solto:
                    partes[str(k)] = [n,i,len(solto)]
            if len(ar.cache)>120:
                ar.cache.clear()
        saida[str(f)] = dict(elementos=total,sprites=len(vistos),ausentes=ausentes,
                             lacunas=lacunas,partes=partes)
        print(ar.nome,f,total,len(vistos),len(ausentes),len(lacunas),len(partes),flush=True)
    (destino/(ar.nome+'.json')).write_text(json.dumps(saida,indent=2),'utf8')


if __name__ == '__main__':
    destino = Path(sys.argv[1])
    destino.mkdir(exist_ok=True,parents=True)
    for nome in sys.argv[2:] or NOMES:
        auditar(Path('chars')/nome,destino)
