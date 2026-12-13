"""Gera um comparador offline dos dois SFFs, sem ligar o jogo."""
import base64
import io
import json
import sys
from pathlib import Path

from revisao_corpo import Arquivo, NOMES, GRUPO


def montar(antes, depois, saida):
    biblioteca, cenas = [], {}
    nomes = ('CK','Gutto','Raiclaven','Pengar\u00f3','Gbzin','Hazak')
    acoes = {100:'Corrida',105:'Recuo',131:'Defesa baixa',132:'Defesa no ar',
             5020:'Impacto baixo',5021:'Impacto baixo m\u00e9dio',5022:'Impacto baixo forte',
             5025:'Recupera\u00e7\u00e3o leve',5026:'Recupera\u00e7\u00e3o m\u00e9dia',5027:'Recupera\u00e7\u00e3o forte',
             5030:'Impacto no ar',5040:'Queda',700:'Esquiva'}
    for n,titulo in zip(NOMES,nomes):
        par = Arquivo(antes/n),Arquivo(depois/n)
        ids = {}
        for f in (0,1):
            if n=='ck' and not f:
                continue
            caso = titulo + ('  /  Endiabrado' if f else '  /  Normal')
            cenas[caso] = {}
            for num,acao in acoes.items():
                if par[1].chave(num,0,1)[0]!=GRUPO+1:
                    continue
                frames=[]
                mudou=False
                for i,(_,_,dx,dy,t) in enumerate(par[0].acoes[num]):
                    quadro=[t]
                    for j,ar in enumerate(par):
                        k=ar.chave(num,i,f)
                        im,x,y=ar.ler(k)
                        if (j,k) not in ids:
                            blob=io.BytesIO()
                            im.save(blob,'WEBP',lossless=True,method=2)
                            ids[j,k]=len(biblioteca)
                            biblioteca.append(base64.b64encode(blob.getvalue()).decode('ascii'))
                        quadro.append([ids[j,k],x-dx,y-dy,im.width,im.height])
                    a,b=[ar.foto(num,i,f) for ar in par]
                    mudou |= a[1:]!=b[1:] or a[0].tobytes()!=b[0].tobytes()
                    frames.append(quadro)
                if mudou:
                    cenas[caso][acao]=frames
    conteudo=json.dumps([biblioteca,cenas],separators=(',',':'))
    saida.write_text(HTML.replace('@@DADOS@@',conteudo),'utf8')


HTML = """<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Nazafights / Revisão do elenco</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#10141e;color:#eff5ff;font:16px system-ui}
main{width:min(1060px,96%);margin:3vh auto}h1{font-size:clamp(22px,4vw,32px);margin:.3em 0}
small{letter-spacing:.17em;color:#ffc648;font-weight:bold}
nav,footer{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin:18px 0}
button,select{font:inherit;border-radius:6px;padding:9px 14px;background:#24324b;color:white;border:1px solid #405476;cursor:pointer}
button:hover,select:hover{border-color:#ffc648}#play{background:#ffd36d;color:#111823;font-weight:700;min-width:110px}
article{display:grid;grid-template-columns:1fr 1fr;gap:4px}
section{position:relative;overflow:hidden;aspect-ratio:1/1;background:linear-gradient(#ffffff0b 1px,transparent 1px),linear-gradient(90deg,#ffffff0b 1px,transparent 1px),#203358;background-size:10% 10%}
section:before{position:absolute;content:"";width:100%;bottom:8%;border-bottom:1px solid #81a7df}
label{font-weight:700;font-size:13px;letter-spacing:.13em}header{display:flex;padding:10px 0}header label{width:50%}header label:last-child{color:#7fe7d0}
img{position:absolute;image-rendering:pixelated}input{flex:1;min-width:120px;accent-color:#ffce58}
output{font-variant-numeric:tabular-nums}p{color:#adc0da;font-size:14px;line-height:1.5}
</style>
<main><small>NAZAFIGHTS &nbsp; / &nbsp; ANIMAÇÃO</small><h1>Revisão quadro a quadro</h1>
<nav><select aria-label="Personagem e forma" id="pessoa"></select><select id="mov" aria-label="Movimento"></select></nav>
<header><label>ANTES</label><label>AGORA</label></header>
<article><section><img alt="Antes"></section><section><img alt="Depois"></section></article>
<footer><button id="play">Reproduzir</button><button id="prev" aria-label="Quadro anterior">←</button><button id="next" aria-label="Próximo quadro">→</button><input id="barra" type="range" min="0" value="0" aria-label="Quadro"><output id="quadro"></output></footer>
<p>Os dois lados usam a mesma escala e linha de chão. As setas avançam uma pose por vez.
A reprodução em câmera lenta mantém as durações relativas e segura a última pose por meio segundo.
Esta vista isola os desenhos do arquivo do jogo, sem aura, câmera ou deslocamento da luta.</p></main>
<script>
const [imgs,dados]=@@DADOS@@, el=id=>document.getElementById(id),p=el('pessoa'),m=el('mov'),bar=el('barra'),play=el('play');
let frames,i=0,esc,timer;
function lista(s,obj){s.replaceChildren(...Object.keys(obj).map(k=>new Option(k,k)))}
function parar(){clearTimeout(timer);timer=null;play.textContent='Reproduzir'}
function mostrar(n){
 i=(n+frames.length)%frames.length;bar.value=i;
 document.querySelectorAll('img').forEach((img,j)=>{
 const [id,x,y,w,h]=frames[i][j+1];img.src='data:image/webp;base64,'+imgs[id];
 img.style.cssText='width:'+w*esc+'%;left:'+(50-x*esc)+'%;top:'+(92-y*esc)+'%'});
 el('quadro').textContent=(i+1)+' / '+frames.length
}
function cena(){parar();frames=dados[p.value][m.value];bar.max=frames.length-1;
 esc=Math.min(...frames.flatMap(f=>f.slice(1).map(([,x,y,w,h])=>Math.min(46/Math.max(x,w-x),88/Math.max(y,1),7/Math.max(h-y,1)))));
 mostrar(0)}
function troca(){lista(m,dados[p.value]);cena()}
function andar(d){parar();mostrar(i+d)}
function rodar(){play.textContent='Pausar';timer=setTimeout(()=>{mostrar(i+1);rodar()},i===frames.length-1?500:Math.max(1,frames[i][0])*55)}
p.onchange=troca;m.onchange=cena;bar.oninput=()=>{parar();mostrar(+bar.value)};
el('prev').onclick=()=>andar(-1);el('next').onclick=()=>andar(1);play.onclick=()=>timer?parar():rodar();
document.onkeydown=e=>{if(['SELECT','INPUT'].includes(e.target.tagName))return;
if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();andar(e.key==='ArrowLeft'?-1:1)}};
lista(p,dados);troca()
</script></html>"""


if __name__=='__main__':
    montar(*map(Path,sys.argv[1:4]))
