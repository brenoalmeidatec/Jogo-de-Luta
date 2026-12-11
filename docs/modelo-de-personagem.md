# Modelo de personagem do Nazafights (estudo do KOF 2002)

Pedido do Breno em 2026-12-11: entender **como as animações do KOF fluem e como o personagem dele é montado**, para
fazer igual nos **nossos** lutadores. Nada de personagem, sprite, som ou arte da SNK entra no jogo, e nada foi tirado
de ROM: o estudo usa só dados públicos (tabelas de quadros da comunidade e entrevista dos criadores) e a medida dos
nossos arquivos.

O que já está decidido continua valendo: a [`regra-de-criacao-de-personagem.md`](regra-de-criacao-de-personagem.md)
(boneco de peças, desenho original como base, régua) e o impacto da seção 8.3 das
[`regras-dos-lutadores.md`](regras-dos-lutadores.md). Este arquivo diz **quantos desenhos, quais animações e quanto
tempo** cada coisa tem que ter. Onde ele pede mudança de tempo de golpe, é proposta: a regra atual (passo 6) diz que o
tempo não muda sem o Breno.

Medida: `python3 ferramentas/modelo_personagem.py` compara os 6 lutadores com este modelo, golpe a golpe.

## 1. Por que o KOF parece tão bom (o que dá para copiar sem copiar arte)

