# Conceito: a Possessão do Breu (o Endiabrado no estilo dos possuídos do KOF)

Pedido do Breno em 2026-12-11: *"eu quero que a versão endiabrada fique no estilo de como é no KOF, tipo vai a
possessão [...] aí você vai criar como se fosse"*. A ideia é a **sensação** das versões possuídas dos chefes do KOF:
o lutador perde o controle, o corpo vira bicho, os golpes ficam brutos e a entrada é dramática. **Nome, história,
visual e golpes são nossos.** Nada de nome, golpe, desenho ou som da SNK.

O que já foi aprovado continua: o visual do Endiabrado (`sprites/pengaro/quadros/folhas_arcade/e_conceito.png`, de
2026-11-11), a aura grande e monstruosa, a cena da transformação (#49) e o kit de golpes da
[`arcade/bosses_kit.md`](arcade/bosses_kit.md#3-pengaró-endiabrado). Este conceito muda **o jeito do corpo, a entrada e o
fim**, e acrescenta 3 golpes e 1 super.

## 1. A história (nossa)

- **O Breu** é uma sombra antiga de Nazaré. Diz o povo da praça que ela morava no túnel da Maria Fumaça e que um
  maquinista prendeu ela numa garrafa sem rótulo, enterrada perto dos trilhos.
- O Pengaró achou a garrafa numa obra e guardou para "uma ocasião especial". É a garrafa que ele carrega na mão de trás
  em todo quadro.
- Quando ele bebe o último gole e quebra a garrafa no chão (o Despertar que já existe), o Breu sai e **entra nele**.
- O Breu não fala. Pelo corpo do Pengaró ele só respira, ri e ruge. O Pengaró de verdade aparece só quando o Breu sai.
- O Breu **quer outro corpo**. Quando perde, ele escapa como fumaça pelos trilhos. Fica o gancho para os outros
  despertados depois da 1.0 (cada um tem o seu, mas o Breu pode "tocar" neles na história do Arcade 1.1).

Conteúdo: sem marca na garrafa, sem tema de escravidão. As algemas de corrente partida do visual aprovado são do Breu
(a prisão na garrafa), e a história deixa isso claro.

## 2. O que muda no corpo (o que mais lembra o KOF)

O visual é o aprovado. Muda a **postura** e o jeito de se mexer, que é o que faz o possuído parecer outro lutador.

| Animação | Pengaró normal | Possuído pelo Breu |
| --- | --- | --- |
| Parado | ginga de capoeira | **curvado para a frente**, ombros caídos, braços pendurados com as mãos em garra, cabeça baixa olhando por cima; respiração pesada (ombro sobe e desce); a cada 3 s um **espasmo** (cabeça torce de lado e volta) |
| Andar | ginga andando | arrastado, pé de trás raspa o chão, ombro da frente na frente |
| Correr | corrida normal | **baixo e inclinado**, quase de quatro, mãos perto do chão |
| Pulo | pulo de capoeira | encolhido como bicho, garras para a frente |
| Apanhar | dor | quase não sente: só a cabeça vai para trás e ele **ri** |
| Vitória | provocação | ri sem parar, olha para a câmera, os olhos brilham |
| Derrota | cai | o Breu sai do corpo como fumaça e o Pengaró **normal** cai de joelhos, sem entender, com o caco da garrafa na mão |

Pelo [modelo de personagem](modelo-de-personagem.md): até 6 poses por golpe, troca seca para o contato, volta longa.
No possuído a volta fica **mais longa ainda** que no normal (+3 a +5 ticks): ele bate muito forte, mas errar custa caro.
É isso que deixa a luta contra o possuído assustadora e justa.

## 3. Golpes

O kit atual do Endiabrado fica (correntes, normais, especiais e a Saideira Sombria), mas **todas as folhas `e_` são
redesenhadas com o corpo possuído**: golpe de mão vira **garra que rasga** (risco violeta no ar), chute vira pisão e
joelhada brutos, e o tronco vai junto em tudo. Os nomes e comandos ficam.

Entram 3 especiais e 1 super, todos próprios (comandos na ficha, pelas regras da seção 3: só direções cardeais):

| Nome | O que faz | Papel | Tempo (alvo) |
| --- | --- | --- | --- |
| **Rasgo do Breu** | avança curto e rasga 3 vezes com as garras, alternando as mãos; o 3º derruba | pressão de perto | preparo 6, 3 acertos, volta 22 |
| **Salto do Breu** | salto baixo para a frente, agarra o oponente no ar ou em pé e cai sentado em cima dele | agarrão que avança; pega quem pula | preparo 10, pega por 6 ticks, cena 40 |
| **Uivo do Breu** | ruge com o corpo arqueado para trás; uma onda curta de sombra sai em volta dele | antiaéreo e para tirar o oponente de cima; não vai longe | preparo 8, ativo 6, volta 24, invencível em cima do 1 ao 8 |
| **Sombra Grande** (super, 2 estoques) | o Breu **sai das costas do Pengaró** como uma sombra duas vezes maior, agarra o oponente com a mão gigante, bate no chão duas vezes e volta para dentro do corpo | o golpe mais forte da forma | preparo 12 com parada de tela, cena de 90 |

Para não repetir o que já é de outro: puxar com corrente é só do Raiclaven (decisão 48), então nenhum golpe do Breu
puxa com corrente. A Sombra Grande agarra com a mão de sombra.

## 4. Chefe do jeito do KOF

1. **Entrada dramática (só no Arcade, luta final):** o round começa com o Pengaró **normal**. Ele bebe o último gole,
   quebra a garrafa e a cena da transformação (#49) roda antes do "Luta!": tudo preto, o Breu sobe do chão pelos cacos,
   entra pelos olhos e pela boca, clarão, e o HUD aparece já com o possuído. A música do chefe entra no clarão.
2. **Força de chefe:** não fica tonto, recebe 15% menos dano e o golpe forte tem **armadura de 1 acerto** (aguenta um
   golpe fraco sem parar). Em troca, a volta longa dos golpes deixa ele punível.
3. **CPU agressiva:** corre para cima, usa o Rasgo de perto e o Uivo quando o jogador pula.
4. **Fora do Arcade:** o Despertar no meio da luta continua igual, para o jogador usar. E o **Pengaró Possuído** entra
   como **versão secreta na seleção** (segurando start no Pengaró), já começando possuído, como as versões possuídas do
   KOF. Na versão do jogador a força de chefe do item 2 não vale.
5. **Fim do Arcade:** derrotado, o Breu escapa pela linha do trem rindo. Tela de "continua" para a 1.1.

## 5. Efeitos e som

- Aura: a de hoje, grande e monstruosa, sem mudança (regra do Breno, 2026-11-13).
- **Olhos** violeta com rastro curto quando ele vira a cabeça ou avança.
- **Garra:** 3 riscos violeta finos no ar, do tamanho do golpe (efeito proporcional; o forte deixa risco maior).
- Sons próprios: respiração pesada no parado, riso no apanhar e na vitória, rugido no Uivo e na entrada. Nada de fala.

## 6. Ordem de trabalho

1. **Conceito da pose possuída** (Breno e Claude, no ChatGPT): uma folha com o Endiabrado aprovado em 3 poses: parado
   curvado, correndo baixo e a Sombra Grande saindo das costas. Anexar `e_conceito.png` e a folha-modelo. **Porta: ok do
   Breno** (passo 2 da regra de criação).
2. Kit de peças possuído (`sprites/pengaro/pecas_e/`): tronco curvado, braço pendurado, mão em garra e cabeça olhando
   por cima entram como peças novas, medidas pela régua.
3. Parado, andar, correr, pulo, apanhar, vitória e derrota (seção 2). Depois as folhas `e_` dos golpes, na ordem dos que
   mais aparecem.
4. Os 3 especiais e a Sombra Grande. Depois a entrada do Arcade e a versão secreta na seleção.

Prompt para o passo 1 (em inglês, como os outros):

> Same character as the attached concept (same face, horns of smoke, black sleeveless master coat with gold trim and
> purple lining, broken chain shackles, gold bracelets, violet glowing eyes without pupils). 90s arcade pixel art
> fighting game style, magenta #FF00FF background, three poses side by side at the same scale and ground line:
> (1) possessed idle stance, hunched forward, shoulders dropped, arms hanging with clawed hands, head low looking up
> from under the brow; (2) low feral run, body almost horizontal, hands near the ground; (3) a giant shadow version of
> him, twice his size, rising from his back with a huge open shadow hand. No text, no logos.
