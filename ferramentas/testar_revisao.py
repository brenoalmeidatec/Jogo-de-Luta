"""Confere tempos, caixas, remapeamento e fases das auras depois da revisao."""
import re
import sys
from pathlib import Path

from revisao_corpo import Arquivo, NOMES, BAIXOS, GRUPO


def testar(antes, depois):
    a,b = Arquivo(antes),Arquivo(depois)
    def mecanica(air):
        cab = None
        for linha in air.splitlines():
            if linha.startswith('[Begin Action '):
                cab = int(linha.split()[2].split(']')[0])
            if cab is not None and cab<18000 and linha.strip() and not linha.startswith(';'):
                yield re.sub(r'^\d+,\s*\d+,','',linha)
    assert list(mecanica(a.air)) == list(mecanica(b.air))
    assert a.cns[a.cns.index('[Statedef '):] == b.cns[b.cns.index('[Statedef '):]
    total = 0
    for n in (100,105,131,132,700,*BAIXOS,5030,5040):
        if b.chave(n,0,1)[0] != GRUPO+1:
            continue
        for i in range(len(b.acoes[n])):
            for f in (0,1):
                im,x,y = b.foto(n,i,f)
                assert im.getbbox() and im.height >= 80
                if n in BAIXOS:
                    src = b.foto(11,0,f)[0]
                    assert im.height < 1.15*src.height
                total += 1
        for base in (30000,40000):
            if n+base in b.acoes:
                assert len(b.acoes[n+base])==6*len(b.acoes[n])
                assert all(e[:2] in b.chaves for e in b.acoes[n+base])
    print(b.nome,total,flush=True)


if __name__ == '__main__':
    for nome in sys.argv[3:] or NOMES:
        testar(Path(sys.argv[1])/nome,Path(sys.argv[2])/nome)
