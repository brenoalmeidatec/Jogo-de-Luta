# Trilha sonora

## Trilha dinâmica • Sino do Juízo

O perfil de Gbzin em `motif/nazafight/nazafights.lua` usa ACE-Step v1.5 XL online.
A entrada toca uma vez e os arranjos A e B se alternam a cada oito compassos a 120 BPM.
O arquivo de combate inclui os dois arranjos para o motor fazer a volta sem depender do tempo de cada quadro.
Em combate, a primeira queda a 25% ou menos da vida de qualquer lado pede a faixa crítica no próximo pulso.
Ela continua até o Despertar ou o fim do round. O código do lutador tem prioridade a partir da ativação.
A vinheta especial toca uma vez quando Gbzin vence. A versão de 4,5 s preserva a resolução da gravação de 7,5 s.

O primeiro perfil disponível entre P1 e P2 determina a trilha de combate. Sem perfil, vale a música do cenário.
Treino e demonstração conservam o áudio normal de combate. Para adicionar outro perfil, inclua as faixas do motif,
seus pontos de retorno em amostras e a duração da batida na tabela `trilhas`. Mantenha o Despertar na pasta do lutador.

- `python -B ferramentas/sino.py caminho/Sino-do-Juizo.zip` importa os seis WAV do pacote aprovado com NumPy e FFmpeg.
  Os OGG já estão versionados e o jogo dispensa esse pacote e qualquer gerador local.
- `python -B ferramentas/testar_sino.py` testa os hooks em Lua 5.1 com Lupa e funções simuladas do motor.
- `python -B ferramentas/conferir_loops.py` mede as emendas dos arquivos de distribuição.
- A validação no motor deve incluir o primeiro round, uma transformação do adversário, a passagem entre rounds
  com a forma permanente e a tela de vitória dos dois lados.

## Onde cada uma toca

| Faixa | Arquivo no jogo | Ligada em | Loop (s) |
|---|---|---|---|
| lobby | `motif/nazafight/musicas/lobby.ogg` | `system.def` `title.bgm` (título e menus) | 71,1 → 156,6 |
| selecao | `motif/nazafight/musicas/selecao.ogg` | `system.def` `select.bgm` | 75,4 → 160,8 |
| cenario_maria_fumaca | `stages/musicas/maria_fumaca.ogg` | `stages/maria_fumaca.def` `[Music]` | 22,3 → 53,4 |
| cenario_cristo | `stages/musicas/cristo.ogg` | cenário | 35,1 → 170,9 |
| cenario_praca | `stages/musicas/praca.ogg` | cenário | 36,0 → 153,8 |
| cenario_passarela | `stages/musicas/passarela.ogg` | cenário | 83,6 → 182,7 |
| boss_pengaro_endiabrado | `chars/pengaro/despertar.ogg` | Despertar (Statedef -2) | 14,7 → 40,2 |
| boss_ck_ratao | `chars/ck/despertar.ogg` | Despertar | 72,3 → 161,5 |
| boss_gutto_garanhao | `chars/gutto/despertar.ogg` | Despertar | 42,4 → 184,8 |
| boss_raiclaven_cientista | `chars/raiclaven/despertar.ogg` | Despertar | 54,2 → 161,0 |
| boss_hazak_diabo_loiro | `chars/hazaki/despertar.ogg` | Despertar | 94,6 → 194,2 |
| cenario_katiara | `stages/musicas/katiara.ogg` | cenário | 27,9 → 137,6 |
| Grão-Pastor | `chars/gbzin/despertar.ogg` | Despertar | 0 → 16 |
| Sino • entrada e combate | `motif/nazafight/musicas/sino_combate.ogg` | Gbzin | 4,2 → 36,2 |
| Sino • vida crítica | `motif/nazafight/musicas/sino_critica.ogg` | Gbzin | 0,3 → 16,3 |
| Sino • vitória | `motif/nazafight/musicas/sino_vitoria.ogg` | Gbzin vence | uma vez, 4,5 s |
| Vitória | `motif/nazafight/musicas/vitoria.ogg` | tela de vitória | toca uma vez, 4,8 s |

