# Arranjo alternativo com Timbres of Heaven

Prévia da #55. O jogo continua usando a primeira versão de `compor_trilha.py`. Os MIDI desta pasta usam General MIDI e podem soar diferentes em outro banco.

- [Grão-Pastor](Grao-Pastor.mid) — 144 BPM, 40 compassos, 66,67 s. O áudio renderizado começa 150 ms antes do primeiro tempo para fechar a emenda na sustentação.
- [Vitória](Vitoria.mid) — 150 BPM, 3 compassos, 4,8 s, sem repetição.

Use o banco [Timbres of Heaven XGM 4.00(G) de Don Allen](https://midkar.com/SoundFonts/index.html), extraído fora do repositório. O arquivo SF2 não acompanha o projeto. Instale FFmpeg, NumPy, SciPy, mido 1.3.3 e tinysoundfont 0.3.7. Na raiz, execute

```sh
python -B ferramentas/renderizar_timbres.py "caminho/Timbres of Heaven (XGM) 4.00(G).sf2" "previa-local"
```

Use uma pasta de saída separada do jogo. A ferramenta grava MIDI, MP3 de 256 kb/s e OGG estéreo a 44,1 kHz. O arranjo usa órgão, sinos tubulares, cordas, baixo, violão de aço, coro, trompas, metais e bateria. O coro e as trompas reforçam a melodia em trechos específicos.
