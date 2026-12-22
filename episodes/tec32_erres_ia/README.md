# tec32 · ¿Por qué a la IA le cuesta contar las erres?

Reel de stheq.ia (motion graphics dibujados por código, 1080×1920, 60 fps, H.264 + AAC 48 kHz, 55,3 s, −14,5 LUFS, pico −2,3 dBFS). Categoría: **IA aplicada**. Elección automática del 22-dic-2026 (`propuestas/2026-12-22/propuestas.md`, 46 puntos).

## Historia
¿Cuántas erres tiene ferrocarril? → ChatGPT decía que strawberry tenía dos → escribe y programa, ¿y no sabe contar? → tú ves letras, la IA no → un programa corta el texto en pedazos y los cambia por números → como contar letras mirando un código de barras → deletreada, cada erre es el mismo número: cuatro → cranberry volvió a hacerlo fallar → pídele que deletree antes de contar (loop).

## Fuentes
- Dataconomy, «GPT-5.2 still counts two r's in strawberry» (15-dic-2025, https://dataconomy.com/2025/12/15/gpt-5-2-still-counts-two-rs-in-strawberry) y TechBriefly (15-dic-2025, https://techbriefly.com/2025/12/15/chatgpt-gpt-5-2-miscounts-rs-in-strawberry/): respondía dos; corte st-raw-berry. The Outpost publicó un resultado distinto (tres) para la misma prueba: la respuesta varía entre intentos.
- TechCrunch, «Why AI can't spell 'strawberry'» (27-ago-2024, https://techcrunch.com/2024/08/27/why-ai-cant-spell-strawberry).
- TechRadar (https://www.techradar.com/ai-platforms-assistants/chatgpt-just-announced-it-can-finally-pass-the-simple-how-many-rs-in-strawberry-test-but-users-are-still-tripping-it-up-by-switching-to-cranberry) y 9to5Google (https://9to5google.com/2026/04/28/chatgpt-strawberry-logic-fix-problem/), 28-abr-2026: «at long last» ChatGPT acierta strawberry; con cranberry respondió dos (tiene tres).
- Cosma et al., «The Strawberry Problem», EMNLP 2025 (https://aclanthology.org/2025.emnlp-main.1434/): atribuye el problema a la tokenización.
- Fu et al., «Why Do Large Language Models (LLMs) Struggle to Count Letters?» (arXiv 2412.18626, 2024): también pesa la dificultad de la operación de contar.
- OpenAI Help Center, «What are tokens and how to count them».

Las páginas no se pudieron abrir desde el entorno (red restringida): se verificaron por los resúmenes del buscador, con al menos dos medios coincidentes para cada hecho noticioso.

## Experimento propio (`experiment.js` → `experiment.json`)
Tokenizador público de OpenAI `o200k_base` (el que js-tiktoken asigna a GPT-4o). « ferrocarril» dentro de una frase → `fer|roc|arr|il` = 8510, 27212, 1614, 311 (el mismo corte en `cl100k_base`). «f e r r o c a r r i l» → 11 tokens; las cuatro erres son el 428.

## Simplificaciones
- La tokenización es la explicación principal, no la única (Fu et al.). Los modelos recientes aciertan más seguido; deletrear ayuda, pero no garantiza el resultado.
- «La erre es siempre el mismo número» vale para la palabra deletreada en minúsculas y con espacios. El video muestra mayúsculas por legibilidad; los números son los de las minúsculas.
- No se afirma que ChatGPT falle con «ferrocarril»: es el ejemplo para mostrar el corte.
- Los chats dibujados son recreaciones de lo que reportaron los medios.

## Texto para publicar
¿Cuántas erres tiene FERROCARRIL? Cuéntalas… y después pregúntale a tu IA 👀

Preguntas así han hecho caer a ChatGPT: llegó a decir que «strawberry» tiene dos erres (tiene tres). La razón principal: la IA no recibe letras. Un programa corta el texto en pedazos (tokens) y los cambia por números. «Ferrocarril» llega como fer-roc-arr-il. Si le pides que deletree primero, cada letra llega por separado y contar se le hace más fácil.

¿Qué te respondió la tuya? 👇
Guárdalo para no olvidarlo.

Fuentes: TechCrunch (2024); Dataconomy (2025); TechRadar y 9to5Google (abril 2026); Cosma et al., EMNLP 2025; tokenizador de OpenAI (prueba propia).
Animación original de stheq.ia.

#stheqia #inteligenciaartificial #chatgpt #IA #tecnologia #datoscuriosos #ciencia

## Publicación (Metricool, stheticIA)
- Commit del media: `c575575c12a2eff06262be6d0d80cae668cb6cba`.
- YouTube Short: 22-dic-2026 16:00 (America/Santiago), post 480309318.
- Instagram Reel: 22-dic-2026 18:00 (America/Santiago), post 480309473.
- Aviso: la cuenta de Metricool está en su tope mensual desde el 9-dic; sin subir de plan, estas publicaciones quedarán en ERROR.
