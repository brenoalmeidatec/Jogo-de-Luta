# Guarda, deslocamento e HUD · 12/12/2026

Primeira integração das [regras de combate](https://github.com/brenoalmeidatec/Jogo-de-Luta/issues/53) ao [HUD](https://github.com/brenoalmeidatec/Jogo-de-Luta/issues/54). A referência anterior é `a91311c`.

![CK contra Hazak, antes e depois da quebra de guarda](guarda.gif)

O robô coloca o Hazak próximo do limite para mostrar a quebra com um jab. Nos dois lados o golpe é defendido. Na direita a reserva se esgota e o motor abre a guarda. O vídeo está em câmera lenta. A captura espera o gravador a cada quadro e não serve para medir FPS.

## Como ler a luta

- A faixa sob o nome mostra a pressão sobre a guarda. Ela cresce da borda para o relógio e pisca em vermelho e laranja a partir de 67%. O IKEMEN v1.0.0 controla o desgaste, a recuperação e a quebra.
- A vida perdida fica branca por um instante. O contador de acertos foi deslocado para cima. Os losangos de poder mostram carga parcial e brilham na entrada de cada faixa.
- O retrato muda com o mesmo remapeamento que troca o corpo. No Pengaró o rosto normal com a marca violeta é provisório. A arte antiga ainda aparece no corpo até a aprovação do Breu.

![Comparação dos retratos no Despertar](retratos.png)

![Teste de contraste com três fundos, relógio em alerta e uma vitória](contraste.png)

## Regras e verificação

- Agarrão comum de pé permite saída com frente ou trás e Y nos tempos 0 a 7 da captura. Os dois recuam sem dano. O agarrão de comando continua preso mesmo com essa entrada.
- Nos seis, o preparo e o tempo no ar medidos foram 4 + 31 no pulo e 4 + 23 no pulinho. O passo para trás teve 3 + 15 e o estado 106 programa mais 3 de apoio.
- [Suíte no IKEMEN Linux](https://github.com/brenoalmeidatec/Jogo-de-Luta/actions/runs/49029710853) em `c9a3d2a` com 1.510 verificações e zero falhas. CK 245, Gutto 205, Raiclaven 235, Pengaró 208, Gbzin 255 e Hazak 362.
- O [teste de entrada](https://github.com/brenoalmeidatec/Jogo-de-Luta/actions/runs/49030661375) em partida rápida injeta os mapas da seleção. O jogador secreto entra despertado. O chefe passa pela animação 2000 antes do início do combate. A seleção e a troca do último adversário têm 48 casos simulados em `ferramentas/testar_selecao53.py` com Lua 5.1 via lupa.
- Para regenerar, os seis geradores chamam `sistema53.aplicar` depois das auras. O HUD é produzido por `gerar_layout.py`. Para repetir os testes, use os workflows `hud-combate.yml` e `entrada53.yml` no Linux.

![Jogador secreto à esquerda e chefe à direita em partidas de teste](dupla.png)

## Ainda em aberto

Validar do menu até a última luta do Arcade, aferir a redução de dano, a resistência à tontura e a armadura do chefe contra ataques consecutivos, revisar as poses pendentes com os kits e entregar os vídeos e gráficos de vantagem da missão. O conceito do Breu precisa da aprovação do Breno antes da produção das peças e golpes novos. O Arcade 3 contra 3 segue a prioridade de lançamento da #53.

Faltam a sequência completa com combo, super de tela cheia e fim de round nos dois lados e a medição no i5 com vídeo integrado. Nenhum resultado de FPS é inferido das capturas.

## Auditoria de arte da #53

O modelo de tempos e contagens passou nos seis, mas há pendências nas imagens. Os relatórios de `regua_sff.py` sobre `a91311c` e sobre esta entrega são idênticos byte a byte. A comparação dos arquivos SFF também confirmou que nenhum desenho existente mudou. As 124 ocorrências são indicações para revisão visual. Algumas podem corresponder a efeitos ou pausas intencionais.

| Lutador | Quase parado | Parte isolada | Mudança de tamanho | Total |
|---|---:|---:|---:|---:|
| CK | 0 | 0 | 0 | 0 |
| Gutto | 29 | 10 | 0 | 39 |
| Raiclaven | 17 | 13 | 0 | 30 |
| Pengaró | 2 | 3 | 1 | 6 |
| Gbzin | 37 | 0 | 6 | 43 |
| Hazak | 2 | 4 | 0 | 6 |
| **Total** | **87** | **30** | **7** | **124** |

[Lista de ocorrências por ação e sprite](regua_sff.md)

A [medição das peças de braço, cabeça e tronco](corpo.md) encontrou seis braços traseiros abaixo do limite de espessura. São dois no CK, um no CK despertado, um no Hazak e dois no Raiclaven. O kit original precisa ser comparado à pose composta antes de corrigir a peça. A [régua de pernas](pernas.md) não reprovou nenhuma variante.

O [teste das ações agachadas](agachado.md) reprovou o Gutto despertado na ação 10410. Dois de oito elementos levantam. No terceiro, sprite 49008,5, a altura e o centro sobem pelo menos 46% do caminho até a postura de pé. Os demais casos da tabela são avisos em especiais. Para esta execução a leitura do SFF foi limitada aos sprites usados na guarda, no agachamento e nas ações avaliadas, incluindo o remapeamento das duas formas. As medidas e os limites da régua foram preservados.
