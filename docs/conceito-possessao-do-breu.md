# Conceito: a Possessão do Breu (o Endiabrado no estilo dos possuídos do KOF)

Pedido do Breno em 2026-12-11: *"eu quero que a versão endiabrada fique no estilo de como é no KOF, tipo vai a
possessão [...] aí você vai criar como se fosse"*. A ideia é a **sensação** das versões possuídas dos chefes do KOF:
o lutador perde o controle, o corpo vira bicho, os golpes ficam brutos e a entrada é dramática. **Nome, história,
visual e golpes são nossos.** Nada de nome, golpe, desenho ou som da SNK.

> **Ajuste do Breno (2026-12-12):** *"no KOF você ainda entende que é o personagem; no nosso ele muda muito. Eu queria
> que ainda desse para ver o Pengaró, mas que ele ficasse no breu, tipo possuído."* Por isso o possuído é **o próprio
> Pengaró tomado pela sombra**, não outro boneco. O visual do Endiabrado de 2026-11-11 (`e_conceito.png`: casaco de
> mestre, chifres de fumaça, pele arroxeada, algemas) **sai** e é trocado pelo da seção 2.

Continua: a aura grande e monstruosa, a cena da transformação (#49) e o kit de golpes da
[`arcade/bosses_kit.md`](arcade/bosses_kit.md#3-pengaró-endiabrado). Este conceito muda o visual, o jeito do corpo, a
entrada e o fim, e acrescenta 3 golpes e 1 super.

## 1. A história (nossa)

- **O Breu** é uma sombra antiga de Nazaré. Diz o povo da praça que ela morava no túnel da Maria Fumaça e que um
  maquinista prendeu ela numa garrafa sem rótulo, enterrada perto dos trilhos.
- O Pengaró achou a garrafa numa obra e guardou para "uma ocasião especial". É a garrafa que ele carrega na mão de trás
  em todo quadro.
- Quando ele bebe o último gole e quebra a garrafa no chão (o Despertar que já existe), o Breu sai e **entra nele**.
- O Breu não fala. Pelo corpo do Pengaró ele só respira, ri e ruge. O Pengaró de verdade aparece só quando o Breu sai.
- O Breu **quer outro corpo**. Quando perde, ele escapa como fumaça pelos trilhos. Fica o gancho para os outros
  despertados depois da 1.0 (cada um tem o seu, mas o Breu pode "tocar" neles na história do Arcade 1.1).

Conteúdo: sem marca na garrafa, sem tema de escravidão (por isso o visual novo também não tem algemas nem correntes).

## 2. Visual: o Pengaró no breu

A regra é a do KOF: **de longe, pela silhueta, ainda é o Pengaró.** Mesmo rosto, cabelo, corpo, altura, roupa e cores
da forma normal (pele negra retinta, calça de capoeira clara, faixa verde e amarela). O que o Breu acrescenta:

| Parte | Como fica |
| --- | --- |
| Olhos | violeta brilhando, sem pupila. É o principal sinal da possessão |
| Breu no corpo | sombra preta-violeta **escorrendo como piche** dos pés até o meio da canela e das mãos até o cotovelo, com a borda em fumaça; o resto do corpo à vista |
| Veias | linhas violeta finas subindo do breu pelo pescoço e pelo rosto (poucas, não cobrem a cara) |
| Garrafa | o **gargalo quebrado** fica na mão de trás, como caco (a silhueta do Pengaró com algo na mão continua) |
| Roupa | a mesma, só com respingos de breu na barra da calça e a faixa verde e amarela mais escura nas pontas, que soltam fumaça |
| Cabelo | o mesmo, com as pontas soltando um fio de fumaça violeta |
| Sombra no chão | maior que ele e com olhos violeta, mexendo um pouco atrasada (é o Breu) |

**Não entra:** casaco novo, chifres, pele roxa, corpo maior, algemas. A paleta é a da forma normal mais 4 cores do Breu
(preto-violeta, violeta, violeta claro do olho e fumaça); a troca da forma vira remap só nessas cores e nas peças novas
(olho, breu nas mãos e pés, gargalo).

## 3. O jeito do corpo

O Pengaró continua gingando: é a capoeira dele que o jogador reconhece. O Breu aparece **por cima** do jeito dele.

| Animação | Pengaró normal | Possuído pelo Breu |
| --- | --- | --- |
| Parado | ginga de capoeira | a **mesma ginga, mais baixa e pesada**, cabeça um pouco caída olhando por cima; a cada 3 s um **espasmo** (cabeça torce de lado e volta) e o breu das mãos pulsa |
| Andar | ginga andando | o mesmo, com o pé raspando e o breu deixando rastro curto no chão |
| Correr | corrida normal | o mesmo corpo, mais inclinado para a frente |
| Apanhar | dor | dor curta e depois **ri** |
| Vitória | provocação | ri olhando para a câmera, os olhos brilham, a sombra no chão também ri |
| Derrota | cai | o Breu escorre para fora do corpo e volta para o caco; o Pengaró normal cai de joelhos sem entender, com o gargalo na mão |

Pelo [modelo de personagem](modelo-de-personagem.md): até 6 poses por golpe, troca seca para o contato, volta longa.
No possuído a volta fica **mais longa ainda** que no normal (+3 a +5 ticks): ele bate muito forte, mas errar custa caro.
É isso que deixa a luta contra o possuído assustadora e justa.

## 4. Golpes

O kit atual do Endiabrado fica (correntes, normais, especiais e a Saideira Sombria), com os **mesmos golpes de
capoeira do Pengaró feitos com o corpo possuído**: as mãos com breu deixam **risco violeta** no ar, o golpe é mais
bruto e o tronco vai junto. Os nomes e comandos ficam. As folhas `e_` saem do kit da forma normal com as peças do
Breu por cima (seção 7), não de um boneco novo.

Entram 3 especiais e 1 super, todos próprios (comandos na ficha, pelas regras da seção 3: só direções cardeais):

| Nome | O que faz | Papel | Tempo (alvo) |
| --- | --- | --- | --- |
| **Rasgo do Breu** | avança curto e rasga 3 vezes com as mãos de breu, alternando, com o gargalo no último; o 3º derruba | pressão de perto | preparo 6, 3 acertos, volta 22 |
| **Salto do Breu** | salto baixo para a frente, agarra o oponente no ar ou em pé e cai sentado em cima dele | agarrão que avança; pega quem pula | preparo 10, pega por 6 ticks, cena 40 |
| **Uivo do Breu** | ruge com o corpo arqueado para trás; uma onda curta de sombra sai em volta dele | antiaéreo e para tirar o oponente de cima; não vai longe | preparo 8, ativo 6, volta 24, invencível em cima do 1 ao 8 |
| **Sombra Grande** (super, 2 estoques) | a sombra do chão **levanta** atrás do Pengaró, duas vezes maior e com os olhos violeta, agarra o oponente com a mão gigante, bate no chão duas vezes e volta para o chão | o golpe mais forte da forma | preparo 12 com parada de tela, cena de 90 |

Para não repetir o que já é de outro: puxar com corrente é só do Raiclaven (decisão 48), então nenhum golpe do Breu
puxa com corrente. A Sombra Grande agarra com a mão de sombra.

## 5. Chefe do jeito do KOF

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

## 6. Efeitos e som

- Aura: a de hoje, grande e monstruosa, sem mudança (regra do Breno, 2026-11-13).
- **Olhos** violeta com rastro curto quando ele vira a cabeça ou avança.
- **Mão de breu:** riscos violeta finos no ar, do tamanho do golpe (efeito proporcional; o forte deixa risco maior).
- **Sombra no chão** com olhos, acompanhando o corpo (o `aura_silhueta.py` já segue o corpo; ela é uma camada a mais).
- Sons próprios: respiração pesada no parado, riso no apanhar e na vitória, rugido no Uivo e na entrada. Nada de fala.

## 7. Ordem de trabalho

1. **Conceito novo** (Breno e Claude, no ChatGPT): o Pengaró normal anexado (folha-modelo e parado) e o mesmo boneco
   tomado pelo Breu em 3 poses: parado gingando possuído, Rasgo do Breu e a Sombra Grande levantando atrás dele.
   **Porta: ok do Breno** (passo 2 da regra de criação).
2. **Peças do Breu** por cima do kit normal (`sprites/pengaro/pecas/`): olhos, mãos e antebraços com breu, pés e
   canelas com breu, veias do pescoço, gargalo, pontas da faixa e do cabelo com fumaça. Medidas pela régua: mesma
   grossura das peças normais.
3. Parado, andar, correr, apanhar, vitória e derrota (seção 3). Depois as folhas `e_` dos golpes, na ordem dos que mais
   aparecem.
4. Os 3 especiais e a Sombra Grande. Depois a entrada do Arcade e a versão secreta na seleção.

Prompt para o passo 1 (em inglês, como os outros):

> Same character as the attached reference: same face, hair, body, height, skin tone (very dark skin), light capoeira
> pants and green and yellow sash. Keep him clearly recognizable. He is possessed by a living shadow: glowing violet
> eyes without pupils, thin violet veins on the neck, black-violet tar-like shadow dripping over his hands up to the
> elbows and over his feet up to mid-shin with smoky edges, a broken bottle neck in his back hand, a few wisps of violet
> smoke at the hair tips and sash ends. 90s arcade pixel art fighting game style, magenta #FF00FF background, three
> poses at the same scale and ground line: (1) capoeira ginga stance, lower and heavier, head tilted down looking up;
> (2) lunging slash with the shadow hand leaving violet streaks; (3) his shadow on the ground rising behind him as a
> giant silhouette with violet eyes, reaching forward with a huge hand. No horns, no coat, no chains, no text, no logos.