1. **Pouco desenho, bem segurado.** Os criadores do KOF '94 contam que a regra deles era **no máximo 6 desenhos por
   animação** ([entrevista](https://itsfantastic.moe/all-about-the-king-of-fighters-94-developer-interview/)). O golpe
   não é um filme liso: é guarda, preparo, contato, volta. Cada pose fica parada alguns quadros e troca seco. É isso que
   dá o "estalo".
2. **Golpe rápido de verdade.** No Kyo do KOF 2002 UM ([tabela da Dream Cancel](https://dreamcancel.com/wiki/Kyo_Kusanagi_(2k2UM))),
   o soco fraco leva **5 quadros até encostar, 4 batendo e 5 voltando: 14 no total**. O jogador aperta e o soco já está
   lá.
3. **O peso está no preparo e na volta, não no meio.** O soco forte de longe leva 13 para encostar, bate 2 e volta 17.
   O chute forte, 8, 5 e 17. Errar golpe forte custa caro porque a **volta é longa**, não porque o golpe é lento.
4. **Mesmo botão, golpe diferente colado.** Perto do oponente o soco forte vira outro golpe: o do Kyo encosta em **3
   quadros**, contra 13 do de longe. É o golpe que abre os combos. Longe, o forte alcança; perto, ele é rápido.
5. **Reação de quem apanha manda no impacto.** O alvo trava mais tempo no golpe forte que no fraco (no KOF '98 UM:
   11 quadros no fraco, 19 no forte; na defesa 9 e 17, e 21 no golpe de afastar,
   [sistema](https://dreamcancel.com/wiki/The_King_of_Fighters_'98_UMFE/System)), e cada força tem um desenho de reação
   diferente: alto, baixo, agachado, voando, quicando no chão, tonto.
6. **O corpo do sistema é curto e igual para todos.** No Kyo: pulinho sobe em 4 e fica 23 no ar, pulo 4 e 31, passo para
   trás 3 + 15 + 3, rolamento 23, levantar 26. O jogador sabe "de cor" quanto cada coisa dura, e isso faz o jogo parecer
   firme.
7. **Silhueta clara e um exagero só.** O membro estica só no quadro do contato. Pintada de preto, cada pose ainda diz
   qual golpe é.
8. **Personalidade no parado e no andar.** É o que o jogador vê o tempo todo: a guarda, a respiração e o jeito de andar
   contam quem é o lutador antes de qualquer golpe.

**O que o Nazafights já tem igual ao KOF:** 4 botões (fraco e forte, soco e chute), corrida, passo para trás, pulinho,
pulo, hiper pulinho e super pulo, rolamento, rolamento e afastar na defesa, golpe de afastar (y + b), agarrão perto,
parry, levantar rápido, congelamento no contato pela força. O sistema está certo; o que falta é o **jeito de animar**.

## 2. Como os nossos estão hoje (medido em 2026-12-11, `mugen eeeec617`)

Ticks do IKEMEN são quadros a 60 por segundo, a mesma conta do KOF.

| Golpe | KOF (Kyo 2002 UM) preparo / batendo / volta = total | Nossos (6 lutadores) preparo / total | Desenhos nossos |
| --- | --- | --- | --- |
| Soco fraco | 5 / 4 / 5 = 14 | 3 a 4 / 13 a 21 | 6 a 10 |
| Soco forte de longe | 13 / 2 / 17 = 32 | 7 / 25 a 40 | 5 a 18 |
| Soco forte **perto** | **3** / 2+8 / 9 | **7** / 32 a 35 (Hazak não tem) | 5 a 15 |
| Chute forte de longe | 8 / 5 / 17 = 30 | 8 a 9 / 26 a 44 | 10 a 20 |
| Rasteira | 12 / 3 / 19 = 34 | 10 / 29 a 50 | 6 a 23 |
| Rolamento | 23 | 24 (Hazak) a 48 | 6 a 44 |

O que a medida mostra:

1. **O preparo já está bom.** Fraco em 4 e forte em 7 a 9 é a faixa do KOF. O "mole" que ainda sobra não está aí.
2. **A volta do golpe forte é longa demais:** 24 a 29 ticks contra 17. O golpe forte de CK, Gbzin, Gutto, Pengaró e
   Raiclaven dura 37 a 44; o do Hazak, 25. É o que deixa a luta arrastada.
3. **O forte de perto não é rápido.** Ele sai em 7, igual ao de longe; no KOF sai em 3. Sem ele, combo de perto fica
   difícil e o jogo perde o "colou, bateu".
4. **Desenho demais no golpe.** CK, Gutto e Raiclaven têm 10 a 23 desenhos num golpe forte (quadros do meio de
   `vida_pecas.py`). O KOF usa até 6. O Gbzin, com 4 a 6, é o que mais parece KOF no desenho.
5. **Reações magras.** Cair do ar, voar depois do golpe, defesa agachada e defesa no ar são **um desenho só** em quase
   todos. O Hazak apanha com 2 desenhos e fica tonto com 2.
6. **Andar para trás é o andar para a frente tocado ao contrário** em Gbzin, Gutto, Hazak e Raiclaven. Fica com cara
   de "rebobinar". No KOF o andar para trás é outro desenho: corpo mais para trás, guarda mais fechada.
7. **Rolamento e rasteira duram o dobro** do KOF (48 contra 23; 47 contra 34).

## 3. O modelo: o que todo lutador do Nazafights tem

### 3.1 Como um golpe é montado

Todo golpe é feito de **poses-chave seguradas**, nesta ordem. Os ticks são o alvo; o que já existe só muda de tempo com
o ok do Breno (seção 5, fase B).

| Momento | O que mostra | Desenhos | Regra |
| --- | --- | --- | --- |
| Preparo | peso vai para trás, ombro ou joelho carrega | 1 a 2 | fraco 3 a 5 ticks, forte 7 a 13, forte perto 3 a 5 |
| Contato | membro esticado, exagero só aqui | 1 | troca seca, sem meio antes (no máximo 1 borrão no fraco); segura o ativo + congelamento |
| Volta 1 | membro recolhe, corpo ainda adiantado | 1 | é aqui que o golpe forte "custa" |
| Volta 2 | assenta na guarda | 1 (pode ser a guarda) | no máximo 1 quadro do meio, só aqui |

**Até 6 poses por golpe normal, 8 contando o meio.** Especial: 5 a 8. Super: 8 a 12, mais a cena de parada de tela.

### 3.2 Tempo dos golpes (alvo)

| Golpe | Preparo | Total | Desenhos |
| --- | --- | --- | --- |
| Fraco em pé e agachado | 3 a 5 | 13 a 20 (chute até 22) | 3 a 4 poses |
| Forte perto (soco e chute) | 3 a 5 | 18 a 28 | 3 a 4 poses |
| Forte de longe | 7 a 13 | 24 a 36 | 4 a 6 poses |
| Antiaéreo agachado | 5 a 8 | 26 a 36 | 4 a 6 poses |
| Rasteira (derruba) | 9 a 12 | 28 a 38 | 4 a 6 poses |
| No ar | 3 a 9 | até tocar o chão | 2 a 5 poses |
| Golpe de afastar (y + b) | 14 a 20 | cerca de 40 | 4 a 6 poses |

O congelamento no contato (`pausetime`) **não muda**: fraco 8, forte 12, rasteira 14, como está (seção 8.3). A trava de
quem apanha e de quem defende continua com o `mecanica.py` e o `calibrar_guarda.py`.

### 3.3 Lista de animações de um lutador

É o "tudo que tem que ter" de cada personagem, como no KOF. Desenhos são poses diferentes (o meio não conta).

| Grupo | Animação | Desenhos | Tempo |
| --- | --- | --- | --- |
| Corpo | parado (guarda que respira, com a cara do lutador) | 6 a 8 em loop | 36 a 64 |
| | andar para a frente | 6 a 8, passada do tamanho do deslocamento | |
| | andar para trás **próprio** (corpo para trás, guarda fechada) | 6 a 8 | |
| | correr | 6 em loop | |
| | passo para trás (agacha, salta, cai) | 3 | cerca de 21 |
| | agachar, agachado, levantar do agachado | 2 + 2 a 4 + 2 | |
| | pulo: decola, sobe, topo encolhido, desce, aterrissa | 5 | pulinho 4 + 23, pulo 4 + 31 |
| | virar de lado (em pé e agachado) | 2 | |
| Defesa | defesa em pé, agachada e no ar | 2 cada (entra e segura) | |
| | choque da defesa (o corpo cede) | 1 a 2 | |
| | quebra-guarda | 3 | |
| Apanhar | alto fraco e alto forte | 3 cada | |
| | baixo (barriga) fraco e forte | 3 cada | |
| | agachado | 3 | |
| | voando (girando ou jogado para trás) | 2 a 4 | |
| | caindo, quicando, deitado | 3 + 2 + 1 | |
| | jogado longe (golpe de afastar e super) | 3 a 4 | |
| | levantar e levantar rápido | 4 a 6 | cerca de 26 |
| | tonto | 4 a 6 em loop | |
| | preso no agarrão, arremessado | 3 a 4 | |
| Movimento extra | rolamento para a frente e para trás | 4 a 6 (bola) | 23 a 30 |
| Golpes | 16 normais + forte perto (soco e chute) | 3 a 6 cada | tabela 3.2 |
| | golpe de afastar no chão e no ar | 4 a 6 | |
| | 3 agarrões | 4 a 6 | |
| | 8 especiais, 2 supers, Despertar | 5 a 12 | |
| Cena | entrada, provocação, vitória (2), derrota no tempo | 6 a 16 | |

O kit mínimo de golpes (correntes, kombos, projéteis, despertado) continua o da seção 3 e 4 das regras; esta tabela
só junta o que o corpo precisa ter.

### 3.4 As oito leis do modelo (para a checagem)

1. Golpe normal com **até 6 poses**; troca seca do preparo para o contato.
2. **Exagero só no contato**, decidido à mão.
3. **Forte perto é outro golpe**, rápido (3 a 5 ticks) e curto.
4. **Volta mais longa que o preparo** no golpe forte; volta em 2 poses.
5. **Reação com desenho próprio para cada força** e para cada altura (alto, baixo, agachado, ar).
6. **Andar para trás é desenho próprio**, nunca o da frente ao contrário.
7. **Tempo do sistema igual para todos** (pulo, pulinho, rolamento, levantar): o jogador aprende uma vez.
8. **O parado e o andar contam quem é o lutador.**

## 4. Para personagem novo (o próximo, Barbeiro, já nasce assim)

Na ficha (passo 1 da regra de criação), junto da lista de golpes, entra a lista de animações da seção 3.3, marcando
quantas poses cada uma terá. Nas poses-chave (passo 5), cada golpe sai com até 6 poses seguindo a seção 3.1. Antes de
subir, `python3 ferramentas/modelo_personagem.py <lutador>` tem que dar OK em tudo, ou cada item fora ter o motivo
escrito na issue.

## 5. Plano de conversão dos 6 lutadores

Três fases. A **A** é só arte e cabe na regra de hoje. A **B** muda tempo de golpe e precisa do ok do Breno, porque o
passo 6 da regra de criação diz que o tempo não muda. A **C** são animações novas.

### Fase A: arte, sem mudar tempo (pode começar já)

1. **Andar para trás próprio** em Gbzin, Gutto, Hazak e Raiclaven: 6 a 8 poses novas montadas com o kit de peças.
2. **Reações que faltam desenho:** voando depois do golpe e caindo do ar (2 a 4 poses girando), defesa agachada e no ar
   (2 poses), passo para trás (3 poses). Vale para os 6. O Hazak também precisa de apanhar alto, baixo e agachado com 3
   poses e tonto com 4.
3. **Enxugar os golpes com desenho demais** (mesmo tempo, menos poses): o `vida_pecas.py` deixa de pôr quadro do meio
   no preparo dos golpes (já é regra entre preparo e contato; aqui vale para o preparo inteiro) e põe no máximo 1 na
   volta. Lista de quem mais precisa, pela medida:

| Lutador | Golpes com mais de 8 desenhos |
| --- | --- |
| CK | soco forte perto e longe, chute forte perto e longe, antiaéreo, rasteira, soco e chute fraco |
| Gutto | soco forte longe (17), chute forte longe (18), antiaéreo (16), rasteira (20), chute fraco agachado |
| Raiclaven | soco forte perto (15) e longe (18), chute forte longe (16), antiaéreo (14), rasteira (18) |
| Pengaró | soco forte perto e longe, chute forte perto e longe, antiaéreo |
| Hazak | soco forte, chute forte e rasteira (10 a 12) |
| Gbzin | só o chute forte longe (17) |

### Fase B: tempo

> **Decidido** (Breno, 2026-12-11): o jogo segue o tempo do KOF nos 6. Missão com os números finais e os alvos de
> vantagem: [`missao-alisson-jogar-como-kof.md`](missao-alisson-jogar-como-kof.md).

| O quê | Hoje | Modelo | Quem |
| --- | --- | --- | --- |
| Volta do golpe forte | 24 a 29 ticks | 15 a 20 | CK, Gbzin, Gutto, Pengaró, Raiclaven (o Hazak já está perto) |
| Forte perto | preparo 7 | preparo 3 a 5, golpe próprio | todos; o Hazak ganha os dois que não tem |
| Rasteira | 47 a 50 total | 30 a 36 | os 5 acima |
| Rolamento | 48 ticks | 23 a 30 | todos menos o Hazak |

Cada mudança passa pela medida de sempre: `vantagem.py` antes e depois, `calibrar_guarda.py`, `mecanica.py` e o robô
de luta. Para não quebrar o equilíbrio, a fase B vai **um lutador por vez**, começando pelo CK (o que mais foge do
modelo: 11 de 12 golpes).

### Fase C: animações novas

Quebra-guarda, jogado longe próprio, preso no agarrão, derrota no tempo e a segunda vitória, para os 6. Entram no kit
de peças como qualquer pose (regra de criação, passos 4 e 5).

### Ordem sugerida

1. Fase A item 1 e 2 (andar para trás e reações), lutador por lutador: é o que mais aparece na tela e não mexe em
   equilíbrio.
2. Fase A item 3 (enxugar golpes), começando por Raiclaven e Gutto, os de mais desenho.
3. Fase B no CK, mostrar ao Breno; se ele gostar, nos outros.
4. Fase C junto com o polimento da 1.1.

## Fontes

- [Kyo Kusanagi, KOF 2002 UM: quadros de cada golpe e do sistema (Dream Cancel Wiki)](https://dreamcancel.com/wiki/Kyo_Kusanagi_(2k2UM))
- [Sistema do KOF '98 UM: trava no acerto e na defesa (Dream Cancel Wiki)](https://dreamcancel.com/wiki/The_King_of_Fighters_'98_UMFE/System)
- [Entrevista dos criadores do KOF '94: "no máximo 6 desenhos por animação"](https://itsfantastic.moe/all-about-the-king-of-fighters-94-developer-interview/)
- [Guia do sistema do KOF 2002 UM (Play More KOF)](https://playmorekof.blogspot.com/2020/10/king-of-fighters-2002-unlimited-match.html)
- Estudo anterior de estúdios (Guilty Gear, Skullgirls, SF III): [`estudo-animacao.md`](estudo-animacao.md)
