"""Regenera as duas camadas da aura por elemento, sem mudar os tempos de combate."""
import re

import numpy as np
import aura_silhueta as aura
from revisao_corpo import Arquivo, GRUPO, BAIXOS


def aplicar(pasta):
    ar = Arquivo(pasta)
    if '; aura sincronizada 12' in ar.air:
        return
    cores = sorted(c for _,c in ar.foto(40100,0,0)[0].getcolors() if c[3])
    tons = [c[:3] for c in sorted(cores,key=lambda c:c[3])]
    assert len(tons)==4
    des = aura.Desenhista(tons)
    novos, cache = {}, {}
    indices = {g:1+max(i for grupo,i in ar.chaves if grupo==g)
               for g in (aura.GRUPO_PELE,aura.GRUPO_CHAMA)}

    def fases(foto,grupo):
        im,x,y = foto
        alfa = np.asarray(im)[:,:,3]>0
        chave = (grupo,x,y,alfa.shape,alfa.tobytes())
        if chave not in cache:
            ctx = des.preparar(alfa,(x,y))
            pele = grupo == aura.GRUPO_PELE
            ids = []
            for f in range(aura.FASES_PELE if pele else aura.QUADROS):
                px = des.pele(ctx,(),f) if pele else des.chama(ctx,f)
                k = grupo,indices[grupo]
                novos[k] = aura._corta(px,ctx['eixo'])
                indices[grupo] += 1
                ids.append(k)
            cache[chave] = ids
        return cache[chave]

    for n in (100,105,131,132,700,*BAIXOS,5030,5040):
        if n+30000 not in ar.acoes:
            continue
        if not (ar.chave(n,0,1)[0]==GRUPO+1 or
                len(ar.acoes[n])*aura.QUADROS != len(ar.acoes[n+30000])):
            continue
        for base,grupo in ((30000,aura.GRUPO_PELE),(40000,aura.GRUPO_CHAMA)):
            linhas = []
            for i,(_,_,x,y,_) in enumerate(ar.acoes[n]):
                ids = fases(ar.foto(n,i,1),grupo)
                for j in range(aura.QUADROS):
                    g,k = ids[j%len(ids)]
                    linhas.append(f'{g},{k}, {round(x/aura.FATOR)},{round(y/aura.FATOR)}, 1')
            regra = rf'(?m)(^\[Begin Action {base+n}\]\n)(?:^-?\d+,.*\n)+'
            ar.air, trocas = re.subn(regra,lambda m:m[1]+'\n'.join(linhas)+'\n',ar.air)
            assert trocas == 1, (ar.nome,n,base)
    ar.air = ar.air.rstrip()+'\n\n; aura sincronizada 12\n'
    ar.gravar(novos)
    from costuras_elenco import ACABAMENTO
    from revisao_corpo import acabamento
    acabamento(pasta, ACABAMENTO[ar.nome])
    print(ar.nome,len(novos),flush=True)
