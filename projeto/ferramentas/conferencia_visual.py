#!/usr/bin/env python3
"""Desenha, sobre cada slide pronto, o que o portão de enquadramento conferiu (D-033):
verde = rosto dentro da moldura; vermelho = área coberta (outra moldura, etiqueta, texto); amarelo = linha-alvo do rosto.
Uso: CENTRAL_RAIZ=. python3 projeto/ferramentas/conferencia_visual.py"""
import os, sys, json, importlib.util
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
R = os.environ.get("CENTRAL_RAIZ", ".")
sp = importlib.util.spec_from_file_location("ae", os.path.join(R, "projeto/ferramentas/arte_amostragem_enquadrada.py"))
ae = importlib.util.module_from_spec(sp); sp.loader.exec_module(ae)
import enquadrar as E

def desenhar(vid, rel):
    out = {}
    for lado, arq in (("capa", "-1-capa.png"), ("card", "-2-culto-e-kids.png")):
        im = Image.open(os.path.join(ae.OUT, vid + arq)).convert("RGB"); d = ImageDraw.Draw(im, "RGBA")
        slots = ["capa"] if lado == "capa" else [s for s in ("a", "b", "k") if s in rel["molduras"]]
        for s in slots:
            m = rel["molduras"][s]; j = m["janela"]; _, mp, _ = ae.foto(m["foto"])
            if s == "capa": x, y, w, h = 0, 0, ae.W, ae.H; oc = [tuple(v / dd for v, dd in zip(c, (ae.W, ae.H, ae.W, ae.H))) for c in ae.CAPA["cobre"]] + [tuple(v / dd for v, dd in zip(ae.CAPA["titulo"], (ae.W, ae.H, ae.W, ae.H)))]; alvo = E.PAPEL["capa"][0]
            else: x, y, w, h, papel = ae.LAY[rel["layout"]][s]; oc = ae.oclusoes(rel["layout"], s); alvo = E.PAPEL[papel][0]
            for o in oc: d.rectangle((x + o[0] * w, y + o[1] * h, x + o[2] * w, y + o[3] * h), fill=(255, 40, 40, 70), outline=(255, 40, 40, 220), width=3)
            if s != "capa": d.line((x, y + alvo * h, x + w, y + alvo * h), fill=(255, 220, 0, 200), width=3)
            for r in mp["rostos"]:
                if E._fora(r, j): continue
                rj = E._na_janela(r, j)
                d.rectangle((x + rj[0] * w, y + rj[1] * h, x + rj[2] * w, y + rj[3] * h), outline=(40, 255, 90, 255), width=5)
        out[lado] = im
    return out

if __name__ == "__main__":
    rel = json.load(open(os.path.join(ae.OUT, "conferencia-enquadramento.json"), encoding="utf-8"))
    os.makedirs(os.path.join(ae.OUT, "conferencia"), exist_ok=True)
    for r in rel:
        for lado, im in desenhar(r["id"], r).items(): im.save(os.path.join(ae.OUT, "conferencia", f"{r['id']}-{lado}.jpg"), quality=85)
    print("ok")
