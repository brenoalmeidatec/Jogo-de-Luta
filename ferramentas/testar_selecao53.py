"""Teste isolado dos hooks de seleção e final. Usa lupa, sem abrir o IKEMEN."""
from pathlib import Path

from lupa.lua51 import LuaRuntime

lua = LuaRuntime()
lua.execute("""
callbacks = {}
hook = {add = function(_, nome, func) callbacks[nome] = func end}
main = {t_itemname={}, t_charDef={["chars/pengaro/pengaro.def"]=3}}
motif = {select_info={}}
function modifyGameOption(k,v) assert(k=="Options.GuardBreak" and v) end
function gameMode() return modo end
function matchNo() return fase end
function roundState() return 1 end
function player(p) atual=p; return true end
function playerId(p) atual=p end
function id() return atual end
function name() return nomes[atual] end
function mapSet(k,v) mapas[atual][k]=v end
function aiLevel() return atual==2 and cpu or 0 end
function commandGetState(cmd,key) return cmd==4 and key=='/s' and segurou end
start = {t_roster={1,2,3}, f_menuCmd=function(side) return side end,
         f_getPlayerNo=function(side,member) return side+2*(member-1) end}
""")
lua.execute((Path(__file__).resolve().parents[1]/'motif/nazafight/nazafights.lua').read_text('utf8'))
lua.execute("""
for _,m in ipairs({'arcade','versus','training'}) do
 for _,n in ipairs({1,3}) do
  for _,s in ipairs({false,true}) do
   for _,c in ipairs({0,8}) do
    for _,nome in ipairs({'Pengaro','CK'}) do
     atual,modo,fase,segurou,cpu = 1,m,n,s,c
     nomes, mapas = {nome,'Pengaro'}, {{},{}}
     local a,b = {ref=1},{ref=2}
     start.p = {{t_selected={a},t_selCmd={{player=1,cmd=4}}},{t_selected={b}}}
     callbacks.nazaStart(1,1,a,start.p[1],1)
     callbacks.nazaFinal(2,1,b)
     local final = m=='arcade' and n==3
     assert(b.ref==(final and 3 or 2))
     callbacks.nazaBreu()
     assert(atual==1)
     assert((mapas[1].breu_secreto or 0)==((nome=='Pengaro' and s) and 1 or 0))
     assert((mapas[1].chefe_final or 0)==0)
     assert(mapas[2].chefe_final==((final and c>0) and 1 or 0))
     assert(mapas[2].breu_secreto==0)
    end
   end
  end
 end
end
""")
print("48 combinações de modo, fase, Start, CPU e personagem passaram")
