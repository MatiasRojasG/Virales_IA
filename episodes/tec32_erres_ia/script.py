"""Guion — «¿Por qué a la IA le cuesta contar las erres?» (metadato, no se muestra)

Fuentes:
- Dataconomy y TechBriefly (15-dic-2025): ChatGPT con GPT-5.2 respondía que «strawberry» tiene dos erres (tiene tres);
  lo atribuyen al corte en tokens st-raw-berry.
- TechCrunch, «Why AI can't spell 'strawberry'» (27-ago-2024): los modelos parten el texto en tokens y no ven las letras.
- TechRadar y 9to5Google (28-abr-2026): ChatGPT anunció que ya acierta «strawberry»; usuarios lo hicieron fallar con
  «cranberry» (respondió dos; tiene tres).
- Cosma et al., «The Strawberry Problem», EMNLP 2025: el origen del problema es la tokenización.
- Fu et al., arXiv 2412.18626 (2024): matiz, también influye lo difícil que es la operación de contar.
- OpenAI Help Center, «What are tokens and how to count them».
Experimento propio (experiment.js → experiment.json): tokenizador o200k_base (GPT-4o): « ferrocarril» →
fer|roc|arr|il = 8510, 27212, 1614, 311. Deletreada con espacios: 11 tokens; las cuatro erres son el mismo, 428.
Tendencia: IA aplicada; «Cómo hacer enojar a ChatGPT» 9,2 M, «1 Se 1 Lakh Tak Ginti: Gemini Shocked» 6,8 M (30 días).
Solo se tomó el tema.
"""
from reelforge.timeline import Beat, Ph
from reelforge import marca as M

EPISODE = {"num": 32, "slug": "tec32_erres_ia",
           "title": "¿Por qué a la IA le cuesta contar las erres?", "tag": "", "fecha": "22 DIC 2026"}
VOICE, RATE, PITCH = M.VOICE, M.RATE, M.PITCH
Q = M.Q; WOW = M.WOW; SLOW = M.SLOW

BEATS = [
    Beat("hook", [
        Ph("¿Cuántas erres tiene la palabra *ferrocarril*?", pause=0.45, pitch=Q),
        Ph("Preguntas así de fáciles han hecho caer a *ChatGPT*.", pause=0.4),
    ]),
    Beat("fama", [
        Ph("Le pasó con strawberry|estróberri, frutilla en inglés: tiene tres erres… y respondía *dos*.", pause=0.45, rate=SLOW),
    ]),
    Beat("raro", [
        Ph("Escribe poemas, programa… ¿y no sabe *contar*?", pause=0.5, pitch=Q),
    ]),
    Beat("letras", [
        Ph("Es que tú ves *letras*. La IA, no.", pause=0.4),
    ]),
    Beat("corte", [
        Ph("Antes de leer, un programa corta tu texto en *pedazos*.", pause=0.3),
        Ph("Así corta esta palabra un modelo de *OpenAI|Open_ei_ai*.", pause=0.5),
    ]),
    Beat("numeros", [
        Ph("Y cada pedazo se cambia por un *número*.", pause=0.35),
        Ph("Eso es lo que recibe. ¿Dónde están las *erres*?", pause=0.6, pitch=Q),
    ]),
    Beat("barras", [
        Ph("Es como contar las letras de un libro… mirando su *código* *de* *barras*.", pause=0.5, pitch=WOW),
    ]),
    Beat("deletrear", [
        Ph("¿Y si le pides *deletrear*?", pause=0.3, pitch=Q),
        Ph("Cada letra llega sola, y la erre es siempre el *mismo* número.", pause=0.35),
        Ph("Una, dos, tres… *cuatro*.", pause=0.5, rate="+0%", pitch=WOW),
    ]),
    Beat("cranberry", [
        Ph("En abril, ChatGPT celebró que ya acertaba strawberry|estróberri.", pause=0.25),
        Ph("Le preguntaron por cranberry|cránberri… y volvió a *fallar*.", pause=0.5),
    ]),
    Beat("cierre", [
        Ph("Tú ves letras. La IA recibe *números*.", pause=0.35, pitch=WOW),
        Ph("Por eso, pídele que *deletree* antes de contar.", pause=0.5),
    ]),
]
