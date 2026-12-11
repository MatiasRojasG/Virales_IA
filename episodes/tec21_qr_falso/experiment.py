"""Genera los dos códigos QR reales que se dibujan en el reel (qr.json).

- «original»: dice «stheq.ia».
- «sticker» (el falso): un mensaje inofensivo. Si alguien escanea la pantalla, lee el aviso; no lleva a ningún sitio.
Los dos son QR válidos (nivel de corrección M): el celular no tiene cómo saber cuál es el «verdadero».
"""
import json
from pathlib import Path
import qrcode

HERE = Path(__file__).resolve().parent
TXT = {"original": "stheq.ia",
       "sticker": "Este era un QR falso. Antes de abrir un QR, lee la direccion. - stheq.ia"}
out = {}
for k, s in TXT.items():
    q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=0)
    q.add_data(s); q.make(fit=True)
    m = [[int(v) for v in row] for row in q.get_matrix()]
    out[k] = {"texto": s, "n": len(m), "m": m}
    print(k, len(m), "módulos por lado")
(HERE / "qr.json").write_text(json.dumps(out))
