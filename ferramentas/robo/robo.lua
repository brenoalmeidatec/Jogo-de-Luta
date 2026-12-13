-- ROBO DE TESTE (so na copia de teste): simula botoes pelo AssertCommand e registra o que cada golpe faz.
do
  local SAIDA = "@SAIDA@"
  local LUTADOR = "@LUTADOR@"  -- quem e o P1: o Hazak tem roteiro proprio (no fim); os outros usam o de sempre
  -- o Gbzin, no estagio 1 (gerar_gbzin.py), roda sobre o kit do CK: os roteiros do CK valem para ele
  local KIT = (LUTADOR == "gbzin") and "ck" or LUTADOR
  local LOG = io.open(SAIDA, "w")
  local function log(s) LOG:write(s, "\n"); LOG:flush() end
  local CMDS = {"x","y","a","b","c","holdfwd","holdback","holdup","holddown","agarrao_whisky","garrafa_x","garrafa_y",
    "role_a","role_b","sombra_x","sombra_y","sombra_a","sombra_b","despertar","FF","rolar","afastar","golaco",
    "golpe_216","golpe_246","golpe_201","golpe_231","golpe_1400","golpe_1401","golpe_1500","golpe_1501","golpe_3200","bola_fraca","bola_forte","parry","parry_baixo","desperto","agacha","v10","fimdesp","pulo"}
  for _, nome in ipairs({"bfd_a","bfd_b","bfd_x","bfd_y","df_x","df_y","fb_x","fb_y","fd_x","fd_y","df_a","df_b","db_a",
    "db_b","bf_a","bf_b","bd_a","bd_b","db_x","db_y","bf_y"}) do CMDS[#CMDS + 1] = nome end  -- toques do Hazak
  for _, nome in ipairs({"dd_a", "dd_b", "dfdf_x", "dfdf_y"}) do CMDS[#CMDS + 1] = nome end  -- Diabo demonio (#47)
  CMDS[#CMDS + 1] = "defende"  -- so o .cmd do Hazak tem o controlador (testar_pengaro.py); nos outros o mapa nao faz nada
  for _, nome in ipairs({"baile", "caneta_x", "compasso_a"}) do CMDS[#CMDS + 1] = nome end  -- CK
  for _, nome in ipairs({"k_peruca_x", "k_peruca_y", "k_pescoco_x", "k_pescoco_y", "k_tanque_a", "k_tanque_b", "k_bigodes",
    "k_cirurgia", "k_transplante"}) do CMDS[#CMDS + 1] = nome end  -- Raiclaven despertado (kit_raiclaven.py)

  local function com(n, fn)
    local old = id()
    player(n)
    local a = fn()
    playerId(old)
    return a
  end
  local function snap(n)
    return com(n, function()
      return {st = stateNo(), t = time(), life = life(), pow = power(), ctrl = ctrl(), v10 = var(10), v20 = var(20), v37 = var(37),
              x = posX(), y = posY(), d = p2BodyDistX(), mc = moveContact(), mh = moveHit(), fa = facing(),
              borda = frontEdgeBodyDist(), proj = numProj(), stt = stateType(),
              an = (anim and anim()) or -1, sx = (screenPosX and screenPosX()) or 0}
    end)
  end

  local function clock() return roundTime() end
  -- camadas vivas da aura do endiabrado (aura.py: Pengaro 9600 a 9603, CK 9600 a 9602)
  local function auraN(n)
    return com(n, function() local k = 0; for e = 9600, 9603 do k = k + numExplod(e) end; return k end)
  end
  local held = {{}, {}}
  local pendingPos = {}
  local function setMaps()
    local now = clock()
    for p = 1, 2 do
      com(p, function()
        for _, nome in ipairs(CMDS) do
          local ate = held[p][nome]
          mapSet("t_" .. nome, (ate and ate > now) and 1 or 0)
        end
        local pp = pendingPos[p]
        if pp then mapSet("t_posx", pp + 1000); mapSet("t_pos", 1) else mapSet("t_pos", 0) end
        return 0
      end)
      pendingPos[p] = nil
    end
  end

  -- ---------------------------------------------------------------- DSL de passos
  local scenarios = {}
  local steps, c
  local function add(f) steps[#steps + 1] = f end
  local ativo = (LUTADOR ~= "hazaki")  -- os roteiros daqui ate o bloco do Hazak sao dos outros lutadores
  local FILTRO = "@FILTRO@"  -- so os roteiros com esse texto no nome (filmar_robo.py); vazio = todos
  local function S(name, build)
    if ativo and (FILTRO == "" or string.find(name, FILTRO, 1, true)) then scenarios[#scenarios + 1] = {name = name, build = build} end
  end
  local ABORT = false
  local function wait(n)
    local ate
    add(function() ate = ate or (clock() + n); return clock() >= ate end)
  end
  local function press(p, nomes, n)
    local ate, s0
    add(function()
      if p ~= 1 then for _, nome in ipairs(nomes) do held[p][nome] = clock() + (n or 2) end; return true end
      local s = snap(1).st
      s0 = s0 or s; ate = ate or (clock() + 30)
      if s ~= s0 or clock() >= ate then return true end
      for _, nome in ipairs(nomes) do held[1][nome] = clock() + 2 end
      return false
    end)
  end
  local function acao(fn) add(function() fn(); return true end) end
  -- espera a condicao; registra PASS/FAIL; se abortar ~= false e falhar, encerra o roteiro
  local function need(cond, max, msg, abortar)
    local ate
    add(function()
      ate = ate or (clock() + (max or 60))
      if cond() then log("  PASS " .. msg); return true end
      if clock() >= ate then
        log("  FAIL " .. msg); if abortar ~= false then ABORT = true end
        return true
      end
      return false
    end)
  end
  local function approach(dist)
    local ate
    add(function()
      ate = ate or (clock() + 60)
      local s = snap(1)
      if math.abs(s.d - dist) <= 2 and clock() > ate - 56 then return true end
      if clock() >= ate then log("  FAIL nao conseguiu se posicionar (d=" .. s.d .. ")"); ABORT = true; return true end
      pendingPos[1] = s.x + (s.d - dist) * (s.fa >= 0 and 1 or -1)
      return false
    end)
    wait(3)
  end
  local function st1() return snap(1).st end
  local function lifeP2() return snap(2).life end
  local function contatoEm(est) return function() local s = snap(1); return s.st == est and s.mc > 0 end end
  local function estadoEm(est) return function() return st1() == est end end
  local function livre() return snap(1).ctrl end
  local function note(fn) acao(function() log("  " .. fn()) end) end


  -- Testes comuns aos seis. Injeta o botão da vítima também durante o estado do rival.
  local outros = ativo
  ativo = true
  for _,caso in ipairs({{"comum",800,810,true},{"comando",830,831,false}}) do
    S("sistema53 agarrao " .. caso[1], function()
      approach(4)
      acao(function()
        c.vida0 = lifeP2()
        com(1,function() changeState(caso[2]) end)
      end)
      need(estadoEm(caso[3]),30,"pegou")
      press(2,{"holdback","y"},3)
      if caso[4] then
        need(function() return st1()==850 and snap(2).st==850 end,10,"ambos escaparam")
        acao(function() c.dist = snap(1).d end)
        wait(12)
        need(function() return snap(1).d>c.dist and lifeP2()==c.vida0 end,2,"separou sem dano")
      else
        need(function() return lifeP2()<c.vida0 end,160,"comando nao quebra")
      end
    end)
  end
  S("sistema53 guarda",function()
    approach(15)
    press(2,{"holdback","defende"},70)
    acao(function() com(2,function() setGuardPoints(1) end) end)
    press(1,{"x"},2)
    need(function() return com(2,function() return guardBreak() end) end,55,"quebra por defesa")
    need(function() return com(2,function() return not guardBreak() and guardPoints()>0 end) end,90,"recuperou")
  end)
  for _,caso in ipairs({{"pulo",40,31},{"pulinho",40,23},{"passo",105,15}}) do
    S("sistema53 " .. caso[1], function()
      acao(function()
        if caso[1]=="pulo" then held[1].holdup=clock()+9 end
        com(1,function() changeState(caso[2]) end)
        c.inicio=clock()+1 -- primeiro tique executado pelo estado
      end)
      local ar = caso[2]==40 and 50 or 107
      need(estadoEm(ar),12,"subiu")
      acao(function() c.ar=clock()-1 end)
      need(function() return st1()~=ar end,55,"pousou")
      acao(function()
        log("MEDIDA " .. caso[1] .. " preparo=" .. (c.ar-c.inicio) .. " voo=" .. (clock()-1-c.ar))
        c.voo=clock()-1-c.ar
      end)
      need(function() return c.ar-c.inicio==(ar==50 and 4 or 3) end,1,"preparo")
      need(function() return c.voo==caso[3] end,1,"voo de " .. caso[3])
    end)
  end
  ativo = outros

  -- Agarrao segura-e-bate (ferramentas/agarrao_mk.py, todos os lutadores): pega, segura, bate varias vezes com o
  -- oponente reagindo (822/825/826) e arremessa (823 para longe; 824 por cima, segurando para tras).
  local function agarraoMK(tras)
    S("agarrao segura-e-bate" .. (tras and " (para tras)" or ""), function()
      approach(6)
      acao(function() c.vida0 = lifeP2(); c.ult = lifeP2(); c.golpes = 0; c.reagiu = false; c.voou = nil; c.t0 = clock(); c.x2 = snap(2).x - snap(1).x end)
      press(1, {tras and "holdback" or "holdfwd", "y"}, 3)
      need(estadoEm(810), 30, "entrou em 810")
      add(function()
        local v, s2 = lifeP2(), snap(2).st
        if v < c.ult then c.golpes = c.golpes + 1; c.ult = v end
        if s2 >= 822 and s2 <= 829 and s2 ~= 823 and s2 ~= 824 then c.reagiu = true end
        if s2 == 823 or s2 == 824 then c.voou = c.voou or s2 end
        if st1() ~= 810 then c.dur = clock() - c.t0; return true end
        return clock() - c.t0 > 400
      end)
      note(function() return "pancadas " .. c.golpes .. "; dano " .. (c.vida0 - lifeP2()) .. "; duracao " .. tostring(c.dur) .. " ticks; P2 voou pelo " .. tostring(c.voou) end)
      need(function() return c.golpes >= 4 end, 1, "o dano saiu em 4 ou mais pancadas", false)
      need(function() return c.reagiu end, 1, "o P2 reagiu as pancadas preso (822 a 829)", false)
      need(function() return c.voou == (tras and 824 or 823) end, 1, "o P2 foi arremessado (" .. (tras and 824 or 823) .. ")", false)
      -- 120 de dano no roteiro; a defesa do Hazak (P2) aumenta um pouco
      need(function() local d = c.vida0 - lifeP2(); return d >= 110 and d <= 145 end, 1, "dano entre 110 e 145", false)
      -- #45: cada pancada prepara, congela e volta a segurar; a sequência inteira fica entre 1 e 3,5 s
      need(function() return c.dur and c.dur >= 60 and c.dur <= 210 end, 1, "duracao entre 60 e 210 ticks", false)
      need(function() local s = snap(2); return s.ctrl and s.st == 0 end, 300, "o P2 levantou e voltou ao controle", false)
      need(livre, 60, "o P1 voltou ao controle", false)
      note(function() return "lado do P2 antes " .. c.x2 .. ", depois " .. (snap(2).x - snap(1).x) end)
      if tras then
        need(function() return (snap(2).x - snap(1).x) * c.x2 < 0 end, 1, "o P2 caiu do outro lado", false)
      end
    end)
  end

  -- ---------------------------------------------------------------- roteiros
  local function corrente(nome, botao, primeiro, seq, dist, janela)
    S("corrente " .. nome, function()
      approach(dist or 28)
      acao(function() c.vida0 = lifeP2() end)
      press(1, {botao}, 2)
      need(function() local s = st1(); return s == primeiro[1] or s == primeiro[2] end, 30, "1o golpe entrou em " .. primeiro[1] .. "/" .. primeiro[2])
      for i, est in ipairs(seq) do
        need(function() local s = snap(1); return s.mc > 0 end, 80, "golpe " .. (i == 1 and "1" or seq[i - 1]) .. " encostou")
        press(1, {botao}, 2)
        need(estadoEm(est), janela or 20, "foi para " .. est)
        acao(function() log("      v10=" .. snap(1).v10) end)
      end
      wait(40)
      note(function() return "dano total no P2: " .. (c.vida0 - lifeP2()) .. "; P2 estado " .. snap(2).st end)
      need(livre, 200, "voltou ao controle", false)
    end)
  end
  corrente("x", "x", {200, 200}, {301, 302, 303})
  corrente("y", "y", {215, 210}, {311, 312, 313})
  corrente("a", "a", {230, 230}, {321, 322, 323})
  corrente("b", "b", {245, 240}, {331, 332, 333})

  S("corrente x contra defesa (nao pode sair o finalizador)", function()
    approach(28)
    press(1, {"x"}, 2)
    need(contatoEm(200), 60, "200 encostou")
    press(1, {"x"}, 2); need(estadoEm(301), 20, "301")
    need(contatoEm(301), 60, "301 encostou")
    press(1, {"x"}, 2); need(estadoEm(302), 20, "302")
    need(contatoEm(302), 60, "302 encostou")
    add(function() held[1].v10 = clock() + 40; return true end)
    press(1, {"x"}, 2); wait(15)
    note(function() return "estado " .. st1() .. ", v10=" .. snap(1).v10 .. ", vida P2 " .. lifeP2() end)
    need(function() return st1() ~= 303 end, 1, "finalizador NAO saiu com golpes defendidos", false)
  end)

  local function kombo(nome, inicio, passos)
    S("kombo " .. nome, function()
      approach(28)
      acao(function() c.vida0 = lifeP2() end)
      press(1, inicio, 2)
      for _, p in ipairs(passos) do
        need(contatoEm(p.de), 80, "golpe " .. p.de .. " encostou")
        press(1, p.botoes, 2)
        need(estadoEm(p.para), 20, "foi para " .. p.para)
      end
      wait(50)
      note(function() return "dano total no P2: " .. (c.vida0 - lifeP2()) .. "; P2 estado " .. snap(2).st end)
    end)
  end
  kombo("1 Abertura", {"golpe_216"}, {{de = 216, botoes = {"x"}, para = 340}, {de = 340, botoes = {"b"}, para = 341}})
  kombo("2 Alto e Baixo", {"x"}, {{de = 200, botoes = {"holddown", "a"}, para = 342}, {de = 342, botoes = {"y"}, para = 343}})
  kombo("3 Empurrao", {"golpe_201"}, {{de = 201, botoes = {"y"}, para = 344}, {de = 344, botoes = {"holdfwd", "b"}, para = 345}})
  if KIT ~= "ck" then
  kombo("4 Lancador", {"a"}, {{de = 230, botoes = {"b"}, para = 346}, {de = 346, botoes = {"holddown", "y"}, para = 347}})
  else  -- CK: Sobe pro Teto (x, y, baixo + y)
  kombo("4 Sobe pro Teto", {"x"}, {{de = 200, botoes = {"y"}, para = 346}, {de = 346, botoes = {"holddown", "y"}, para = 347}})
  end

  S("agarrao Martelo e Garrafada", function()
    approach(8)
    acao(function() c.vida0 = lifeP2() end)
    press(1, {"agarrao_whisky"}, 2)
    need(estadoEm(831), 12, "831 pegou")
    need(function() return lifeP2() < c.vida0 end, 80, "capoeira tirou vida")
    note(function() return "apos capoeira: dano " .. (c.vida0 - lifeP2()) .. ", P2 estado " .. snap(2).st end)
    need(function() return st1() ~= 831 end, 240, "saiu do 831", false)
    wait(25)
    note(function() return "dano total: " .. (c.vida0 - lifeP2()) .. "; P2 estado " .. snap(2).st .. "; P1 estado " .. st1() end)
    need(function() return c.vida0 - lifeP2() >= 140 end, 1, "dano total >= 140", false)
    need(livre, 200, "P1 voltou ao controle", false)
  end)
  S("agarrao Martelo e Garrafada: longe nao pega", function()
    press(1, {"agarrao_whisky"}, 2)
    wait(4)
    note(function() return "estado " .. st1() .. " distancia " .. snap(1).d end)
    need(function() return st1() ~= 830 and st1() ~= 831 end, 1, "nao entrou (precisa estar colado)", false)
  end)
  S("escape do agarrao Martelo e Garrafada", function()
    approach(8)
    press(1, {"agarrao_whisky"}, 2)
    need(estadoEm(831), 12, "831 pegou")
    wait(2)
    press(2, {"y"}, 3)
    wait(60)
    note(function() return "P1 estado " .. st1() .. ", P2 estado " .. snap(2).st .. " (escapou se P1 voltou ao 0)" end)
  end)
  S("agarrao agachado", function()
    approach(5)
    press(2, {"holddown", "agacha"}, 400)
    wait(10)
    note(function() return "P2 estado " .. snap(2).st .. " (11 = agachado)" end)
    acao(function() c.vida0 = lifeP2(); local a, b = snap(1), snap(2); log(string.format("  antes: d=%d P2 st=%d tipo=%s P1 ctrl=%s tipo=%s", a.d, b.st, tostring(b.stt), tostring(a.ctrl), tostring(a.stt))) end)
    add(function()
      if snap(2).st == 12 then held[1].holddown = clock() + 2; held[1].y = clock() + 2; return true end
      return false
    end)
    wait(6)
    need(function() local s = st1(); return s == 840 or s == 841 end, 12, "840/841")
    need(estadoEm(841), 12, "841 pegou")
    need(function() return st1() ~= 841 end, 240, "saiu do 841", false)
    wait(25)
    note(function() return "dano: " .. (c.vida0 - lifeP2()) .. "; P2 estado " .. snap(2).st end)
  end)
  agarraoMK(false)
  agarraoMK(true)

  local function projetil(nome, cmd, dist, esperado)
    S("projetil " .. nome, function()
      approach(dist)
      acao(function() c.vida0 = lifeP2() end)
      press(1, {cmd}, 2)
      need(estadoEm(esperado), 12, "entrou em " .. esperado)
      need(function() return snap(1).proj > 0 end, 70, "projetil na tela", false)
      wait(130)
      note(function() return "dano: " .. (c.vida0 - lifeP2()) .. "; dist " .. snap(1).d end)
    end)
  end
  projetil("LATADA antiga fraca (bola_fraca)", "bola_fraca", 70, 1000)
  projetil("LATADA antiga forte (bola_forte)", "bola_forte", 100, 1001)
  projetil("garrafada fraca (x)", "garrafa_x", 70, 1600)
  projetil("garrafada forte (y)", "garrafa_y", 100, 1601)

  local function role(nome, cmd, est)
    S(nome, function()
      approach(40)
      acao(function() local s = snap(1); c.x1 = s.x; c.x2 = snap(2).x; c.fa = s.fa end)
      press(1, {cmd}, 2)
      need(estadoEm(est), 12, "entrou em " .. est)
      need(function() return st1() == 0 end, 200, "terminou", false)
      note(function()
        local a, b = snap(1), snap(2)
        return string.format("P1 x %.0f -> %.0f; P2 x %.0f; facing %d -> %d; dano %d", c.x1, a.x, b.x, c.fa, a.fa, 1000 - b.life)
      end)
      need(function()
        local a, b = snap(1), snap(2)
        return a.fa ~= c.fa and ((a.x - b.x) * (c.x1 - c.x2) < 0)
      end, 1, "P1 ficou nas costas do P2 e virou para ele", false)
    end)
  end
  role("role por tras (a)", "role_a", 1700)
  role("role por tras e chute (b)", "role_b", 1701)

  S("role por tras no CANTO (a): fica na frente, virado", function()
    add(function() pendingPos[2] = 560; return true end)
    wait(6)
    add(function() pendingPos[1] = snap(2).x - 45; return true end)
    wait(6)
    acao(function() local s = snap(1); c.x1 = s.x; c.fa = s.fa; log(string.format("  P1 x %.0f, P2 x %.0f (canto), borda frente do P1 %.0f", s.x, snap(2).x, s.borda)) end)
    press(1, {"role_a"}, 2)
    need(estadoEm(1700), 12, "entrou em 1700")
    need(function() return st1() == 0 end, 200, "terminou", false)
    note(function() local a, b = snap(1), snap(2); return string.format("depois: P1 x %.0f, P2 x %.0f, facing %d (antes %d)", a.x, b.x, a.fa, c.fa) end)
    need(function() local a, b = snap(1), snap(2); return a.fa == c.fa and a.x < b.x end, 1, "ficou na FRENTE do P2, virado, sem atravessar a parede", false)
  end)

  S("despertar x+y com barra cheia", function()
    approach(60)
    acao(function() com(1, function() setPower(3000); return 0 end); c.d0 = snap(1).d end)
    wait(3)
    press(1, {"despertar"}, 3)
    need(estadoEm(2000), 12, "entrou em 2000")
    if KIT == "ck" then
      -- a caixa preta da cena (Explod 9250) apaga atras da nuvem (tiques 42 a 68) e sai quando o Ratao sai da fumaca
      -- (69); a aura nasce no mesmo trecho (aura_ck.FUMACA): nunca os dois paredoes inteiros, nunca buraco
      local caixa = function() return com(1, function() return numExplod(9250) end) end
      need(function() local s = snap(1); return s.st == 2000 and s.t >= 38 end, 200, "cena no tique 38 (a superpausa de 30 conta no relogio)")
      need(function() return auraN(1) == 0 and caixa() == 1 end, 1, "antes da fumaca: caixa preta na tela e nenhuma aura", false)
      need(function() local s = snap(1); return s.st == 2000 and s.t >= 60 end, 30, "cena no tique 60")
      note(function() return string.format("tique 60: caixa %d, camadas %d, fade %.2f", caixa(), auraN(1),
        com(1, function() return map("au_ck_f") end)) end)
      need(function() return auraN(1) == 3 and caixa() == 1 end, 1, "na nuvem: a aura nasce (3 camadas) enquanto a caixa apaga", false)
      need(function() local s = snap(1); return s.st == 2000 and s.t >= 70 end, 20, "cena no tique 70")
      need(function() return auraN(1) == 3 and caixa() == 0 end, 1, "o Ratao sai da fumaca: caixa preta fora, aura viva", false)
    end
    need(function() return st1() ~= 2000 end, 500, "transformacao terminou", false)
    note(function() local s = snap(1); return "var20=" .. s.v20 .. " power=" .. s.pow .. " dist " .. c.d0 .. " -> " .. s.d end)
    need(function() local s = snap(1); return s.v20 > 0 and s.pow == 0 end, 1, "despertou e gastou a barra toda", false)
    need(function() return snap(1).d > c.d0 end, 1, "empurrou o oponente para longe", false)
  end)
  S("despertar SEM barra cheia (2 estoques)", function()
    approach(60)
    acao(function() com(1, function() setPower(2000); return 0 end) end)
    wait(3)
    press(1, {"despertar"}, 3)
    wait(12)
    need(function() return st1() ~= 2000 end, 1, "nao despertou com 2 estoques", false)
  end)

  local function desperto(nome, build)
    S("[desperto] " .. nome, function()
      add(function() held[1].desperto = clock() + 3; return true end)
      wait(4)
      build()
    end)
  end
  if LUTADOR == "pengaro" then
    -- a aura liga inteira e ja apagou quando o corpo volta a forma base (o fade de saida acaba junto com o var(20))
    desperto("aura do endiabrado: liga as 4 camadas e nao apaga por tempo", function()
      wait(70)
      need(function() return auraN(1) == 4 end, 10, "as 4 camadas da aura (9600 a 9603) vivas no Despertar")
      -- forma ate o fim da luta (forma_permanente.py): passa do tempo antigo (600 tiques) e nada apaga
      wait(660)
      need(function() local v = snap(1); return v.v20 > 0 and v.v37 == 1 end, 2, "660 tiques depois continua na forma (var20 > 0, var37 = 1)")
      need(function() return auraN(1) == 4 end, 2, "a aura continua inteira", false)
    end)
  end
  if KIT == "ck" then
    -- aura do Ratao (ferramentas/aura_ck.py: paredao 9600, chao 9601, fagulhas 9602): liga inteira e ja apagou
    -- quando o corpo volta a forma base (o fade de saida acaba junto com o var(20))
    desperto("aura do Ratao: liga as 3 camadas e nao apaga por tempo", function()
      wait(70)
      need(function() return auraN(1) == 3 end, 10, "as 3 camadas da aura (9600 a 9602) vivas no Despertar")
      -- forma ate o fim da luta (forma_permanente.py): passa do tempo antigo (600 tiques) e nada apaga
      wait(660)
      need(function() local v = snap(1); return v.v20 > 0 and v.v37 == 1 end, 2, "660 tiques depois continua na forma (var20 > 0, var37 = 1)")
      need(function() return auraN(1) == 3 end, 2, "a aura continua inteira", false)
    end)
    -- no Grave do Paredao o paredao e o da aura: sem caixa preta (9250), e ele incha (surto) no grave
    desperto("aura do Ratao: o Grave (3403) faz o paredao da aura inchar, sem caixa preta", function()
      approach(50)
      wait(40)
      press(1, {"sombra_b"}, 3)
      need(estadoEm(3403), 14, "entrou em 3403")
      acao(function() c.caixa = 0 end)
      need(function()
        c.caixa = math.max(c.caixa, com(1, function() return numExplod(9250) end))
        return com(1, function() return map("au_ck_k") end) > 0.3 end, 30, "o surto do grave incha a aura")
      need(function() return auraN(1) == 3 and c.caixa == 0 end, 1, "3 camadas e nenhuma caixa preta no Grave", false)
    end)
  end
  local function exclusivo(nome, cmd, est, dist)
    desperto(nome, function()
      approach(dist)
      acao(function() c.vida0 = lifeP2(); c.x1 = snap(1).x end)
      press(1, {cmd}, 2)
      need(estadoEm(est), 12, "entrou em " .. est)
      need(function() return st1() == 0 end, 250, "terminou", false)
      wait(110)
      note(function() return string.format("dano %d; P1 x %.0f -> %.0f; estado final %d; v20=%d", c.vida0 - lifeP2(), c.x1, snap(1).x, st1(), snap(1).v20) end)
      need(livre, 100, "voltou ao controle", false)
    end)
  end
  if LUTADOR ~= "raiclaven" then  -- o Raiclaven despertado tem kit todo proprio (kit_raiclaven.py), roteiros no fim
  exclusivo("Mao de Sombra", "sombra_x", 3400, 60)
  exclusivo("Chute da Corrente", "sombra_y", 3401, 90)
  exclusivo("Sombra Atravessada", "sombra_a", 3402, 40)
  exclusivo("Queda Escura", "sombra_b", 3403, 50)
  end

  local function normalDesp(nome, botoes, est, dist)
    desperto("normal " .. nome, function()
      approach(dist)
      acao(function() c.vida0 = lifeP2() end)
      press(1, botoes, 3)
      need(estadoEm(est), 14, "entrou em " .. est)
      wait(70)
      note(function() return "dano " .. (c.vida0 - lifeP2()) .. "; P2 estado " .. snap(2).st end)
    end)
  end
  if LUTADOR ~= "raiclaven" then
  normalDesp("baixo+y", {"holddown", "y"}, 3430, 22)
  normalDesp("baixo+b", {"holddown", "b"}, 3435, 40)
  normalDesp("frente+y", {"holdfwd", "y"}, 3431, 38)
  normalDesp("frente+b", {"holdfwd", "b"}, 3432, 50)
  normalDesp("tras+x", {"holdback", "x"}, 3433, 38)
  normalDesp("tras+a", {"holdback", "a"}, 3434, 38)
  end

  local function correnteDesp(nome, botao, seq)
    desperto("corrente " .. nome, function()
      approach(30)
      acao(function() c.vida0 = lifeP2() end)
      press(1, {botao}, 2)
      need(estadoEm(seq[1]), 14, "1o golpe " .. seq[1])
      for i = 2, #seq do
        need(contatoEm(seq[i - 1]), 80, seq[i - 1] .. " encostou")
        press(1, {botao}, 2)
        need(estadoEm(seq[i]), 20, "foi para " .. seq[i])
      end
      wait(55)
      note(function() return "dano total " .. (c.vida0 - lifeP2()) .. "; P2 estado " .. snap(2).st .. "; v10=" .. snap(1).v10 end)
    end)
  end
  if LUTADOR ~= "raiclaven" then
  correnteDesp("y", "y", {3410, 3411, 3412, 3413})
  correnteDesp("b", "b", {3420, 3421, 3422, 3423})
  end
  if LUTADOR == "raiclaven" then
  -- ================================================================ RAICLAVEN DESPERTADO: kit todo proprio (#43/#47)
  -- ferramentas/kit_raiclaven.py: nada do normal entra (regra da secao 4). Estados 20xxx, 21xxx, 23000 e 24xxx.
  exclusivo("Peruca Viva (projetil)", "k_peruca_x", 21000, 90)
  exclusivo("Pescoco de Borracha", "k_pescoco_x", 21100, 70)
  exclusivo("Pescoco de Borracha que puxa", "k_pescoco_y", 21101, 70)
  exclusivo("Tanque Estourado", "k_tanque_a", 21200, 30)
  exclusivo("Bigodes Carnivoros", "k_bigodes", 21300, 80)
  normalDesp("x", {"x"}, 20200, 28)
  normalDesp("y", {"y"}, 20210, 34)
  normalDesp("a", {"a"}, 20230, 30)
  normalDesp("b", {"b"}, 20240, 30)
  normalDesp("baixo+x", {"holddown", "x"}, 20400, 26)
  normalDesp("baixo+y", {"holddown", "y"}, 20410, 30)
  normalDesp("baixo+a", {"holddown", "a"}, 20430, 30)
  normalDesp("baixo+b", {"holddown", "b"}, 20440, 36)
  normalDesp("frente+y (por cima)", {"holdfwd", "y"}, 20250, 34)
  normalDesp("frente+b", {"holdfwd", "b"}, 20260, 32)
  normalDesp("tras+x (afasta)", {"holdback", "x"}, 20270, 34)
  normalDesp("tras+a (puxa)", {"holdback", "a"}, 20280, 34)
  correnteDesp("x Tesourinha", "x", {20200, 20301, 20302, 20303})
  correnteDesp("y Navalha Comprida", "y", {20210, 20311, 20312, 20313})
  correnteDesp("a Tubo Chicote", "a", {20230, 20321, 20322, 20323})
  correnteDesp("b Piao da Cadeira", "b", {20240, 20331, 20332, 20333})
  desperto("kombo Cobaia (tras+a, y, baixo+b)", function()
    approach(30)
    acao(function() c.vida0 = lifeP2() end)
    press(1, {"holdback", "a"}, 2); need(estadoEm(20280), 14, "20280")
    need(contatoEm(20280), 60, "20280 encostou")
    press(1, {"y"}, 2); need(estadoEm(20341), 20, "20341")
    need(contatoEm(20341), 80, "20341 encostou")
    press(1, {"holddown", "b"}, 2); need(estadoEm(20342), 20, "20342")
    wait(70)
    note(function() return "dano " .. (c.vida0 - lifeP2()) end)
  end)
  desperto("agarrao baixo: Lavagem", function()
    approach(4)
    acao(function() c.vida0 = lifeP2() end)
    press(1, {"holddown", "y"}, 2)
    need(estadoEm(24110), 20, "pegou (24110)")
    need(function() return st1() == 0 end, 300, "terminou", false)
    note(function() return "dano " .. (c.vida0 - lifeP2()) end)
    need(function() return c.vida0 - lifeP2() > 60 end, 1, "a Lavagem bateu (dano > 60)", false)
  end)
  desperto("agarrao de comando: Transplante", function()
    approach(4)
    acao(function() c.vida0 = lifeP2() end)
    press(1, {"k_transplante"}, 2)
    need(estadoEm(24210), 20, "pegou (24210)")
    need(function() return st1() == 0 end, 300, "terminou", false)
    note(function() return "dano " .. (c.vida0 - lifeP2()) end)
    need(function() return c.vida0 - lifeP2() > 60 end, 1, "o Transplante bateu (dano > 60)", false)
  end)
  desperto("super: Sala de Cirurgia (2 estoques)", function()
    approach(40)
    acao(function() com(1, function() setPower(2000); return 0 end); c.vida0 = lifeP2() end)
    wait(3)
    press(1, {"k_cirurgia"}, 3)
    need(estadoEm(23000), 14, "entrou em 23000")
    need(function() return st1() == 0 end, 300, "terminou", false)
    need(function() local v = snap(1); return v.v20 > 0 end, 2, "continua na forma depois do super", false)
    note(function() return "dano " .. (c.vida0 - lifeP2()) .. "; barra " .. snap(1).pow end)
    need(function() return c.vida0 - lifeP2() > 150 end, 1, "o super acertou (dano > 150)", false)
  end)
  desperto("nada do normal: golaco nao sai no despertado", function()
    approach(60)
    acao(function() com(1, function() setPower(2000); return 0 end) end)
    wait(3)
    press(1, {"golaco"}, 3)
    wait(20)
    need(function() local s = st1(); return s ~= 3000 and s ~= 3100 end, 1, "o super do normal nao entrou")
  end)
  else
  if KIT ~= "ck" then
  desperto("kombo Possessao (b, a, x)", function()
    approach(28)
    acao(function() c.vida0 = lifeP2() end)
    press(1, {"b"}, 2)
    need(contatoEm(3420), 60, "3420 encostou")
    press(1, {"a"}, 2); need(estadoEm(348), 20, "348")
    need(contatoEm(348), 80, "348 encostou")
    press(1, {"x"}, 2); need(estadoEm(349), 20, "349")
    wait(70)
    note(function() return "dano " .. (c.vida0 - lifeP2()) end)
  end)
  else  -- CK: Fim de Baile (x, frente + y, b)
  desperto("kombo Fim de Baile (x, frente+y, b)", function()
    approach(28)
    acao(function() c.vida0 = lifeP2() end)
    press(1, {"x"}, 2)
    need(contatoEm(200), 60, "200 encostou")
    press(1, {"holdfwd", "y"}, 2); need(estadoEm(3431), 20, "3431")
    need(contatoEm(3431), 80, "3431 encostou")
    press(1, {"b"}, 2); need(estadoEm(349), 20, "349")
    wait(70)
    note(function() return "dano " .. (c.vida0 - lifeP2()) end)
  end)
  end

  end  -- fim do else (kombos dos outros)

  S("super 1: Chuva de Bebidas (1 estoque)", function()
    approach(80)
    acao(function() com(1, function() setPower(1000); return 0 end); c.vida0 = lifeP2() end)
    wait(3)
    press(1, {"golaco"}, 3)
    need(estadoEm(3000), 14, "entrou em 3000")
    need(function() return st1() == 0 end, 300, "terminou", false)
    wait(70)
    note(function() return "dano " .. (c.vida0 - lifeP2()) .. "; barra " .. snap(1).pow end)
    need(function() return c.vida0 - lifeP2() > 100 end, 1, "a chuva acertou (dano > 100)", false)
    need(function() return snap(1).pow == 0 end, 1, "gastou o estoque", false)
  end)

  if LUTADOR ~= "raiclaven" then
  desperto("super: Saideira Sombria (3100) fica endiabrado do comeco ao fim", function()
    approach(60)
    acao(function() com(1, function() setPower(2000); return 0 end); c.vida0 = lifeP2() end)
    wait(3)
    press(1, {KIT == "ck" and "baile" or "golaco"}, 3)  -- no CK o golaco do Ratao e a Rajada (3000)
    need(estadoEm(3100), 14, "entrou em 3100")
    need(function() local s = snap(1); return s.st == 3100 and s.t > 20 and s.v37 == 1 end, 80, "var(37) = 1 (arte endiabrada) no meio do 3100")
    need(function() return st1() == 0 end, 300, "terminou", false)
    -- forma ate o fim da luta (forma_permanente.py): o super nao encerra mais a forma
    need(function() local v = snap(1); return v.v20 > 0 and v.v37 == 1 end, 2, "continua na forma depois do super (var20 > 0, var37 = 1)", false)
    note(function() local s = snap(1); return "dano " .. (c.vida0 - lifeP2()) .. "; var20=" .. s.v20 .. " var37=" .. s.v37 end)
    need(function() return c.vida0 - lifeP2() > 150 end, 1, "o super acertou (dano > 150)", false)
  end)
  end  -- fim do kit antigo do despertado (todos menos o Raiclaven)

  local function golpeSimples(nome, cmd, est, dist)
    S(nome, function()
      approach(dist)
      acao(function() c.vida0 = lifeP2() end)
      press(1, cmd, 3)
      need(estadoEm(est), 14, "entrou em " .. est)
      need(function() return st1() == 0 end, 200, "terminou", false)
      wait(40)
      note(function() return "dano " .. (c.vida0 - lifeP2()) .. "; P2 estado " .. snap(2).st end)
      need(function() return c.vida0 - lifeP2() > 0 end, 1, "acertou", false)
    end)
  end
  golpeSimples("Passo de Letra (246)", {"golpe_246"}, 246, 40)
  golpeSimples("Mao de Chimpa fraca (1400)", {"golpe_1400"}, 1400, 40)
  golpeSimples("Sola de Varzea fraca (1500)", {"golpe_1500"}, 1500, 40)

  S("super 2: Bando da Varzea (3200, 2 estoques)", function()
    approach(60)
    acao(function() com(1, function() setPower(2000); return 0 end); c.vida0 = lifeP2() end)
    wait(3)
    press(1, {"golpe_3200"}, 3)
    need(estadoEm(3200), 14, "entrou em 3200")
    need(function() return st1() == 0 end, 300, "terminou", false)
    wait(40)
    note(function() return "dano " .. (c.vida0 - lifeP2()) .. "; barra " .. snap(1).pow end)
    need(function() return c.vida0 - lifeP2() > 150 end, 1, "o super acertou (dano > 150)", false)
  end)

  S("cancelar o 2o golpe da corrente em especial (garrafada)", function()
    approach(28)
    press(1, {"x"}, 2); need(contatoEm(200), 60, "200 encostou")
    press(1, {"x"}, 2); need(estadoEm(301), 20, "301")
    need(contatoEm(301), 60, "301 encostou")
    press(1, {"garrafa_x"}, 2)
    need(estadoEm(1600), 15, "cancelou 301 em 1600")
  end)

  if KIT == "ck" then  -- golpes que so o CK tem
    desperto("super: Baile da Esquina pelo comando proprio (tras, frente, baixo + x+y)", function()
      approach(60)
      acao(function() com(1, function() setPower(2000); return 0 end); c.vida0 = lifeP2() end)
      wait(3)
      press(1, {"baile"}, 3)
      need(estadoEm(3100), 14, "entrou em 3100")
      need(function() return st1() == 0 end, 300, "terminou", false)
      note(function() return "dano " .. (c.vida0 - lifeP2()) end)
      need(function() return c.vida0 - lifeP2() > 150 end, 1, "o super acertou (dano > 150)", false)
    end)
    desperto("Baile da Esquina nao encerra o Ratao (var(20) continua ligado)", function()
      approach(60)
      acao(function() com(1, function() setPower(2000); return 0 end) end)
      wait(3)
      press(1, {"baile"}, 3)
      need(estadoEm(3100), 14, "entrou em 3100")
      need(function() local s = snap(1); return s.st == 3100 and s.t > 20 and s.v20 > 0 end, 80, "var(20) > 0 no meio do 3100")
      need(function() return st1() == 0 end, 300, "terminou", false)
      need(function() return snap(1).v20 > 0 end, 1, "continua no Ratao depois do Baile", false)
      need(function() return auraN(1) == 3 end, 1, "a aura do Ratao segue inteira depois do Baile (3 camadas)", false)
    end)
    desperto("Rajada da Esquina no Ratao (golaco entra em 3000, nao no Baile)", function()
      approach(80)
      acao(function() com(1, function() setPower(1000); return 0 end); c.vida0 = lifeP2() end)
      wait(3)
      press(1, {"golaco"}, 3)
      need(estadoEm(3000), 14, "entrou em 3000")
      need(function() return st1() == 0 end, 300, "terminou", false)
      wait(70)
      note(function() return "dano " .. (c.vida0 - lifeP2()) end)
      need(function() return c.vida0 - lifeP2() > 100 end, 1, "a rajada acertou (dano > 100)", false)
    end)
    S("Encosta na Parede: no 344, frente + b com o role_b junto sai o 345 (nao o Gingado)", function()
      approach(28)
      press(1, {"golpe_201"}, 2)
      need(contatoEm(201), 60, "201 encostou")
      press(1, {"y"}, 2); need(estadoEm(344), 20, "344")
      need(contatoEm(344), 80, "344 encostou")
      press(1, {"holdfwd", "b", "role_b"}, 2)
      need(estadoEm(345), 20, "foi para 345", false)
    end)
    S("Tragada no ar nao trava o Bone Voador", function()
      approach(120)
      press(1, {"bola_fraca"}, 2)
      need(estadoEm(1000), 12, "entrou em 1000")
      need(function() return st1() == 0 and snap(1).proj > 0 end, 120, "voltou ao 0 com a nuvem no ar")
      press(1, {"garrafa_x"}, 2)
      need(estadoEm(1600), 15, "entrou em 1600 com a nuvem no ar", false)
    end)
    S("Contragolpe (caneta_x) sem apanhar: guarda baixa e volta", function()
      approach(60)
      press(1, {"caneta_x"}, 2)
      need(estadoEm(1300), 12, "entrou em 1300")
      need(function() return st1() == 0 end, 200, "voltou ao 0", false)
    end)
    S("Contragolpe: apanhou na janela, responde com o cruzado (1310)", function()
      approach(28)
      acao(function() c.vida0 = lifeP2(); c.vida1 = snap(1).life end)
      press(1, {"caneta_x"}, 2)
      need(estadoEm(1300), 12, "entrou em 1300")
      wait(4)
      press(2, {"x"}, 3)
      need(estadoEm(1310), 40, "aparou o soco e foi para 1310", false)
      wait(70)
      note(function() return "dano no P2 " .. (c.vida0 - lifeP2()) .. "; dano no P1 " .. (c.vida1 - snap(1).life) end)
      need(function() return c.vida0 - lifeP2() > 0 end, 1, "o cruzado acertou", false)
    end)
    if LUTADOR == "gbzin" then  -- ficha do Gbzin: no lugar do Pendulo e do Bone Voador do CK
      S("Rolo de Feno (compasso_a): rola, derruba quem esta de pe e volta", function()
        approach(60)
        acao(function() c.vida0 = lifeP2() end)
        press(1, {"compasso_a"}, 2)
        need(estadoEm(1100), 12, "entrou em 1100")
        need(function() local s = snap(2).st; return s >= 5070 and s <= 5110 end, 60, "o P2 caiu (rasteira)", false)
        need(function() return st1() == 0 end, 200, "voltou ao 0", false)
        note(function() return "dano " .. (c.vida0 - lifeP2()) end)
      end)
      S("Gancho do Pastor forte (garrafa_y): prende e puxa o P2 para perto", function()
        approach(170)
        acao(function() c.d0 = snap(1).d end)
        press(1, {"garrafa_y"}, 2)
        need(estadoEm(1601), 15, "entrou em 1601")
        need(function() return snap(2).st >= 5000 and snap(2).st < 5200 end, 90, "o gancho pegou")
        wait(26)
        note(function() return "distancia antes " .. c.d0 .. ", depois " .. snap(1).d end)
        need(function() return snap(1).d < c.d0 - 60 end, 1, "o P2 veio para perto (mais de 60 px)", false)
      end)
      S("Cajado no Chao forte (golpe_1501): a onda pega de longe", function()
        approach(120)
        acao(function() c.vida0 = lifeP2() end)
        press(1, {"golpe_1501"}, 2)
        need(estadoEm(1501), 15, "entrou em 1501")
        need(function() return snap(1).proj > 0 end, 30, "a onda saiu")
        wait(50)
        note(function() return "dano " .. (c.vida0 - lifeP2()) end)
        need(function() return c.vida0 - lifeP2() > 0 end, 1, "a onda acertou", false)
      end)
      desperto("Puxao das Maos (sombra_x): as maos puxam de longe", function()
        approach(170)
        acao(function() c.d0 = snap(1).d end)
        press(1, {"sombra_x"}, 2)
        need(estadoEm(3400), 15, "entrou em 3400")
        need(function() return snap(2).st >= 5000 and snap(2).st < 5200 end, 90, "as maos pegaram")
        wait(30)
        note(function() return "distancia antes " .. c.d0 .. ", depois " .. snap(1).d end)
        need(function() return snap(1).d < c.d0 - 60 end, 1, "o P2 veio para perto (mais de 60 px)", false)
      end)
      desperto("Mao do Pastor (sombra_a): a mao empurra para longe", function()
        approach(80)
        acao(function() c.d0 = snap(1).d; c.vida0 = lifeP2() end)
        press(1, {"sombra_a"}, 2)
        need(estadoEm(3402), 15, "entrou em 3402")
        need(function() return snap(2).st >= 5000 and snap(2).st < 5200 end, 90, "a mao pegou")
        wait(30)
        note(function() return "distancia antes " .. c.d0 .. ", depois " .. snap(1).d .. "; dano " .. (c.vida0 - lifeP2()) end)
        need(function() return snap(1).d > c.d0 + 40 end, 1, "o P2 foi para longe (mais de 40 px)", false)
      end)
    else
      S("Pendulo (compasso_a): balanca e volta", function()
        approach(60)
        press(1, {"compasso_a"}, 2)
        need(estadoEm(1100), 12, "entrou em 1100")
        need(function() return st1() == 0 end, 200, "voltou ao 0", false)
      end)
      S("Pendulo: x no meio sai com o direto (1110)", function()
        approach(28)
        acao(function() c.vida0 = lifeP2() end)
        press(1, {"compasso_a"}, 2)
        need(estadoEm(1100), 12, "entrou em 1100")
        wait(10)
        press(1, {"x"}, 2)
        need(estadoEm(1110), 20, "saiu com o direto (1110)", false)
        wait(60)
        note(function() return "dano " .. (c.vida0 - lifeP2()) end)
        need(function() return c.vida0 - lifeP2() > 0 end, 1, "o direto acertou", false)
      end)
    end
  end

  -- ================================================================ PARRY (docs/parry.md): todos os lutadores
  -- O P2 (Hazak) bate: jab em pe (x) ou chute agachado (agacha + a); o P1 entra no parry 1 tick depois e pega o golpe
  -- dentro da janela de 4 ticks. Parry certo: o P1 vai para o acertou e o P2 fica aberto (762) por 20 ticks.
  local function T(name, build) if FILTRO == "" or string.find(name, FILTRO, 1, true) then scenarios[#scenarios + 1] = {name = name, build = build} end end
  local function parry(nome, cmd, postura, acertou, baixo, pega, depois)
    T("PARRY " .. nome, function()
      approach(30)
      if baixo then press(2, {"holddown", "agacha"}, 600); wait(12) end
      acao(function() c.vida0 = lifeP2(); c.vida1 = snap(1).life; c.ok = false; c.aberto = 0; c.t762 = nil end)
      press(2, {baixo and "a" or "x"}, 3)
      press(1, {cmd}, 2)
      need(function() local s = st1(); return s == postura or s == acertou end, 4, "entrou no parry (" .. postura .. ")")
      if depois == "x" then
        need(estadoEm(acertou), 12, "acertou o parry (" .. acertou .. ")")
        need(function() return snap(2).st == 762 end, 6, "P2 aberto (762)")
        -- quem foi aparado embaixo fica aberto agachado (762 mantem o tipo): o castigo e o soco agachado
        press(1, baixo and {"holddown", "x"} or {"x"}, 2)
        need(function() return c.vida0 - lifeP2() > 0 end, 30, "o soco" .. (baixo and " agachado" or "") .. " depois do parry acertou o P2 aberto")
        need(function() return snap(1).life == c.vida1 end, 1, "o P1 nao levou dano", false)
        return
      end
      local ate
      add(function()
        ate = ate or (clock() + 60)
        local a, b = snap(1), snap(2)
        if a.st == acertou then c.ok = true end
        if b.st == 762 then c.aberto = c.aberto + 1 end
        return clock() >= ate
      end)
      note(function() return "acertou: " .. tostring(c.ok) .. "; P2 aberto por " .. c.aberto .. " ticks; dano no P1 " .. (c.vida1 - snap(1).life) .. "; P1 estado " .. st1() .. ", P2 estado " .. snap(2).st end)
      if pega then
        need(function() return c.ok and snap(1).life == c.vida1 end, 1, "pegou o golpe sem levar dano", false)
        need(function() return c.aberto >= 18 and c.aberto <= 23 end, 1, "P2 ficou aberto uns 20 ticks", false)
        need(function() return snap(2).ctrl and snap(1).ctrl end, 90, "sem apertar nada, ninguem fica travado", false)
      else
        need(function() return (not c.ok) and snap(1).life < c.vida1 end, 1, "o parry errado nao pega: o P1 levou o golpe", false)
      end
    end)
  end
  parry("em cima (F + c) pega o jab em pe", "parry", 760, 761, false, true)
  parry("em cima, depois soco: pune", "parry", 760, 761, false, true, "x")
  parry("embaixo (D + c) pega o chute agachado", "parry_baixo", 764, 765, true, true)
  parry("embaixo, depois soco: pune", "parry_baixo", 764, 765, true, true, "x")
  parry("em cima NAO pega o chute agachado", "parry", 760, 761, true, false)
  parry("embaixo NAO pega o jab em pe", "parry_baixo", 764, 765, false, false)

  -- ================================================================ HAZAK (so quando o P1 e o hazaki)
  -- Os roteiros acima ficam desligados para ele (S() nao registra) e os de baixo so entram para ele: a lista dos
  -- outros lutadores nao muda. Golpes e numeros em ferramentas/hazaki_golpes.py.
  ativo = (LUTADOR == "hazaki")
  -- janela 40: o jab duplo (301) so continua depois do 2o jab
  corrente("x (jab, jab duplo, cutucao, tapa)", "x", {200, 200}, {301, 302, 303}, 28, 40)
  corrente("y perto (cotovelo)", "y", {215, 215}, {311, 312, 313}, 5)
  corrente("b perto (joelho)", "b", {245, 245}, {331, 332, 333}, 5)
  corrente("y (soco reto, cruzado, cotovelada, punho curto)", "y", {210, 210}, {311, 312, 313})
  corrente("a (chute baixo, cintura, alto, tesoura)", "a", {230, 230}, {321, 322, 323})
  corrente("b (lateral, giratorio, gancho, machado)", "b", {240, 240}, {331, 332, 333})
  S("corrente x contra defesa (nao pode sair o finalizador)", function()
    approach(28)
    press(1, {"x"}, 2)
    need(contatoEm(200), 60, "200 encostou")
    press(1, {"x"}, 2); need(estadoEm(301), 20, "301")
    need(contatoEm(301), 60, "301 encostou")
    press(1, {"x"}, 2); need(estadoEm(302), 40, "302")
    need(contatoEm(302), 60, "302 encostou")
    add(function() held[1].v10 = clock() + 40; return true end)
    press(1, {"x"}, 2); wait(15)
    note(function() return "estado " .. st1() .. ", v10=" .. snap(1).v10 .. ", vida P2 " .. lifeP2() end)
    need(function() return st1() ~= 303 end, 1, "finalizador NAO saiu com acertos abaixo do limite", false)
  end)
  kombo("1 Bom Dia, Vizinho", {"golpe_246"}, {{de = 246, botoes = {"a"}, para = 340}, {de = 340, botoes = {"b"}, para = 341}})
  kombo("2 Rasteira de Calcada", {"x"}, {{de = 200, botoes = {"holddown", "a"}, para = 342}, {de = 342, botoes = {"b"}, para = 343}})
  kombo("3 Sai Daqui", {"golpe_201"}, {{de = 201, botoes = {"y"}, para = 344}, {de = 344, botoes = {"holdfwd", "y"}, para = 345}})
  kombo("4 Sobe, Mentiroso", {"a"}, {{de = 230, botoes = {"b"}, para = 346}, {de = 346, botoes = {"holddown", "y"}, para = 347}})

  -- #45 (2026-11-15): os agarrões do Hazak viraram sequência de porrada (5 pancadas antes do final), mais longos
  S("agarrao Cutucao Sacana (bf_y)", function()
    approach(8)
    acao(function() c.vida0 = lifeP2() end)
    press(1, {"bf_y"}, 2)
    need(estadoEm(831), 12, "831 pegou")
    need(function() return lifeP2() < c.vida0 end, 80, "1o cutucao tirou vida")
    note(function() return "apos o 1o cutucao: dano " .. (c.vida0 - lifeP2()) .. ", P2 estado " .. snap(2).st end)
    need(function() return st1() ~= 831 end, 240, "saiu do 831", false)
    wait(25)
    note(function() return "dano total: " .. (c.vida0 - lifeP2()) .. "; P2 estado " .. snap(2).st .. "; P1 estado " .. st1() end)
    need(function() return c.vida0 - lifeP2() >= 140 end, 1, "dano total >= 140", false)
    need(livre, 200, "P1 voltou ao controle", false)
  end)
  S("agarrao Cutucao Sacana: longe nao pega", function()
    press(1, {"bf_y"}, 2)
    wait(4)
    note(function() return "estado " .. st1() .. " distancia " .. snap(1).d end)
    need(function() return st1() ~= 830 and st1() ~= 831 end, 1, "nao entrou (precisa estar colado)", false)
  end)
  S("escape do agarrao Cutucao Sacana", function()
    approach(8)
    acao(function() c.vida0 = lifeP2() end)
    press(1, {"bf_y"}, 2)
    need(estadoEm(831), 12, "831 pegou")
    wait(2)
    press(2, {"y"}, 3)
    wait(60)
    -- so nota (como no roteiro do Pengaro): preso no 832 o P2 roda o estado do P1 e o [Statedef -1] dele, onde o robo
    -- injeta o botao, nao roda. O escape com y/b so da para conferir com controle de verdade.
    note(function() return "P1 estado " .. st1() .. ", P2 estado " .. snap(2).st .. ", dano " .. (c.vida0 - lifeP2()) .. " (escapou se o dano e 0)" end)
  end)
  S("agarrao agachado Puxa a Perna", function()
    approach(5)
    press(2, {"holddown", "agacha"}, 400)
    wait(10)
    note(function() return "P2 estado " .. snap(2).st .. " (11 = agachado)" end)
    acao(function() c.vida0 = lifeP2(); local a, b = snap(1), snap(2); log(string.format("  antes: d=%d P2 st=%d tipo=%s P1 ctrl=%s tipo=%s", a.d, b.st, tostring(b.stt), tostring(a.ctrl), tostring(a.stt))) end)
    add(function()
      if snap(2).st == 12 then held[1].holddown = clock() + 2; held[1].y = clock() + 2; return true end
      return false
    end)
    wait(6)
    need(function() local s = st1(); return s == 840 or s == 841 end, 12, "840/841")
    need(estadoEm(841), 12, "841 pegou")
    need(function() return st1() ~= 841 end, 240, "saiu do 841", false)
    wait(25)
    note(function() return "dano: " .. (c.vida0 - lifeP2()) .. "; P2 estado " .. snap(2).st end)
    need(function() return c.vida0 - lifeP2() >= 100 end, 1, "dano >= 100", false)
  end)
  agarraoMK(false)
  agarraoMK(true)

  local function projetilH(nome, cmd, dist, esperado)
    S("projetil " .. nome, function()
      approach(dist)
      acao(function() c.vida0 = lifeP2() end)
      press(1, {cmd}, 2)
      need(estadoEm(esperado), 12, "entrou em " .. esperado)
      need(function() return snap(1).proj > 0 end, 70, "projetil na tela", false)
      wait(130)
      note(function() return "dano: " .. (c.vida0 - lifeP2()) .. "; dist " .. snap(1).d end)
      need(function() return c.vida0 - lifeP2() > 0 end, 1, "o projetil acertou", false)
    end)
  end
  projetilH("Pedra no soco (df_x)", "df_x", 120, 1000)
  projetilH("Pedra no chute (df_y)", "df_y", 160, 1001)
  projetilH("Bola de ki (fb_x)", "fb_x", 120, 1600)
  projetilH("Bola de ki carregada (fb_y)", "fb_y", 175, 1601)
  S("2o projetil recusado com um na tela", function()
    approach(182)  -- a bola de ki (4,5 px por tick) ainda esta no ar quando ele volta ao controle
    press(1, {"fb_x"}, 2)
    need(estadoEm(1600), 12, "entrou em 1600")
    need(function() return snap(1).proj > 0 end, 70, "projetil na tela")
    -- aperta no mesmo tick em que ele volta ao controle (a bola acerta o P2 poucos ticks depois)
    need(function()
      local s, o = snap(1), snap(2)
      if s.st == 0 and s.ctrl then held[1].fb_x = clock() + 2; held[1].df_x = clock() + 2; return true end
      pendingPos[2] = o.x + (o.x > s.x and 3 or -3)  -- P2 recua junto com a bola para ela seguir no ar
    end, 60, "P1 livre com o projetil na tela")
    wait(3)
    note(function() local s = snap(1); return "estado " .. s.st .. ", projeteis " .. s.proj end)
    need(function() local s = snap(1); return s.st ~= 1600 and s.st ~= 1000 and s.proj > 0 end, 1, "a 2a bola de ki (e a pedra) NAO sairam", false)
  end)

  role("Rolada de Tatame (a)", "bf_a", 1700)
  role("Rolada de Tatame e chute (b)", "bf_b", 1701)
  S("Rolada de Tatame no CANTO (a): fica na frente, virado", function()
    add(function() pendingPos[2] = 560; return true end)
    wait(6)
    add(function() pendingPos[1] = snap(2).x - 45; return true end)
    wait(6)
    acao(function() local s = snap(1); c.x1 = s.x; c.fa = s.fa; log(string.format("  P1 x %.0f, P2 x %.0f (canto), borda frente do P1 %.0f", s.x, snap(2).x, s.borda)) end)
    press(1, {"bf_a"}, 2)
    need(estadoEm(1700), 12, "entrou em 1700")
    need(function() return st1() == 0 end, 200, "terminou", false)
    note(function() local a, b = snap(1), snap(2); return string.format("depois: P1 x %.0f, P2 x %.0f, facing %d (antes %d)", a.x, b.x, a.fa, c.fa) end)
    need(function() local a, b = snap(1), snap(2); return a.fa == c.fa and a.x < b.x end, 1, "ficou na FRENTE do P2, virado, sem atravessar a parede", false)
  end)

  golpeSimples("Ascensao de Faixa fraca (fd_x)", {"fd_x"}, 1200, 10)
  golpeSimples("Ascensao de Faixa forte (fd_y)", {"fd_y"}, 1201, 10)
  golpeSimples("Giro de Garagem fraco (df_a)", {"df_a"}, 1300, 60)
  golpeSimples("Giro de Garagem forte (df_b)", {"df_b"}, 1301, 90)
  golpeSimples("Corte de Base fraco (db_a)", {"db_a"}, 1400, 40)
  golpeSimples("Corte de Base forte (db_b)", {"db_b"}, 1401, 50)
  golpeSimples("Pega Bolado fraco (bd_a)", {"bd_a"}, 1500, 70)
  golpeSimples("Pega Bolado forte (bd_b)", {"bd_b"}, 1501, 130)
  golpeSimples("Machado de Dojo por cima (246)", {"golpe_246"}, 246, 40)
  golpeSimples("Cotovelo de Faixa (216)", {"golpe_216"}, 216, 20)
  golpeSimples("rasteira (baixo + b)", {"holddown", "b"}, 440, 28)
  golpeSimples("joelhada subindo (baixo + y)", {"holddown", "y"}, 410, 8)

  S("Guarda de Aco (db_x): o P2 bate e leva a resposta", function()
    approach(28)
    acao(function() c.vida0 = lifeP2(); c.vida1 = snap(1).life end)
    press(1, {"db_x"}, 2)
    need(estadoEm(1100), 12, "entrou em 1100")
    press(2, {"x"}, 3)
    need(estadoEm(1102), 40, "reverteu o jab do P2 (1102)", false)
    wait(70)
    note(function() return "dano no P2: " .. (c.vida0 - lifeP2()) .. "; dano no P1: " .. (c.vida1 - snap(1).life) end)
    need(function() return c.vida0 - lifeP2() > 0 and snap(1).life == c.vida1 end, 1, "a resposta acertou e o P1 nao tomou dano", false)
  end)
  S("Guarda de Aco no vazio: nada acontece e volta", function()
    approach(60)
    press(1, {"db_x"}, 2)
    need(estadoEm(1100), 12, "entrou em 1100")
    need(function() return st1() == 0 end, 80, "voltou ao 0 sem responder", false)
  end)

  S("super 1: Faixa no Asfalto (bfd_a, 1 estoque)", function()
    approach(28)
    acao(function() com(1, function() setPower(1000); return 0 end); c.vida0 = lifeP2() end)
    wait(3)
    press(1, {"bfd_a"}, 3)
    need(estadoEm(3000), 14, "entrou em 3000")
    need(estadoEm(3001), 120, "rajada (3001)", false)
    need(estadoEm(3002), 120, "subiu chutando (3002)", false)
    need(estadoEm(3003), 120, "machado no pouso (3003)", false)
    need(function() return st1() == 0 end, 300, "terminou", false)
    wait(70)
    note(function() return "dano " .. (c.vida0 - lifeP2()) .. "; barra " .. snap(1).pow end)
    need(function() return c.vida0 - lifeP2() > 100 end, 1, "o super acertou (dano > 100)", false)
    need(function() return snap(1).pow < 1000 end, 1, "gastou o estoque", false)
  end)
  S("super 1 sem barra: nao sai", function()
    approach(28)
    acao(function() com(1, function() setPower(0); return 0 end) end)
    wait(3)
    add(function() held[1].bfd_a = clock() + 2; return true end)
    wait(8)
    need(function() return st1() ~= 3000 end, 1, "nao entrou em 3000 sem estoque", false)
  end)
  S("super 2: Rapidinho da Quebrada (bfd_x, 2 estoques)", function()
    approach(60)
    acao(function() com(1, function() setPower(2000); return 0 end); c.vida0 = lifeP2() end)
    wait(3)
    press(1, {"bfd_x"}, 3)
    need(estadoEm(3200), 14, "entrou em 3200")
    need(estadoEm(3201), 120, "1a passagem (3201)", false)
    need(estadoEm(3202), 200, "fechou com a voadora (3202)", false)
    need(function() return st1() == 0 end, 300, "terminou", false)
    wait(60)
    note(function() return "dano " .. (c.vida0 - lifeP2()) .. "; barra " .. snap(1).pow end)
    need(function() return c.vida0 - lifeP2() > 150 end, 1, "o super acertou (dano > 150)", false)
  end)

  S("cancelar o 2o golpe da corrente em especial (Pedra)", function()
    approach(28)
    press(1, {"x"}, 2); need(contatoEm(200), 60, "200 encostou")
    press(1, {"x"}, 2); need(estadoEm(301), 20, "301")
    need(contatoEm(301), 60, "301 encostou")
    press(1, {"df_x"}, 2)
    need(estadoEm(1000), 15, "cancelou 301 em 1000")
  end)

  -- ---- defesa de verdade (o P2 e o Hazak com T_defende): entra na guarda do motor e segura para tras
  local function p2defende(agachado)
    press(2, agachado and {"holddown", "agacha", "holdback", "defende"} or {"holdback", "defende"}, 900)
    wait(12)
    note(function() return "P2 estado " .. snap(2).st .. " tipo " .. tostring(snap(2).stt) end)
    acao(function() c.vida0 = lifeP2(); c.defendeu = false end)
  end
  -- vigia n ticks: anota se o P2 passou por um estado de golpe defendido (150 a 155)
  local function espia(n)
    local ate
    add(function()
      ate = ate or (clock() + n)
      local s = snap(2).st
      if s >= 150 and s <= 155 then c.defendeu = true end
      return clock() >= ate
    end)
  end
  local function seDefendeu() return "P2 defendeu: " .. tostring(c.defendeu) .. "; dano " .. (c.vida0 - lifeP2()) .. "; P2 estado " .. snap(2).st end
  S("corrente x contra DEFESA DE VERDADE (P2 em guarda): o finalizador nao sai", function()
    approach(28)
    p2defende(false)
    press(1, {"x"}, 2)
    need(contatoEm(200), 60, "200 encostou")
    espia(3)
    press(1, {"x"}, 2); need(estadoEm(301), 20, "301")
    need(contatoEm(301), 60, "301 encostou")
    espia(3)
    press(1, {"x"}, 2); need(estadoEm(302), 40, "302")
    need(contatoEm(302), 60, "302 encostou")
    espia(3)
    press(1, {"x"}, 2); wait(15)
    note(function() return "estado " .. st1() .. ", v10=" .. snap(1).v10 .. "; " .. seDefendeu() end)
    need(function() return c.defendeu and c.vida0 == lifeP2() end, 1, "os golpes foram DEFENDIDOS (sem dano)", false)
    need(function() return st1() ~= 303 end, 1, "finalizador NAO saiu com os golpes defendidos", false)
  end)
  S("Machado por cima (246) contra defesa AGACHADA: fura", function()
    approach(40)
    p2defende(true)
    press(1, {"golpe_246"}, 2)
    need(estadoEm(246), 12, "entrou em 246")
    espia(50)
    note(seDefendeu)
    need(function() return c.vida0 - lifeP2() > 20 and not c.defendeu end, 1, "o por cima acertou quem defendia agachado", false)
  end)
  S("Machado por cima (246) contra defesa EM PE: defende", function()
    approach(40)
    p2defende(false)
    press(1, {"golpe_246"}, 2)
    need(estadoEm(246), 12, "entrou em 246")
    espia(50)
    note(seDefendeu)
    need(function() return c.vida0 == lifeP2() and c.defendeu end, 1, "em pe o por cima foi defendido", false)
  end)
  S("Pedra (df_x) contra defesa EM PE: defende", function()
    approach(100)
    p2defende(false)
    press(1, {"df_x"}, 2)
    need(estadoEm(1000), 12, "entrou em 1000")
    espia(90)
    note(seDefendeu)
    need(function() return c.vida0 - lifeP2() <= 10 and c.defendeu end, 1, "a pedra foi defendida (so o dano de raspao)", false)
  end)
  S("Bola de ki (fb_x) contra defesa AGACHADA: defende", function()
    approach(100)
    p2defende(true)
    press(1, {"fb_x"}, 2)
    need(estadoEm(1600), 12, "entrou em 1600")
    espia(100)
    note(seDefendeu)
    need(function() return c.vida0 - lifeP2() <= 10 and c.defendeu end, 1, "agachado a bola de ki foi defendida", false)
  end)
  S("Pega Bolado forte (bd_b) DEFENDIDO: cai no 1503 (erra feio)", function()
    approach(130)
    p2defende(false)
    press(1, {"bd_b"}, 2)
    need(estadoEm(1501), 12, "entrou em 1501")
    need(estadoEm(1503), 120, "defendido, pousou no 1503", false)
    note(seDefendeu)
  end)
  local function guardaContraBaixo(nome, cmd, est, reverte)
    S(nome, function()
      approach(28)
      press(2, {"holddown", "agacha"}, 600)
      wait(12)
      acao(function() c.vida0 = lifeP2(); c.vida1 = snap(1).life; c.resp = false end)
      press(1, {cmd}, 2)
      need(estadoEm(est), 12, "entrou em " .. est)
      press(2, {"a"}, 3)
      local ate
      add(function()
        ate = ate or (clock() + 60)
        if st1() == est + 2 then c.resp = true end
        return clock() >= ate
      end)
      note(function() return "respondeu: " .. tostring(c.resp) .. "; dano no P2 " .. (c.vida0 - lifeP2()) .. "; dano no P1 " .. (c.vida1 - snap(1).life) end)
      if reverte then
        need(function() return c.resp and snap(1).life == c.vida1 end, 1, "reverteu o chute na canela do P2 agachado", false)
      else
        need(function() return (not c.resp) and snap(1).life < c.vida1 end, 1, "o x NAO pega golpe baixo: o P1 levou o chute na canela", false)
      end
    end)
  end
  guardaContraBaixo("Guarda de Aco y (db_y) contra golpe baixo: reverte", "db_y", 1101, true)
  guardaContraBaixo("Guarda de Aco x (db_x) contra golpe baixo: nao reverte", "db_x", 1100, false)

  -- ---- Diabo Loiro (issue #44, ferramentas/diabo_loiro.py)
  S("Diabo Loiro: x + y com a barra cheia faz a cena da patroa e transforma", function()
    approach(60)
    acao(function() com(1, function() setPower(3000); return 0 end); c.d0 = snap(1).d end)
    wait(3)
    press(1, {"despertar"}, 3)
    need(estadoEm(2000), 14, "entrou em 2000")
    need(function() return com(1, function() return numExplod(7450) end) > 0 end, 60, "a patroa chega", false)
    need(function() return com(1, function() return numExplod(7451) end) > 0 end, 60, "a patroa faz que sim", false)
    need(function() return snap(1).v20 > 0 end, 120, "virou o Diabo (var20 > 0)")
    need(function() return snap(1).v37 == 1 end, 3, "arte do Diabo ligada (var37 = 1)", false)
    need(function() return st1() ~= 2000 end, 80, "a cena terminou", false)
    wait(30)
    note(function() local s = snap(1); return "var20=" .. s.v20 .. " power=" .. s.pow .. " camadas da aura " .. auraN(1) end)
    need(function() return snap(1).pow == 0 end, 1, "gastou a barra toda", false)
    -- 4 camadas desde a #51: asas abertas, brasa no chao, asas meio fechadas e fechadas (o alfa escolhe qual aparece)
    need(function() return auraN(1) == 4 end, 1, "as 4 camadas da aura (asas, brasa no chao, asas meio e fechadas) vivas", false)
    need(livre, 30, "P1 livre depois da cena", false)
  end)
  S("Diabo Loiro SEM barra cheia (2 estoques) nao transforma", function()
    approach(60)
    acao(function() com(1, function() setPower(2000); return 0 end) end)
    wait(3)
    press(1, {"despertar"}, 3)
    wait(14)
    need(function() return st1() ~= 2000 end, 1, "nao entrou no 2000", false)
  end)
  local function diabo(nome, build)
    S("[Diabo Loiro] " .. nome, function()
      add(function() held[1].desperto = clock() + 3; return true end)
      wait(4)
      build()
    end)
  end
  diabo("Rajadona de Ki das Trevas (fb_x, 1 estoque)", function()
    approach(150)
    acao(function() com(1, function() setPower(1000); return 0 end); c.vida0 = lifeP2() end)
    wait(3)
    acao(function() setAccel(1) end)  -- acelerado, o raio demora a acertar e o dano varia de rodada para rodada
    press(1, {"fb_x"}, 3)
    need(estadoEm(1650), 14, "entrou em 1650")
    need(function() return snap(1).proj > 0 end, 70, "o raio saiu", false)
    need(function() return st1() ~= 1650 end, 200, "acabou", false)
    wait(20)
    acao(function() setAccel(@ACCEL@) end)
    note(function() return "dano " .. (c.vida0 - lifeP2()) .. "; barra " .. snap(1).pow end)
    -- o 1º contato varia uns 15 tiques de rodada para rodada (robô 25/11: 105 a 118) e o raio some no mesmo tique, então
    -- saem de 9 a 12 acertos (225 a 300 de dano, 25 cada). 200 = 8 acertos: pega raio que parou de acertar sem falso alarme.
    need(function() return c.vida0 - lifeP2() >= 200 end, 1, "o raio acertou a maioria dos 12 (dano >= 200)", false)
    need(function() return snap(1).pow < 1000 end, 1, "gastou o estoque", false)
    need(livre, 60, "P1 voltou ao controle", false)
  end)
  diabo("Rajadona contra DEFESA: o P2 segura e so toma o desgaste", function()
    approach(150)
    acao(function() com(1, function() setPower(1000); return 0 end) end)
    p2defende(false)
    acao(function() setAccel(1) end)
    press(1, {"fb_x"}, 3)
    need(estadoEm(1650), 14, "entrou em 1650")
    espia(190)
    acao(function() setAccel(@ACCEL@) end)
    note(seDefendeu)
    need(function() local d = c.vida0 - lifeP2(); return c.defendeu and d > 0 and d < 120 end, 1, "defendeu o raio e tomou so desgaste (0 < dano < 120)", false)
    add(function() held[2] = {}; return true end)
  end)
  -- Cobrança do Diabo (#44, no lugar do Chapéu Bumerangue): investida em brasa, tira 150 de barra de quem apanha
  diabo("Cobranca do Diabo (df_a): desliza, bate e cobra 150 de barra", function()
    approach(80)
    acao(function()
      com(1, function() setPower(0); return 0 end); com(2, function() setPower(1000); return 0 end)
      c.vida0 = lifeP2(); c.x0 = snap(1).x
    end)
    wait(3)
    press(1, {"df_a"}, 2)
    need(estadoEm(1660), 14, "entrou em 1660 (e nao no Giro de Garagem)")
    need(function() return snap(1).mh > 0 end, 40, "a ombrada acertou", false)
    need(function() return st1() ~= 1660 end, 90, "acabou", false)
    note(function() return "dano " .. (c.vida0 - lifeP2()) .. "; andou " .. math.floor(math.abs(snap(1).x - c.x0)) .. "; barra P1 " .. snap(1).pow .. " P2 " .. snap(2).pow end)
    need(function() return c.vida0 - lifeP2() >= 60 end, 1, "dano >= 60", false)
    need(function() return snap(2).pow <= 950 and snap(1).pow >= 150 end, 1, "cobrou a barra (P2 perdeu, P1 ganhou >= 150)", false)
    need(livre, 60, "P1 voltou ao controle", false)
  end)
  diabo("Cobranca do Diabo forte (df_b): vai mais longe e derruba", function()
    approach(120)
    acao(function() c.vida0 = lifeP2(); c.x0 = snap(1).x end)
    wait(3)
    press(1, {"df_b"}, 2)
    need(estadoEm(1661), 14, "entrou em 1661")
    need(function() return snap(1).mh > 0 end, 40, "acertou de longe", false)
    need(function() local s = snap(2); return s.st >= 5050 and s.st < 5200 end, 40, "o P2 caiu", false)
    need(function() return st1() ~= 1661 end, 90, "acabou", false)
    need(livre, 90, "P1 voltou ao controle", false)
  end)
  -- Diabo demônio sem maleta (#47): golpes próprios nos estados 4200-4699; os golpes do Hazak ficam travados na forma
  -- golpes do demonio que estao no .cns (testar_pengaro.py): o golpe sem arte ainda nao entra e o roteiro dele pula
  local DEMONIO = {}
  for _, n in ipairs({@DEMONIO@}) do DEMONIO[n] = true end
  local function diaboD(est, nome, build) if DEMONIO[est] then diabo(nome, build) end end
  local function demonio(nome, botoes, est, dist)
    if not DEMONIO[est] then return end
    diabo("demonio: " .. nome, function()
      approach(dist)
      acao(function() c.vida0 = lifeP2() end)
      press(1, botoes, 3)
      need(estadoEm(est), 14, "entrou em " .. est)
      need(function() return snap(1).mh > 0 end, 40, "acertou", false)
      need(livre, 90, "P1 voltou ao controle", false)
      note(function() return "dano " .. (c.vida0 - lifeP2()) .. "; P2 estado " .. snap(2).st end)
    end)
  end
  demonio("Arranhao (x)", {"x"}, 4200, 40)
  demonio("Garra Cruzada (y)", {"y"}, 4201, 40)
  demonio("Joelhada Selvagem (a)", {"a"}, 4202, 30)
  demonio("Coice com Garra (b)", {"b"}, 4203, 40)
  demonio("Arranhao Baixo (baixo+x)", {"holddown", "x"}, 4400, 34)
  demonio("Garra Subindo (baixo+y), colado", {"holddown", "y"}, 4401, 8)
  demonio("Rabo Rasteiro (baixo+a)", {"holddown", "a"}, 4402, 30)
  demonio("Varrida de Garras (baixo+b, derruba)", {"holddown", "b"}, 4403, 34)
  -- direcionais (frente/tras + botao); o tras + y colado continua sendo agarrao, entao a Mordida e de um passo
  demonio("Martelo Infernal (frente+x, por cima)", {"holdfwd", "x"}, 4210, 36)
  demonio("Estocada de Garra (frente+y)", {"holdfwd", "y"}, 4211, 40)
  demonio("Chicote de Rabo (frente+b)", {"holdfwd", "b"}, 4212, 30)
  demonio("Mordida (tras+y)", {"holdback", "y"}, 4213, 26)
  diaboD(4210, "demonio: Martelo Infernal e por cima (P2 agachado defendendo apanha)", function()
    approach(36)
    p2defende(true)
    press(1, {"holdfwd", "x"}, 3)
    need(estadoEm(4210), 14, "entrou em 4210")
    espia(40)
    note(seDefendeu)
    need(function() return (not c.defendeu) and c.vida0 - lifeP2() > 0 end, 1, "acertou quem defendia agachado", false)
    add(function() held[2] = {}; return true end)
  end)
  -- golpes no ar: pula para a frente e aperta no alto
  local function demonioAr(nome, botao, est)
    if not DEMONIO[est] then return end
    diabo("demonio: " .. nome, function()
      approach(70)
      acao(function() c.vida0 = lifeP2() end)
      press(1, {"pulo", "holdfwd"}, 3)
      need(function() return snap(1).y < -40 end, 30, "subiu", false)
      press(1, {botao}, 3)
      need(estadoEm(est), 14, "entrou em " .. est)
      need(function() return snap(1).mh > 0 end, 50, "acertou", false)
      need(livre, 120, "P1 voltou ao controle", false)
      note(function() return "dano " .. (c.vida0 - lifeP2()) end)
    end)
  end
  demonioAr("Garra no Ar (ar+x)", "x", 4600)
  demonioAr("Mergulho de Garras (ar+y)", "y", 4601)
  demonioAr("Joelhada Aerea (ar+a)", "a", 4602)
  demonioAr("Pisao de Garras (ar+b)", "b", 4603)
  -- as 4 correntes: o 2o e o 3o no contato, o finalizador so com 3 acertos de verdade
  local function corrente(nome, botao, inicio, final, dist)
    if not DEMONIO[final] then return end
    diabo("demonio: corrente " .. nome, function()
      approach(dist)
      acao(function() c.vida0 = lifeP2(); c.viu = false end)
      if inicio[2] then press(1, {"holddown", botao}, 2) else press(1, {botao}, 2) end
      need(contatoEm(inicio[1]), 20, "o 1o acertou")
      for k = 1, 3 do
        press(1, {botao}, 3)
        need(function() return st1() == final - 3 + k end, 30, "entrou no " .. (final - 3 + k))
        if k < 3 then need(contatoEm(final - 3 + k), 30, "o " .. (k + 1) .. "o acertou") end
      end
      need(function() return snap(1).mh > 0 end, 40, "o finalizador acertou", false)
      need(livre, 150, "P1 voltou ao controle", false)
      note(function() return "dano " .. (c.vida0 - lifeP2()) .. "; P2 estado " .. snap(2).st end)
      need(function() return c.vida0 - lifeP2() >= 120 end, 1, "dano da corrente inteira >= 120", false)
    end)
  end
  corrente("x Furia das Garras (x x x x)", "x", {4200}, 4303, 30)
  corrente("y Dilacerar (y y y y, queima)", "y", {4201}, 4313, 34)
  corrente("a Danca do Rabo (baixo+a, a a a)", "a", {4402, true}, 4323, 30)
  corrente("b Pisoteio (b b b b, por cima)", "b", {4203}, 4333, 34)
  diaboD(4303, "demonio: finalizador NAO sai contra defesa (corrente x)", function()
    approach(30)
    p2defende(false)
    press(1, {"x"}, 2)
    need(contatoEm(4200), 20, "o 1o encostou")
    press(1, {"x"}, 3)
    need(contatoEm(4301), 30, "o 2o encostou")
    press(1, {"x"}, 3)
    need(contatoEm(4302), 30, "o 3o encostou")
    press(1, {"x"}, 3)
    wait(30)
    need(function() return st1() ~= 4303 end, 1, "nao entrou no 4303", false)
    add(function() held[2] = {}; return true end)
    need(livre, 90, "P1 voltou ao controle", false)
  end)
  diaboD(4211, "demonio: Banquete do Diabo (x, x, frente+y, baixo-frente+b)", function()
    approach(30)
    acao(function() c.vida0 = lifeP2(); com(2, function() setPower(1000); return 0 end) end)
    press(1, {"x"}, 2)
    need(contatoEm(4200), 20, "arranhao")
    press(1, {"x"}, 3)
    need(contatoEm(4301), 30, "arranhao 2")
    press(1, {"holdfwd", "y"}, 3)
    need(contatoEm(4211), 30, "estocada")
    press(1, {"df_b"}, 3)
    need(estadoEm(1661), 30, "a Cobranca forte emendou")
    need(livre, 150, "P1 voltou ao controle", false)
    note(function() return "dano " .. (c.vida0 - lifeP2()) .. "; barra P2 " .. snap(2).pow end)
  end)
  -- especiais e super
  diaboD(4500, "demonio: Bola das Trevas fraca (df_x) vai reta e acerta", function()
    approach(150)
    acao(function() c.vida0 = lifeP2() end)
    press(1, {"df_x"}, 3)
    need(estadoEm(4500), 14, "entrou em 4500")
    need(function() return snap(1).proj > 0 end, 30, "a bola saiu", false)
    need(livre, 90, "P1 voltou ao controle", false)
    need(function() return c.vida0 - lifeP2() >= 60 end, 90, "a bola acertou (dano >= 60)", false)
    note(function() return "dano " .. (c.vida0 - lifeP2()) end)
  end)
  diaboD(4501, "demonio: Bola das Trevas forte (df_y) faz arco e derruba", function()
    approach(150)
    acao(function() c.vida0 = lifeP2() end)
    press(1, {"df_y"}, 3)
    need(estadoEm(4501), 14, "entrou em 4501")
    need(function() return snap(1).proj > 0 end, 30, "a bola saiu", false)
    need(function() local s = snap(2); return s.st >= 5000 and s.st < 5200 end, 120, "o P2 apanhou", false)
    need(livre, 90, "P1 voltou ao controle", false)
    note(function() return "dano " .. (c.vida0 - lifeP2()) .. "; P2 estado " .. snap(2).st end)
  end)
  diaboD(4500, "demonio: so uma Bola das Trevas por vez", function()
    approach(190)
    press(1, {"df_x"}, 3)
    need(estadoEm(4500), 14, "entrou em 4500")
    need(function() return snap(1).proj > 0 end, 30, "a 1a bola saiu")
    -- aperta no tique em que ele volta ao controle; o P2 recua junto com a bola para ela seguir no ar
    need(function()
      local s, o = snap(1), snap(2)
      if s.st == 0 and s.ctrl then held[1].df_x = clock() + 2; return true end
      pendingPos[2] = o.x + (o.x > s.x and 5 or -5)
    end, 70, "P1 livre com a 1a bola na tela")
    -- o P2 segue recuando enquanto o comando chega (a bola sai mais à frente com a garra esticada da arte nova)
    acao(function() c.k = 0 end)
    need(function()
      local s, o = snap(1), snap(2)
      pendingPos[2] = o.x + (o.x > s.x and 5 or -5)
      c.k = c.k + 1
      return c.k >= 2
    end, 5, "P2 recuou junto com a bola")
    note(function() local s = snap(1); return "estado " .. s.st .. ", projeteis " .. s.proj end)
    need(function() local s = snap(1); return s.st ~= 4500 and s.proj > 0 end, 1, "com a 1a bola na tela a 2a nao sai", false)
  end)
  diaboD(4510, "demonio: Voo Infernal (dd_a) paira e mergulha com soco", function()
    approach(110)
    acao(function() c.vida0 = lifeP2() end)
    press(1, {"dd_a"}, 3)
    need(estadoEm(4510), 14, "entrou em 4510")
    need(estadoEm(4512), 40, "paira")
    press(1, {"x"}, 3)
    need(estadoEm(4513), 10, "mergulhou")
    need(function() return snap(1).mh > 0 end, 30, "o mergulho acertou", false)
    need(livre, 90, "P1 voltou ao controle", false)
    note(function() return "dano " .. (c.vida0 - lifeP2()) end)
  end)
  diaboD(4511, "demonio: Voo Infernal forte (dd_b) sem soco cai sozinho", function()
    approach(110)
    press(1, {"dd_b"}, 3)
    need(estadoEm(4511), 14, "entrou em 4511")
    need(estadoEm(4512), 40, "paira")
    need(function() return st1() ~= 4512 end, 70, "parou de pairar sozinho", false)
    need(function() return livre() and snap(1).y >= 0 end, 120, "caiu no chao com controle", false)
  end)
  diaboD(4521, "demonio: Rasgo Ascendente (fd_y) pega quem pula", function()
    approach(90)
    acao(function() c.vida0 = lifeP2() end)
    press(2, {"pulo", "holdfwd", "holdup"}, 8) -- pulo completo, não o pulinho de 23 ticks
    need(function() return snap(2).y < -30 end, 30, "P2 no ar", false)
    need(function() return snap(1).d < 45 end, 40, "P2 chegando pelo ar", false)
    press(1, {"fd_y"}, 3)
    need(estadoEm(4521), 14, "entrou em 4521")
    need(function() return snap(1).mh > 0 end, 30, "acertou no ar", false)
    need(livre, 120, "P1 voltou ao controle", false)
    note(function() return "dano " .. (c.vida0 - lifeP2()) end)
  end)
  diaboD(4520, "demonio: Rasgo Ascendente fraco (fd_x) de perto", function()
    approach(20)
    acao(function() c.vida0 = lifeP2() end)
    press(1, {"fd_x"}, 3)
    need(estadoEm(4520), 14, "entrou em 4520")
    need(function() return snap(1).mh > 0 end, 30, "acertou", false)
    need(livre, 120, "P1 voltou ao controle", false)
  end)
  diaboD(4650, "demonio: Juizo Infernal (dfdf_x, 1 estoque) pega, sobe, atira e o chao explode", function()
    approach(80)
    acao(function() com(1, function() setPower(1000); return 0 end); c.vida0 = lifeP2() end)
    wait(3)
    press(1, {"dfdf_x"}, 3)
    need(estadoEm(4650), 14, "entrou em 4650")
    need(estadoEm(4651), 70, "cravou as garras e subiu")
    need(function() return snap(2).st == 4660 end, 3, "o P2 esta preso", false)
    need(estadoEm(4652), 40, "la em cima, atira")
    need(function() return com(1, function() return numExplod(4670) end) > 0 end, 50, "o chao explodiu", false)
    need(livre, 160, "P1 voltou ao controle", false)
    wait(30)
    note(function() return "dano " .. (c.vida0 - lifeP2()) .. "; barra " .. snap(1).pow .. "; P2 estado " .. snap(2).st end)
    need(function() return c.vida0 - lifeP2() >= 200 end, 1, "dano do super >= 200", false)
    need(function() return snap(1).pow < 1000 end, 1, "gastou o estoque", false)
    need(function() return snap(2).st ~= 4660 and snap(2).st ~= 4661 end, 1, "o P2 saiu dos estados do Diabo", false)
  end)
  diaboD(4650, "demonio: Juizo Infernal contra DEFESA nao pega", function()
    approach(80)
    acao(function() com(1, function() setPower(1000); return 0 end) end)
    p2defende(false)
    press(1, {"dfdf_x"}, 3)
    need(estadoEm(4650), 14, "entrou em 4650")
    wait(60)
    need(function() return snap(2).st ~= 4660 end, 1, "o P2 nao foi preso", false)
    add(function() held[2] = {}; return true end)
    need(livre, 120, "P1 voltou ao controle", false)
  end)
  diaboD(4650, "demonio: Juizo Infernal sem estoque nao sai", function()
    approach(80)
    acao(function() com(1, function() setPower(0); return 0 end) end)
    press(1, {"dfdf_x"}, 3)
    wait(10)
    need(function() return st1() ~= 4650 end, 1, "nao entrou em 4650", false)
  end)
  diabo("demonio: golpes do Hazak travados na forma (pedra e bola de ki nao saem)", function()
    approach(150)
    acao(function() com(1, function() setPower(0); return 0 end) end)
    press(1, {"df_y"}, 3)
    wait(20)
    need(function() return st1() < 1000 or st1() > 1999 end, 1, "nao entrou em especial do Hazak", false)
    press(1, {"fb_x"}, 3)
    wait(20)
    need(function() return st1() ~= 1600 end, 1, "sem estoque, fb_x nao solta a bola de ki do Hazak", false)
  end)
  -- vitrine: os golpes do demônio, um atrás do outro (ferramentas/filmar_robo.py --filtro "vitrine")
  diabo("vitrine do demonio", function()
    press(1, {"c"}, 2); wait(110)
    for _, cmd in ipairs({{"x"}, {"y"}, {"a"}, {"b"}, {"holddown", "x"}, {"holddown", "y"}, {"holddown", "a"}}) do
      need(function() return snap(2).st == 0 end, 200, "P2 de pe", false)
      add(function() pendingPos[2] = 60; return true end); wait(4); approach(34); press(1, cmd, 2); wait(44)
    end
    need(function() return snap(2).st == 0 end, 200, "P2 de pe", false)
    add(function() pendingPos[2] = 60; return true end); wait(4); approach(60)
    press(1, {"df_a"}, 2); wait(90)
    need(function() return snap(2).st == 0 end, 200, "P2 de pe", false)
    add(function() pendingPos[2] = 60; return true end); wait(4); approach(70)
    press(1, {"df_b"}, 2); wait(110)
    need(function() return snap(2).st == 0 end, 200, "P2 de pe", false)
    local ate
    add(function()  -- anda até o P2 (depois de derrubar, o PosSet erra com a câmera deslocada)
      ate = ate or (clock() + 240)
      if snap(1).d <= 36 or clock() >= ate then return true end
      held[1]["holdfwd"] = clock() + 2
      return false
    end)
    wait(4)
    press(1, {"holddown", "b"}, 2); wait(90)  -- Varrida de Garras por último: derruba
    need(function() return snap(1).v37 == 1 end, 1, "continuou Diabo a vitrine inteira", false)
  end)
  diabo("agarrao de fogo e ouro (frente + y colado)", function()
    approach(6)
    acao(function() c.vida0 = lifeP2() end)
    press(1, {"holdfwd", "y"}, 3)
    need(estadoEm(810), 30, "entrou em 810")
    need(function() return st1() ~= 810 end, 200, "terminou", false)
    wait(20)
    note(function() return "dano " .. (c.vida0 - lifeP2()) end)
    need(function() return c.vida0 - lifeP2() >= 150 end, 1, "dano do Diabo maior que o do agarrao normal (>= 150; o normal fica em 110 a 145)", false)
  end)
  diabo("nao acaba por tempo: continua o Diabo e a aura fica", function()
    wait(60)
    need(function() return auraN(1) == 4 end, 10, "aura viva no Diabo")
    wait(660)
    need(function() local v = snap(1); return v.v20 > 0 and v.v37 == 1 end, 2, "660 tiques depois continua o Diabo (var20 > 0, var37 = 1)")
    need(function() return auraN(1) == 4 end, 2, "a aura continua viva", false)
  end)

  -- fica por ultimo: o nocaute acaba com o round
  S("DERROTA: o P1 com 1 de vida leva um jab; levanta e foge da tela", function()
    approach(28)
    acao(function() com(1, function() setLife(1); return 0 end) end)
    wait(3)
    acao(function() local s = snap(1); c.x0 = s.x; c.fa = s.fa; c.saiu = false; c.viu171 = false end)
    press(2, {"x"}, 3)
    need(function() return snap(1).life <= 0 end, 60, "P1 nocauteado")
    for i = 1, 30 do
      local ate
      add(function()
        ate = ate or (clock() + 10)
        local s = snap(1)
        if s.an == 171 and not c.viu171 then c.viu171 = true; c.x171 = s.x end
        -- guarda a ultima posicao da fuga: no fim do laco o round seguinte ja pode ter recomecado e o snap volta
        -- para o ponto de partida (era o FAIL "andou mais de 100 px" do Hazak, que foge rapido e sai da tela antes)
        if s.an == 171 then c.xfuga = s.x end
        if s.sx < -20 or s.sx > 340 then c.saiu = true end
        return clock() >= ate
      end)
      note(function()
        local s = snap(1)
        return string.format("+%3d P1 estado %d anim %d x %.0f telaX %.0f facing %d; round %d", i * 10, s.st, s.an, s.x, s.sx, s.fa, roundState())
      end)
    end
    need(function() return c.viu171 end, 1, "a animacao da fuga (171) tocou", false)
    need(function() return c.x171 and c.xfuga and (c.xfuga - c.x171) * c.fa < -100 end, 1, "depois de levantar ele andou mais de 100 px para TRAS (para longe do oponente)", false)
    need(function() return c.saiu end, 1, "saiu da tela (telaX fora de 0..320)", false)
  end)

  -- ---------------------------------------------------------------- motor do robo
  local fase, idx, espera = "espera", 0, 0
  local ligado = true
  local passo, last, t0 = 1, {}, 0
  hook.add("loop", "robo", function()
    if not ligado then return end
    local ok, err = pcall(function()
      if fase == "espera" then
        if roundState() == 2 then fase = "novo" end
        return
      end
      if fase == "novo" then
        idx = idx + 1
        if idx > #scenarios then
          log("\nFIM: " .. (idx - 1) .. " roteiros")
          ligado = false
          LOG:close()
          return
        end
        held = {{}, {}}
        resetRound()
        fase = "reiniciando"; espera = 0
        return
      end
      if fase == "reiniciando" then
        espera = espera + 1
        if espera > 12 and roundState() == 2 then
          local cur = scenarios[idx]
          log("\n=== " .. idx .. " " .. cur.name)
          steps, c, ABORT = {}, {}, false
          cur.build()
          passo, last, t0, espera = 1, {}, clock(), 0
          fase = "roda"
        end
        return
      end
      if fase == "roda" then
        espera = espera + 1
        setMaps()
        local a, b = snap(1), snap(2)
        if last.s1 ~= a.st then log(string.format("  [%3d] P1 estado %s (vida %d)", clock() - t0, a.st, a.life)); last.s1 = a.st end
        if last.s2 ~= b.st then log(string.format("  [%3d] P2 estado %s (vida %d)", clock() - t0, b.st, b.life)); last.s2 = b.st end
        if ABORT or passo > #steps or espera > 2500 then
          if espera > 2500 then log("  TEMPO ESGOTADO NO ROTEIRO (passo " .. passo .. ")") end
          fase = "novo"
          return
        end
        if steps[passo]() then passo = passo + 1 end
      end
    end)
    if not ok then log("ERRO NO ROBO: " .. tostring(err)); ligado = false; LOG:close() end
  end)
  pcall(function() setAccel(@ACCEL@) end)
  log("robo carregado: " .. #scenarios .. " roteiros")
end
