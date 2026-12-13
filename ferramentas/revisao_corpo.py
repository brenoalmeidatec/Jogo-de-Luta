"""Revisao do corpo a partir dos quadros usados no motor, com a paleta de cada no."""
import io
import re
import struct
from pathlib import Path

import numpy as np
from PIL import Image

from ligar_pecas import ler_remap, por_remap
from regua_sff import acoes
from conferir_sff import unrle8

NO = struct.Struct('<HHHHhhHBBIIHH')
NOMES = ('ck','gutto','raiclaven','pengaro','gbzin','hazaki')


class Arquivo:
    def __init__(self, pasta):
        self.base = pasta / pasta.name
        self.nome = pasta.name
        self.air = self.base.with_suffix('.air').read_text('utf8')
        self.cns = self.base.with_suffix('.cns').read_text('utf8')
        self.remap = ler_remap(self.cns)
        self.acoes = acoes(self.base.with_suffix('.air'))
        self.dados = self.base.with_suffix('.sff').read_bytes()
        self.cab = struct.unpack_from('<8I', self.dados, 36)
        s,n,p,npal,l,_,t,_ = self.cab
        self.pal = []
        for i in range(npal):
            _,_,_,link,off,tam = struct.unpack_from('<HHHHII',self.dados,p+16*i)
            self.pal.append(np.frombuffer(self.dados,np.uint8,tam,l+off).reshape(-1,4) if tam else self.pal[link])
        self.nos = [NO.unpack_from(self.dados,s+i*28) for i in range(n)]
        self.chaves = {no[:2]:i for i,no in reversed(list(enumerate(self.nos)))}
        self.cache = {}

    def ler(self, k):
        if k not in self.cache:
            no = self.nos[self.chaves[k]]
            x,y,pi = no[4],no[5],no[11]
            while not no[10]:
                no = self.nos[no[6]]
            _,_,w,h,_,_,_,fmt,_,off,tam,_,fl = no
            ini = self.cab[6 if fl else 4]+off
            blob = self.dados[ini+4:ini+tam]
            if fmt == 2:
                idx = np.frombuffer(unrle8(blob,w*h),np.uint8).reshape(h,w)
                rgba = self.pal[pi][idx]
                rgba[:,:,3] = np.where(idx,255,0)
                im = Image.fromarray(rgba)
            else:
                im = Image.open(io.BytesIO(blob)).convert('RGBA')
            self.cache[k] = im,x,y
        return self.cache[k]

    def chave(self, n, i, forma):
        k = self.acoes[n][i][:2]
        return self.remap.get(k,k) if forma else k

    def foto(self,n,i,f):
        return self.ler(self.chave(n,i,f))



    def costuras(self, chaves):
        """Repor so transparencia involuntaria. Nunca pintar sobre pixel opaco."""
        from regua_sff import rachaduras, _tapar
        from gerar_pengaro import rle8
        from efeitos import blob_png
        import cv2
        cab = bytearray(self.dados)
        s,_,_,_,l,_,t,_ = self.cab
        blocos = [bytearray(),bytearray()]
        feitos = set()
        for k in sorted(chaves):
            if k not in self.chaves:
                raise ValueError((self.nome,k))
            j = self.chaves[k]
            while not self.nos[j][10]:
                j = self.nos[j][6]
            if j in feitos:
                continue
            no = list(self.nos[j])
            _,_,w,h,_,_,_,fmt,_,off,tam,pi,fl = no
            im = np.asarray(self.ler(k)[0])
            m = rachaduras(im)
            if not m.any():
                continue
            if fmt == 2:
                onde = (l,t)[fl]+off
                idx = np.frombuffer(unrle8(self.dados[onde+4:onde+tam],w*h),np.uint8).reshape(h,w).copy()
                assert not idx[m].any()
                # O indice mais proximo no mesmo desenho conserva a paleta nativa.
                _,rot = cv2.distanceTransformWithLabels((idx==0).astype('uint8'),cv2.DIST_L2,5,
                                                        labelType=cv2.DIST_LABEL_PIXEL)
                tabela = np.zeros(rot.max()+1,np.uint8)
                tabela[rot[idx>0]] = idx[idx>0]
                idx[m] = tabela[rot[m]]
                if self.nome == 'pengaro' and 589 <= k[0] <= 604:
                    cores = self.pal[pi][1:,:3].astype(float)
                    idx[m] = 1+np.argmin(np.linalg.norm(cores-[187,76,251],axis=1))
                assert idx[m].all()
                blob = struct.pack('<I',w*h)+rle8(idx.tobytes())
                novo = self.pal[pi][idx].copy()
                novo[:,:,3] = np.where(idx,255,0)
            else:
                novo = _tapar(im,m)
                blob = blob_png(Image.fromarray(novo))
            assert np.array_equal(im[~m],novo[~m])
            self.cache[k] = (Image.fromarray(novo),*self.ler(k)[1:])
            no[9] = self.cab[5+2*fl]+len(blocos[fl])
            no[10] = len(blob)
            NO.pack_into(cab,s+28*j,*no)
            blocos[fl].extend(blob)
            feitos.add(j)
            if len(self.cache)>45:
                self.cache.clear()
        cab[t:t] = blocos[0]
        cab.extend(blocos[1])
        struct.pack_into('<III',cab,56,t-l+len(blocos[0]),t+len(blocos[0]),self.cab[7]+len(blocos[1]))
        self.dados = bytes(cab)
        self.cab = struct.unpack_from('<8I',self.dados,36)
        self.nos = [NO.unpack_from(self.dados,s+i*28) for i in range(self.cab[1])]
        self.cache.clear()
        return len(feitos)

    def gravar(self, novos):
        # Somente acrescenta nos PNG. Nao reindexar a paleta ou recomprimir o
        # restante do elenco. Todos os indices dos links antigos ficam validos.
        from efeitos import blob_png
        s,n,p,npal,l,nl,t,nt = self.cab
        assert s+28*n == l and p+16*npal == s and l+nl == t and t+nt == len(self.dados)
        indices, pixels = bytearray(), bytearray()
        for (g,i),(im,x,y) in novos.items():
            assert (g,i) not in self.chaves
            blob = blob_png(im)
            indices.extend(NO.pack(g,i,*im.size,x,y,0,12,32,nt+len(pixels),len(blob),0,1))
            pixels.extend(blob)
        cab = bytearray(self.dados[:l])
        struct.pack_into('<8I',cab,36,s,n+len(novos),p,npal,l+len(indices),nl,t+len(indices),nt+len(pixels))
        self.base.with_suffix('.sff').write_bytes(cab+indices+self.dados[l:]+pixels)
        self.base.with_suffix('.air').write_text(self.air,'utf8',newline='\n')
        self.base.with_suffix('.cns').write_text(self.cns,'utf8',newline='\n')


