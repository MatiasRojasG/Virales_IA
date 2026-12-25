"""Guion — «¿Qué hace el auto si te desmayas manejando?» (metadato, no se muestra)

Fuentes:
- Volkswagen, «Emergency Assist» (vw.com): vigila la actividad del volante, lanza una serie de avisos y, si el conductor
  no responde, mantiene el auto en su pista, lo detiene de forma controlada, pone el freno de mano y las intermitentes.
  Requiere tener activado Lane Assist. Manual del ID.3: avisos sonoros y una frenada breve.
- Volkswagen Arteon, Emergency Assist 2.0 (Drive, CarScoops): actúa cuando no se usa acelerador, freno ni volante durante
  un tiempo; avisos sonoros, visuales y tirones de freno; en caminos de varias pistas se va a la pista de la orilla.
- Volvo, manual EX90/ES90, «Emergency stop assist»: tras detenerse puede conectar con un centro de emergencias; se anula
  moviendo el volante, frenando o acelerando.
- Euro NCAP, protocolo Safe Driving – Driver Engagement v1.2 (julio 2026): evalúa la respuesta ante un conductor que no reacciona.
- NHTSA (Hanna, SAE 2010; encuesta NMVCCS): 1,3 % de los conductores del estudio tuvo una emergencia médica antes del
  choque; lo típico fue un solo vehículo que se salió del camino.
Tendencia: autos y movilidad, mediana top-10 de Shorts 3,41 M en 30 días («She Passed Out While Driving… The Car Saved
Her!» 3,1 M).
"""
from reelforge.timeline import Beat, Ph
from reelforge import marca as M

EPISODE = {"num": 35, "slug": "tec35_auto_desmayo",
           "title": "¿Qué hace el auto si te desmayas manejando?", "tag": "", "fecha": "25 DIC 2026"}
VOICE, RATE, PITCH = M.VOICE, M.RATE, M.PITCH
Q = M.Q; WOW = M.WOW; SLOW = M.SLOW

BEATS = [
    Beat("hook", [
        Ph("Vas manejando… y te *desmayas*.", pause=0.45),
        Ph("¿Quién *frena* el auto?", pause=0.55, pitch=Q),
    ]),
    Beat("suelto", [
        Ph("Tus manos sueltan el volante… y el auto sigue *avanzando*.", pause=0.4),
    ]),
    Beat("nota", [
        Ph("Pero algunos autos lo notan:", pause=0.25),
        Ph("nadie mueve el *volante*… y nadie toca los *pedales*.", pause=0.45),
    ]),
    Beat("duda", [
        Ph("¿Te desmayaste, o solo vas relajado?", pause=0.35, pitch=Q),
        Ph("El auto no lo sabe. Así que te *pregunta*.", pause=0.45),
    ]),
    Beat("avisos", [
        Ph("Primero, un aviso en *pantalla*.", pause=0.35),
        Ph("Después, una *alarma*.", pause=0.45),
        Ph("¿Nada?", pause=0.35, pitch=Q),
        Ph("Da un *frenazo* corto, para despertarte.", pause=0.5),
    ]),
    Beat("decide", [
        Ph("Si no respondes… deja de *esperar*.", pause=0.5, pitch=WOW),
        Ph("Prende las *intermitentes*, se mantiene en su pista… y frena de a poco, hasta *detenerse*.", pause=0.4),
    ]),
    Beat("extra", [
        Ph("Algunos modelos buscan la *orilla*… o llaman a *emergencias*.", pause=0.5),
    ]),
    Beat("dato", [
        Ph("¿Pasa seguido? No.", pause=0.3, pitch=Q),
        Ph("En un estudio de choques en Estados Unidos, le pasó al *1,3%|uno_coma_tres_por_ciento* de los conductores.", pause=0.25, rate=SLOW),
        Ph("Y cuando pasa, el auto suele *salirse* del camino.", pause=0.5),
    ]),
    Beat("limite", [
        Ph("Ojo: no todos lo traen, y a veces hay que *activarlo*.", pause=0.3),
        Ph("Si despiertas, mueves el volante y mandas *tú*.", pause=0.5),
    ]),
    Beat("cierre", [
        Ph("¿Quién frena si te desmayas?", pause=0.3, pitch=Q),
        Ph("El *auto*… pero después de preguntarte varias *veces*.", pause=0.4, pitch=WOW),
    ]),
]
