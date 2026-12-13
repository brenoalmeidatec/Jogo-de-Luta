"""Exercita o módulo real do motif em Lua 5.1 sem iniciar o IKEMEN."""
from pathlib import Path
import json
from lupa.lua51 import LuaRuntime

root = Path(__file__).resolve().parents[1]
lua = LuaRuntime()
lua.execute("""
hooks, main, motif = {}, {t_itemname={}}, {select_info={}}
hook = {add=function(event,n,f) hooks[n]=f end}
function modifyGameOption() end
function roundState() return rs end
function roundNo() return rodada end
function gameMode() return modo end
function id() return p end
function playerId(i) p=i end
function player(i) p=i; return true end
function name() return nomes[p] end
function life() return vidas[p] end
function lifeMax() return 1000 end
function var(n) return vars[p][n] or 0 end
function stateNo() return estados[p] end
function bgmVar(k) assert(k=="position"); return pos end
function playBgm(t) table.insert(log,t) end
function getWinnerTeam() return vencedor end
""")
lua.execute((root/'motif/nazafight/nazafights.lua').read_text('utf8'))
loops = json.loads((root/'musicas/loops.json').read_text('utf8'))
for n in ('combate','critica'):
    item = loops['sino_'+n]
    assert (root/item['arquivo']).is_file()
    lua.globals()[n] = item['loopstart']
lua.execute("""
function tick(r)
 rs=r; hooks.nazaTrilha(); assert(p==9)
end
function reset(a,b,m)
 log, p, nomes, modo, rodada = {},9,{a,b},m or 'versus',1
 vidas, vars, estados, pos = {1000,1000},{{},{}},{0,0},0
 tick(0); tick(1); tick(2)
end
for _,pair in ipairs({{'Gbzin','CK'},{'CK','Gbzin'},{'Gbzin','Gbzin'}}) do
 reset(pair[1],pair[2])
 assert(#log==1 and log[1].loopstart==combate and log[1].loop==1)
 assert(log[1].bgm=='musicas/sino_combate.ogg')
 vidas[2]=251; tick(2); assert(#log==1)
 vidas[2]=250; pos=10000; tick(2); assert(#log==1)
 pos=22050; tick(2)
 assert(#log==2 and log[2].loopstart==critica and log[2].bgm=='musicas/sino_critica.ogg')
 for i=1,300 do tick(2) end
 assert(#log==2)
 tick(4); rodada=2; vidas[2]=1000; tick(1); assert(#log==3)
 vars[1][51]=2; vidas[2]=100; tick(2); assert(#log==3)
 tick(4); rodada=3; vars[1]={[59]=1}; tick(1); tick(2); assert(#log==3)
end
for _,m in ipairs({'training','demo'}) do reset('Gbzin','CK',m); assert(#log==0) end
reset('CK','Hazaki'); vidas[1]=10; tick(2); assert(#log==0)
reset('Gbzin','CK'); vidas[1]=100; estados[2]=2000; tick(2); assert(#log==1)
reset('CK','Gbzin'); vidas[2]=20; pos=5000; for i=1,32 do tick(2) end; assert(#log==2)
for _,lado in ipairs({2,1,0}) do
 log={}; vencedor=lado; hooks.nazaPrepararVinheta()
 hooks.nazaTocarVinheta(); hooks.nazaTocarVinheta()
 assert(p==9 and #log==(lado==2 and 1 or 0))
 if lado==2 then assert(log[1].loop==0 and log[1].bgm=='musicas/sino_vitoria.ogg') end
end
""")
print('OK: lados, espelho, vida, pulso, pausa, Despertar, rounds, outros modos e vitória')