def inclinar(arte, graus):
    """So o tronco participa do recuo. As solas e os joelhos sao copiados 1:1."""
    from pengaro_todo import dobrar
    im,x,y = arte
    if not graus:
        return arte
    margem = 84
    pixels = np.pad(np.asarray(im),((margem,margem),(margem,margem),(0,0)))
    topo = dobrar(pixels,graus,faixa=max(38,im.height//5))
    assert np.array_equal(pixels[margem+int(.58*im.height):],topo[margem+int(.58*im.height):])
    resultado = Image.fromarray(topo)
    caixa = resultado.getbbox()
    assert caixa[0]>0 and caixa[1]>0 and caixa[2]<resultado.width and caixa[3]<resultado.height
    return resultado.crop(caixa),x+margem-caixa[0],y+margem-caixa[1]


def girar(arte, graus, solo=False):
    # Queda no ar: rotacao rigida com margem para cabelo, chifres, cauda e pes.
    im,x,y = arte
    rot = im.rotate(graus,expand=True,resample=Image.Resampling.NEAREST)
    cx,cy = rot.width//2,rot.height//2
    caixa = rot.getbbox()
    novo = rot.crop(caixa)
    return novo,cx-caixa[0],novo.height if solo else cy-caixa[1]+y-im.height//2


BAIXOS = (5020,5021,5022,5025,5026,5027)
GRUPO = 7930


def poses(ar,n,f):
    nome = ar.nome
    q = len(ar.acoes[n])
    def fonte(acao, i=0):
        return ar.foto(acao,i,f)
    def fase(acao):
        return fonte(acao,len(ar.acoes[acao])//2)

    if nome == 'ck' and not f:
        return
    if n in BAIXOS and nome in ('gutto','pengaro','raiclaven'):
        # As antigas reacoes baixas eram as mesmas do impacto em pe.
        baixa = fonte(11)
        recuo = -(6+2*(n%5))
        if n >= 5025:
            return [inclinar(baixa,round(recuo*(q-1-i)/q)) for i in range(q)]
        return [inclinar(baixa,round(recuo*(1-.55*i/max(1,q-1)))) for i in range(q)]
    if n == 105 and nome not in ('hazaki','pengaro'):
        # Impulsao, recolhimento, pouso. O motor da a trajetoria.
        return [fonte(40,-1),girar(fase(43),7),fonte(47)]
    if n == 131 and f and nome != 'hazaki':
        return [inclinar(fonte(n,-1),-5),fonte(n,-1)]
    if n == 132:
        return [girar(fonte(n,-1),11),girar(fonte(n,-1),5)]
    if n == 5030 and nome == 'ck':
        return [fonte(5000,1),girar(fonte(5040),-9),fonte(5040)]
    if n == 5030 and nome != 'hazaki':
        # Evitar a pose em pe com pernas estendidas ate o meio da queda.
        return [fonte(n,0),girar(fonte(n,-1),8),girar(fonte(5040),5)]
    if n == 5040:
        impacto = fonte(n,-1)
        return [girar(impacto,14),girar(impacto,32)]
    if n == 700 and nome == 'hazaki' and f:
        # A antiga ligacao fazia o demonio reaparecer de terno e maleta.
        return [fonte(40),fonte(100,1),fonte(100,5),fonte(100,6),fonte(40),fonte(0)]
    if n == 100 and nome in ('gbzin','raiclaven','gutto','ck'):
        # Ciclo inteiro no lugar do primeiro meio passo repetido.
        indices = {'gbzin':(0,1,2,3,4,4,5,6,7,0),'raiclaven':range(8),
                   'gutto':range(8),'ck':(0,5,10,20,25,30)}[nome]
        return [inclinar(fonte(20,i),7 if j%2 else 10) for j,i in enumerate(indices)]


def aplicar(nome, pasta):
    ar = Arquivo(pasta)
    marca = '; revisao das duas formas'
    if marca in ar.air:
        return
    from costuras_elenco import COSTURAS
    reparos = ar.costuras(COSTURAS[nome])
    novos, mapa = {}, {}
    linha = re.compile(r'^(\d+),\s*(\d+),',re.M)
    for n in (100,105,131,132,700,*BAIXOS,5030,5040):
        base, diabo = (poses(ar,n,f) for f in (0,1))
        if not base and not diabo:
            continue
        bloco = re.search(rf'(?ms)^\[Begin Action {n}\].*?(?=^\[Begin Action |\Z)',ar.air)
        trecho = bloco[0]
        linhas = list(linha.finditer(trecho))
        assert len(linhas)==len(ar.acoes[n])==len(diabo)
        for i,m in reversed(list(enumerate(linhas))):
            k = ar.chave(n,i,0)
            if k[0] != 7920:
                k = GRUPO,len(novos)
                novos[k] = base[i] if base else ar.foto(n,i,0)
                trecho = trecho[:m.start()]+f'{k[0]},{k[1]},'+trecho[m.end():]
            alvo = GRUPO+1,len(novos)
            novos[alvo] = diabo[i]
            assert k not in mapa
            mapa[k] = alvo
        ar.air = ar.air[:bloco.start()]+trecho+ar.air[bloco.end():]
    ar.air = ar.air.rstrip()+'\n\n'+marca+'\n'
    ar.cns = por_remap(ar.cns,mapa)
    ar.gravar(novos)
    print(nome,reparos,len(mapa),len(novos),flush=True)


def acabamento(pasta, chaves):
    """Falhas adjacentes aparecem depois de recompor as maiores."""
    from regua_sff import rachaduras
    ar = Arquivo(pasta)
    pendentes = set(chaves)
    originais = {k: np.asarray(ar.ler(k)[0]) for k in pendentes}
    for _ in range(10):
        if not pendentes:
            break
        ar.costuras(pendentes)
        pendentes = {k for k in pendentes if rachaduras(np.asarray(ar.ler(k)[0])).any()}
    assert not pendentes, pendentes
    for k,original in originais.items():
        opaco = original[:,:,3]>0
        assert np.array_equal(original[opaco],np.asarray(ar.ler(k)[0])[opaco])
    ar.base.with_suffix('.sff').write_bytes(ar.dados)


if __name__ == '__main__':
    import sys
    for nome in sys.argv[1:] or NOMES:
        aplicar(nome,Path(__file__).resolve().parents[1]/'chars'/nome)
