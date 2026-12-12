# Missão para o Alisson (2026-12-11): o Nazafights jogando como o KOF

Pedido do Breno em 2026-12-11: *"agora eu queria que o modo de jogar ficasse igual o KOF mesmo"*, com os **nossos**
lutadores e a nossa arte. Ele deixou as escolhas com o Claude (*"escolhe aí as melhores opções e mande tudo para o
Alisson"*) e topa recriar lutador se precisar. As escolhas estão na seção 1; elas valem como decisão do Breno.

Leia antes: [`modelo-de-personagem.md`](modelo-de-personagem.md) (o estudo do KOF, a medida dos 6 e o modelo). Medida
de cada lutador contra o modelo: `python3 ferramentas/modelo_personagem.py [lutador]`.

![Tempo dos golpes: KOF, nós hoje e o modelo](modelo-kof/tempo_kof_vs_nosso.png)

Nada de personagem, sprite, som ou arte da SNK. Só o **jeito** de jogar e de animar.

Continua valendo tudo do [`como-trabalhar.md`](como-trabalhar.md) e da
[`regra-de-criacao-de-personagem.md`](regra-de-criacao-de-personagem.md) (kit de peças, desenho original como base,
régua do corpo, 3x mostrado em 1/3, robô de defeitos 0, um item por vez na `mugen`, prévia visual na issue). Esta missão
muda só o que está escrito abaixo.

## 1. O que foi decidido

1. **Tempo dos golpes no modelo do KOF, nos 6 lutadores** (fase B do estudo). Isso libera, só para os itens da seção
   3, o passo 6 da regra de criação ("o tempo não muda").
2. **Não precisa recriar ninguém do zero.** Os 6 já têm kit de peças; o que falta é pose nova feita com o kit e tempo
   novo. Só se redesenha peça que o kit não tem (seção 4).
3. **A Despertar fica no lugar do modo MAX do KOF.** É a marca do Nazafights; o resto do sistema segue o KOF.
4. **Ordem:** CK primeiro (o que mais foge do modelo, 11 de 12 golpes), mede, sobe, e segue para os outros sem
   esperar aprovação: Gutto, Raiclaven, Pengaró, Gbzin, Hazak. Um lutador por vez na `mugen`.
5. **Arcade em time 3 contra 3** entra depois da 1.0 se não couber até 20/12 (a data da 1.0 não muda).

## 2. Fase A: arte sem mudar tempo (começa já, pode correr junto com a seção 3)

1. **Andar para trás próprio** em Gbzin, Gutto, Hazak e Raiclaven (hoje é o andar para a frente tocado ao contrário).
2. **Reações com desenho** nos 6: voando depois do golpe e caindo do ar, defesa agachada, defesa no ar, passo para trás.
   No Hazak também apanhar alto, baixo e agachado (hoje 2 desenhos) e tonto (hoje 2).
3. **Golpe com no máximo 6 poses** (8 contando o meio): o `vida_pecas.py` para de pôr quadro do meio no preparo e põe no
   máximo 1 na volta. Os que mais precisam estão na tabela da fase A do estudo (Raiclaven e Gutto primeiro).

## 3. Fase B: o tempo do KOF

Tudo em ticks (60 por segundo). Depois de cada lutador: `vantagem.py` antes e depois, `calibrar_guarda.py` com os alvos
novos abaixo, `mecanica.py`, robô de luta sem falha e o gráfico `vantagem_grafico.py` na issue.

| Item | Hoje | Novo | Quem |
| --- | --- | --- | --- |
| Volta do golpe forte (210, 240, 410) | 24 a 29 | 15 a 20 (total 24 a 36) | todos menos o Hazak |
| Forte perto (215, 245) | preparo 7 | preparo 3 a 5, golpe curto próprio, total 18 a 30 | todos; o Hazak ganha os dois |
| Rasteira (440) | total 47 a 50 | preparo 9 a 12, total 28 a 38 | todos menos o Hazak |
| Rolamento (700) | 48 | 23 a 30, invencível como hoje | todos menos o Hazak |
| Pulinho / pulo | medir | 4 de subida + 23 no ar / 4 + 31 | todos |
| Passo para trás | medir | 3 + 15 + 3 | todos |
| Levantar | 28 | 26 | todos |

**Alvos novos de vantagem** (no lugar dos da tabela de `calibrar_guarda.py` para normais; especial, super e antiaéreo
ficam como estão):

| Golpe | No acerto | Na defesa |
| --- | --- | --- |
| Fraco (200, 230, 400, 430) | +3 (hoje +6 a +8) | +1 (hoje 0 a +2) |
| Forte perto | +1 a +3 | -1 a -2 |
| Forte de longe | -2 a +1 | -1 a -4 (hoje -5) |
| Rasteira | derruba | -4 a -6 (hoje -12) |
| Golpe de afastar (y + b) | derruba | 0 a +2 |

O forte perto tem que poder cancelar em especial (entra na lista `var(1)` "Pode cancelar" do `.cmd`, como os outros
normais). O congelamento no contato (`pausetime`) não muda.

## 4. Sistema do KOF que falta

1. **Quebrar agarrão:** quem é agarrado aperta o mesmo botão do agarrão (D ou A + y) no mesmo instante e escapa, os
   dois se afastam. Agarrão de comando não quebra.
2. **Barra de guarda e quebra-guarda:** defender muito enche a barra; cheia, o lutador fica aberto (animação de
   quebra-guarda, seção 5). Use o recurso do IKEMEN se o motor tiver; se não, variável e estado próprio. A barra aparece
   no HUD perto da vida, simples.
3. **Arcade em time 3 contra 3 por turnos** (o menu já tem "ARCADE EM TIME"): vida que sobra passa para o round
   seguinte, como no KOF. Depois da 1.0, se não couber.

O resto do sistema do KOF já existe e fica: 4 botões, corrida, passo para trás, pulinho, pulo, hiper, rolamento,
rolamento e afastar na defesa, golpe de afastar, cancelar normal em especial e especial em super, levantar rápido.

## 5. Fase C: pedidos de desenho (poses novas com o kit)

Golpe ou pose sem desenho é posado com as peças do kit (regra de criação, passo 5). Peça que o kit não tem (costas,
corpo deitado, de frente) é pedida ao ChatGPT como peça solta em cima da folha-modelo, medida pela régua, e só depois vira
pose. Cada pose segue as 12 leis do corpo e as camadas perto e longe.

| Animação | Poses | Como é |
| --- | --- | --- |
| Andar para trás (Gbzin, Gutto, Hazak, Raiclaven) | 6 a 8 | tronco inclinado 5 a 10° para trás, guarda mais fechada e mais alta, passada mais curta que a da frente, pé de trás sai primeiro |
| Passo para trás (6) | 3 | agacha um pouco; salto baixo com os joelhos dobrados; cai com o peso no pé de trás |
| Defesa agachada (6) | 2 | entra: braços sobem, cabeça abaixa; segura: antebraços cruzados na frente do rosto |
| Defesa no ar (6) | 2 | joelhos encolhidos, braços cruzados na frente do peito |
| Voando depois do golpe (6) | 2 a 4 | corpo arqueado para trás, braços abertos, um quadro girando de lado |
| Caindo do ar (6) | 2 | corpo de costas para o chão, pernas soltas |
| Apanhar alto / baixo / agachado (Hazak) | 3 cada | cabeça vai para trás / dobra na barriga / encolhe; volta em 2 |
| Tonto (Hazak) | 4 em loop | corpo balança, braços baixos, cabeça mole |
| Quebra-guarda (6) | 3 | braços jogados para cima e para trás, peito aberto, um passo para trás |
| Preso no agarrão (6) | 3 a 4 | segurado pela roupa, pés quase saindo do chão, rosto de dor |
| Jogado longe (6) | 3 a 4 | o corpo inteiro reto, voando para trás, depois rola |
| Forte perto do Hazak: soco e chute | 4 cada | soco: cotovelada curta para cima, quadril gira; chute: joelhada, joelho sobe colado |
| Derrota no tempo e 2ª vitória (6) | 4 a 8 | cansado de joelho; vitória com a cara do lutador (resenha pode) |

## 6. Porta de entrega (por lutador)

- `python3 ferramentas/modelo_personagem.py <lutador>` sem item fora do modelo, ou o motivo escrito na issue.
- Régua do corpo 0, robô de defeitos 0, robô de luta sem falha.
- Gráfico de vantagem antes e depois, e vídeo lado a lado de pelo menos jab, forte perto, forte de longe, rasteira,
  rolamento, andar para trás e uma reação nova, na issue desta missão.
- `LOGBOOK.md` com o que entrou e o que ninguém jogou ainda.

## 7. O Endiabrado como os possuídos do KOF (Breno, 2026-12-11; ajustado em 2026-12-12)

Conceito completo: [`conceito-possessao-do-breu.md`](conceito-possessao-do-breu.md).

**Ajuste do Breno (12/12):** o possuído tem que continuar sendo **o Pengaró**, como no KOF, só tomado pela sombra. O
visual do Endiabrado de 11/11 (casaco, chifres, pele roxa, algemas) sai.

1. **Visual:** o Pengaró normal (rosto, cabelo, roupa, cores) com olhos violeta, breu escorrendo das mãos até o cotovelo
   e dos pés até a canela, veias violeta finas no pescoço, gargalo quebrado na mão de trás e uma sombra no chão com
   olhos. Feito com **peças do Breu por cima do kit normal**, não com kit novo; o remap do Despertar troca só as cores
   do Breu e essas peças.
2. **Corpo:** a mesma ginga, mais baixa e pesada, com espasmo a cada 3 s; apanha e ri; derrota com o Breu saindo e o
   Pengaró normal caindo.
3. **Golpes:** os do kit atual do Endiabrado, com o corpo possuído e risco violeta das mãos de breu, mais 3 especiais e
   1 super (Rasgo, Salto e Uivo do Breu; Sombra Grande, que agora é a sombra do chão levantando).
4. **Chefe no Arcade:** a luta final começa com o Pengaró normal e roda a cena da transformação antes do "Luta!"; o
   possuído não fica tonto, recebe 15% menos dano e tem armadura de 1 acerto no golpe forte.
5. **Versão secreta na seleção** (start segurado no Pengaró), já possuída, sem a força de chefe.

Porta antes das peças e folhas: o conceito novo (passo 1 da seção 7 do conceito) aprovado pelo Breno. Os itens 4 e 5,
que são só código, podem começar antes. As folhas `e_` do Lote 7 com o visual antigo não devem ser refeitas nem
ligadas de novo.
