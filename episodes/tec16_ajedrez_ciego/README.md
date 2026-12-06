# tec16 · ¿Por qué ChatGPT hace jugadas ilegales en ajedrez?

Reel de stheq.ia (motion graphics, 59,6 s, 1080×1920, 60 fps). Categoría: **IA aplicada**.
Elegido automáticamente el 6-dic-2026 (puntaje 45/50, ver `propuestas/2026-12-06/propuestas.md`).

## Fuentes
- Toshniwal, Wiseman, Livescu y Gimpel, «Chess as a Testbed for Language Model State Tracking», AAAI-22 (vol. 36,
  pp. 11385–11393; preprint «Learning Chess Blindfolded», 2021). Un modelo de lenguaje que solo lee la lista de
  jugadas tiene que seguir el tablero «a ciegas»; con datos suficientes aprende a seguir las piezas, darle
  información del tablero mejora el seguimiento y el rendimiento depende de atender a toda la historia.
- Kuo, Hsueh y Tsai, «Large Language Models on the Chessboard: A Study on ChatGPT's Formal Language Comprehension and
  Complex Reasoning Skills» (arXiv 2308.15118, 2023): evalúan la legalidad y la calidad de las jugadas de ChatGPT.
- «Hallucinations on the Board: Tool-Augmented Evaluation of LLM Chess Commentary» (arXiv 2608.04240, 2026): los
  modelos de frontera evitan la mayoría de los errores estáticos, pero sus continuaciones se vuelven inconsistentes
  tras varias jugadas; con herramientas que verifican el tablero mejoran.
- Tendencia: «ChatGPT Called My Checkmate Invalid» (10,4 M), «chat gpt knows better» (8,9 M). Solo se tomó el tema.

## Simplificaciones
- Las piezas se dibujan como discos con su inicial en español (R, D, T, A, C).
- «Nadie le programó las reglas» se refiere a un chatbot de uso general sin motor de ajedrez conectado; aprendió de
  textos (que incluyen reglas y partidas), no de un programa de reglas.
- Los modelos más nuevos se equivocan menos que las primeras versiones; por eso la voz dice «suele» y no da tasas.
- La partida del tablero y el error del alfil son un ejemplo construido para el video.

## Producción
- Voz: Edge TTS es-CL-CatalinaNeural (+15 %, −10 Hz). Música procedural; SFX sintetizados.
- QC: 59,6 s, h264 1080×1920 60 fps + aac 48 kHz, −14,5 LUFS, pico −2,7 dBFS, máx. diferencia media entre cuadros
  3,4/255 (sin saltos aislados).
- `python episodes/tec16_ajedrez_ciego/build.py --stills` y `python episodes/tec16_ajedrez_ciego/build.py`.

## Publicación (Metricool, programada el 6-dic-2026)
- Instagram Reel 10:00 (id 456310038) · YouTube Short 16:00 (id 456310105) · media con SHA 9e257fa.
- Título YouTube: «¿Por qué ChatGPT hace trampa en ajedrez? ♟️ #shorts».
