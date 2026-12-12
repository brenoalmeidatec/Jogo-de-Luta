"""Regras comuns aplicadas no fim dos seis geradores, depois do kit e das auras."""
import re
from pathlib import Path

from PIL import Image, ImageDraw
from revisao_corpo import Arquivo, NOMES
from ligar_pecas import por_remap

# Recorte da guarda atual, já com a paleta do nó despertado.
ROSTOS = dict(ck=(54,0,74), gutto=(159,15,116), raiclaven=(96,23,119),
              pengaro=(107,5,112), gbzin=(75,0,127), hazaki=(84,0,110))

SOLTAR = """[State 810, Soltar antes do TargetBind]
type = ChangeState
trigger1 = NumTarget
trigger1 = target,stateno = 850
value = 850

"""

RECUO = """
[Statedef 850]
type = S
physics = N
movetype = I
anim = 130
ctrl = 0
velset = -3,0

[State 850, Frear]
type = VelMul
trigger1 = Time >= 4
x = .72

[State 850, Voltar]
type = ChangeState
trigger1 = Time >= 10
value = 0
ctrl = 1
"""

ESCAPE = """[State 820, Escape]
type = SelfState
triggerall = Time <= 7
triggerall = enemynear,stateno = 810
triggerall = command = "holdfwd" || command = "holdback"
trigger1 = command = "y"
value = 850

"""


PASSO = """
[Statedef 105]
type = S
physics = N
movetype = I
anim = 105
velset = 0,0
ctrl = 0

[State 105, Saida]
type = ChangeState
trigger1 = Time >= 3
value = 107

[Statedef 107]
type = A
physics = N
movetype = I
ctrl = 0

[State 107, Passada]
type = VelSet
trigger1 = Time = 0
x = const(velocity.run.back.x)
y = -3.08

[State 107, Gravidade]
type = VelAdd
trigger1 = Time > 0
y = .44

[State 107, Chao]
type = ChangeState
trigger1 = Time >= 15
value = 106

[Statedef 106]
type = S
movetype = I
physics = N
velset = 0,0
ctrl = 0

[State 106, Apoio]
type = PosSet
trigger1 = Time = 0
y = 0

[State 106, Retoma]
type = ChangeState
trigger1 = Time >= 3
value = 0
ctrl = 1
"""


def deslocamento(cns):
    if PASSO in cns:
        return cns
    assert not re.search(r'(?im)^\[statedef 10[567]\]',cns)
    antigo = 'ifelse(var(7), -9.3, -8.4), -6.6)'
    assert antigo in cns
    return cns.replace(antigo,'ifelse(var(7), -9.3, -6.7), -4.95)') + PASSO


def regras(cns):
    if '[Statedef 850]' in cns:
        assert SOLTAR in cns and ESCAPE in cns
        return cns
    # Golpes de comando também usam 820. Só a captura comum 810 permite saída.
    cns = cns.replace(' Escape: y ou b no começo.', '')
    for n, texto in [(820, ESCAPE), (832, '')]:
        cns, qtd = re.subn(rf'(?ms)^\[State {n}, Escape\].*?(?=^\[)', texto, cns)
        assert qtd == 1
    assert cns.count('[State 810, Segura]') == 1
    return cns.replace('[State 810, Segura]', SOLTAR+'[State 810, Segura]') + RECUO


def retrato(ar):
    x,y,l = ROSTOS[ar.nome]
    im = ar.foto(0,0,1)[0].crop((x,y,x+l,y+l)).resize((100,100),Image.Resampling.NEAREST)
    fundo = Image.new('RGBA',(100,100),'#251331')
    d = ImageDraw.Draw(fundo)
    for i in range(-100,100,12):
        d.line((i,100,i+100,0),fill='#492457',width=5)
    fundo.alpha_composite(im)
    d.polygon([(0,100),(0,76),(24,100)],fill='#b35bff')
    d.line((0,76,23,99),fill='#fff1fc',width=3)
    return fundo


def aplicar(pasta):
    ar = Arquivo(Path(pasta))
    ar.cns = por_remap(deslocamento(regras(ar.cns)), {(9000,0):(9000,2)})
    if (9000,2) not in ar.chaves:
        ar.gravar({(9000,2):(retrato(ar),0,0)})
    else:
        ar.base.with_suffix('.cns').write_text(ar.cns,'utf8',newline='\n')


if __name__ == '__main__':
    import os
    import leve
    leve.aliviar(os.getpid())
    for nome in NOMES:
        aplicar(Path('chars')/nome)
