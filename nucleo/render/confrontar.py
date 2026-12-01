#!/usr/bin/env python3
"""Portão de confronto com o modelo de referência. Roda ANTES de entregar qualquer arte.
Uso: confrontar.py confronto.json pecas/*.json
Verifica por código: selo, endereço, slots da família, declaração de imagem (se há foto/pessoa/autorização).
O confronto visual (referência x saída) é a folha gerada por folha_confronto.py e conferida por humano/revisor."""
import json, sys
cfg = json.load(open(sys.argv[1], encoding="utf-8"))
falhas = 0
for f in sys.argv[2:]:
    s = json.load(open(f, encoding="utf-8")); fam = s["familia"]; reg = cfg["familias"][fam]; erros = []
    if cfg["global"]["endereco_referencia"].split(" · ")[0].lower() not in s.get("rodape", "").lower(): erros.append("endereço ausente")
    img = s.get("imagem")
    if not img: erros.append("sem declaração de imagem (uso, origem, pessoas, autorização)")
    else:
        for k in ("uso", "origem", "pessoas", "autorizacao"):
            if k not in img: erros.append(f"imagem.{k} ausente")
        if img.get("pessoas") not in (False, "de costas/sem rosto"): erros.append("pessoa identificável: exige autorização confirmada")
        if img.get("uso") == "foto" and "pendente" in str(img.get("autorizacao")): erros.append("AVISO: foto com autorização pendente — uso só interno até P-21/P-13")
    if fam == "C" and not (s.get("foto_cima") and s.get("foto_baixo")): erros.append("família C exige duas fotos")
    for slot in reg["slots"]:
        if slot not in s and not (slot in ("dia", "hora") and "cta" in s): erros.append(f"slot ausente: {slot}")
    graves = [e for e in erros if not e.startswith("AVISO")]
    print(("FALHA " if graves else "OK    ") + s["id"], "|", "; ".join(erros) or "-")
    falhas += bool(graves)
sys.exit(1 if falhas else 0)