Os arquivos ficam em `chars/`, `motif/` e `stages/` porque o launcher só baixa essas pastas.

## Como foi feito

- `python3 ferramentas/converter_musicas.py [faixa]`: corta o silêncio da gravação de tela, iguala tudo em -14 LUFS,
  acha o loop (fim e começo em batidas, longe do corte e do fade da gravação, onde os 8 s que levam a cada ponto soam
  mais parecidos, acerto fino na amostra), assa um crossfade de 120 ms entre o fim do loop e o trecho que leva ao
  começo e corta o arquivo no fim do loop. Grava `musicas/loops.json` com o `loopstart` (amostras de 44,1 kHz).
  Requer ffmpeg e `pip install librosa soundfile`.
- Os geradores leem `musicas/loops.json`: `gerar_layout.py` (`title.bgm.loopstart`, `select.bgm.loopstart`),
  `gerar_cenario.py` (`bgmloop`/`bgmloopstart` quando `"musica"` do `cenario.json` aponta para uma faixa de lá, por
  exemplo `"musica": "musicas/cristo.ogg"`) e `gerar_pengaro.py` (`musica_despertar_cns()`, usado por todos os
  lutadores do kit). Não precisa de `loopend`: o arquivo termina no fim do loop.
- Despertar (`musica_despertar_cns()` no `[Statedef -2]`): ao entrar no estado 2000 (ou com `var(20) > 0`, caso do
  endiabrado pela seleção), `ModifyBGM` baixa a música do cenário a cada tique por 45 tiques (0,75 s); no fim,
  `PlayBGM` toca `despertar.ogg` da pasta do lutador com o `loopstart`. Quando o Despertar acaba, `PlayBGM source =
  "stagedef."` (prefixo vazio do `[Music]` do cenário) volta a do cenário, a não ser que o oponente esteja desperto.
  `var(51)` = estado da música (0, 2 baixando, 1 boss), `var(52)` = tiques do fade. A forma permanente mantém a prioridade da música do chefe nos rounds seguintes.

## Testes

- `python3 ferramentas/testar_musica.py [--lutador pengaro]`: luta na Maria Fumaça e registra o `bgmVar` tique a
  tique: a do cenário toca, baixa de 100 a 0 em 45 tiques, entra `chars/pengaro/despertar.ogg`, e a do cenário volta
  quando o Despertar acaba.
- `python3 ferramentas/testar_musica.py --volta`: espera o fim da Maria Fumaça e confere que o motor volta para o
  `loopstart` (deu 2355712 → 982852, isto é, 981316 mais um bloco de áudio).
- Emendas medidas (fluxo espectral na volta / percentil 95 da música): de 1,0 a 1,6, o mesmo de uma batida comum.
  Ninguém ouviu ainda: o som da nuvem é `dummy`. **Falta ouvir a volta de cada loop umas três vezes no PC.**

## Em aberto (perguntado ao Breno na #33)

- Ouvir a mixagem do Despertar do Gbzin e da tela de vitória no jogo. Game over continua separado.
- Pengaró (0:55) e Maria Fumaça (1:00) são curtas: se o Breno regravar inteiras, rode o conversor de novo.

## Composições instrumentais da #55

Para recriar também o tema antigo e substituir o Despertar XL, execute `python -B ferramentas/compor_trilha.py --tema-antigo` na raiz com NumPy, SciPy e FFmpeg com libvorbis.
O gerador sintetiza os instrumentos e renderiza os dois OGG fora do jogo. O tema em ré menor
tem 40 compassos a 144 BPM. A reverberação e as notas finais continuam no início do arquivo.
A vinheta universal retoma a frase em ré maior a 150 BPM e termina antes dos 300 tiques da tela.
O motor usa a música de vitória do motif quando a partida não define uma faixa própria.

Valide a volta com `python -B ferramentas/conferir_loops.py`. A vinheta não entra em loops.json.
