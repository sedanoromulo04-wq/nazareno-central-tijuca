#!/usr/bin/env python3
"""Culto Kids: variações com as fotos das crianças (fora do git, em saidas/culto-kids-referencia/).
Feed 4:5 (famílias V e C), carrossel de 2 slides e story. Texto por código; sem imagem gerada por IA.
Horário e dia do Culto Kids são ASSUNÇÃO (quinta, 19h30, junto do culto): trocar em HORARIO se for outro.
Uso: CENTRAL_RAIZ=. python3 projeto/ferramentas/arte_kids.py [saida_dir]"""
import os, sys, json, importlib.util
R = os.environ.get("CENTRAL_RAIZ", ".")
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(R, "saidas/culto-kids")
os.makedirs(OUT, exist_ok=True)
def carregar(nome, caminho):
    sp = importlib.util.spec_from_file_location(nome, os.path.join(R, caminho)); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
ca = carregar("ca", "nucleo/render/compor_arte.py"); ca.ROOT = R
cv = carregar("cv", "projeto/ferramentas/arte_carrossel_vitoria.py")
FOTOS = os.path.join(R, "saidas/culto-kids-referencia")
F1 = os.path.join(FOTOS, "REF-I-culto-kids-01-turma-na-cozinha.jpg")
F2 = os.path.join(FOTOS, "REF-I-culto-kids-02-menino-hang-loose-sala.jpg")
rel = lambda p: "../../../saidas/culto-kids-referencia/" + os.path.basename(p)
DIA, HORA = "Quinta", "19h30"   # ASSUNÇÃO a confirmar com a liderança
RODAPE = "Rua General Roca, 340 · Tijuca"
IMG = {"uso": "foto", "origem": "fotos do Culto Kids enviadas pelo dono em 2026-12-03 (REF-I, fora do git)",
       "pessoas": "crianças identificáveis", "autorizacao": "declarada pelo social media em 2026-12-03; termo dos responsáveis a anexar (RS-03)",
       "divulgacao_ia": False}
BRANCO = {"texto": "#FFFFFF", "destaque": "#F6D54A"}
AMARELO = {"texto": "#F6D54A", "destaque": "#F6D54A"}

def img(fs): d = dict(IMG); d["arquivos"] = [os.path.basename(f) for f in fs]; return d
S = []
S.append(dict(id="kk1", familia="V", paleta=BRANCO, foto=rel(F1), foto_foco=[0.5, 0.2], kicker="Para as crianças", titulo=["Culto Kids"],
              apoio="Criança também adora", dia=DIA, hora=HORA, imagem=img([F1])))
S.append(dict(id="kk2", familia="V", paleta=AMARELO, foto=rel(F2), foto_foco=[0.42, 0.22], kicker="Traga a criançada", titulo=["Culto Kids"],
              apoio="Um lugar feito para elas", dia=DIA, hora=HORA, imagem=img([F2])))
S.append(dict(id="kk3", familia="C", paleta={"fundo": "#F6D54A", "texto": "#C8202A", "leve": "#1B2A5C"}, foto_cima=rel(F1), foto_baixo=rel(F2),
              titulo=[[["Culto", 0], ["Kids", 1]]], apoio="Criança também adora", linha=f"{DIA} · {HORA}", foco_cima=0.45, foco_baixo=0.3, imagem=img([F1, F2])))
S.append(dict(id="kk4", familia="C", paleta={"fundo": "#C8202A", "texto": "#FFFFFF", "leve": "#FBE3A0"}, foto_cima=rel(F2), foto_baixo=rel(F1),
              titulo=[[["Culto", 0], ["Kids", 1]]], apoio="Traga a criançada", linha=f"{DIA} · {HORA}", foco_cima=0.3, foco_baixo=0.5, imagem=img([F2, F1])))
for s in S:
    s["rodape"] = RODAPE; s["hipotese"] = "Foto real da criançada convida mais as famílias que ilustração"
    json.dump(s, open(os.path.join(R, "projeto/pecas", s["id"] + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    fp = F1 if s["id"] in ("kk1", "kk3") else F2
    ca.render(dict(s), fp, os.path.join(OUT, s["id"] + "-feed-4x5.png"))
    if s["id"] == "kk1":
        st = dict(s); st["formato"] = "story"; ca.render(st, fp, os.path.join(OUT, "kk1-story-9x16.png"))
    print("ok", s["id"])

# carrosséis no padrão do post de referência (capa + colagem)
cv.foto = lambda n: n
COPY = dict(linha1="CULTO", ligacao="", linha2="KIDS", sub="toda quinta-feira", legenda="CRIANÇAS DE TODAS AS IDADES",
            t1="ESTA QUINTA,", t2=["TRAGA A", "CRIANÇADA"], t3="19H30", gigante="", topo=650, escala=0.8, forca=0.55, sem_banner=True)
VARS = [
 dict(id="kc1", paleta="kids", capa=F2, foco=(0.5, 1.0), colagem=[F1, F2, F1], focos=[(0.5, 0.5), (0.45, 0.35, 1.6), (0.35, 0.72, 2.2)]),
 dict(id="kc2", paleta="kidsazul", capa=F2, foco=(0.5, 1.0), colagem=[F2, F1, F1], focos=[(0.5, 0.5), (0.3, 0.55, 1.9), (0.72, 0.68, 2.0)]),
]
for v in VARS:
    v.update(COPY)
    cv.capa(v).save(os.path.join(OUT, v["id"] + "-1-capa.png")); cv.slide2(v).save(os.path.join(OUT, v["id"] + "-2-colagem.png"))
    spec = {"id": v["id"], "familia": "F+K (carrossel de 2 slides)", "formato": "carrossel_4x5", "paleta": v["paleta"], "rodape": RODAPE,
            "textos": {k: v[k] for k in ("linha1", "linha2", "sub", "legenda", "t1", "t2", "t3")},
            "imagem": img([F1, F2]), "referencia_de_padrao": "REF-H (padrão do carrossel do perfil de referência)"}
    json.dump(spec, open(os.path.join(R, "projeto/pecas", v["id"] + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("ok", v["id"])
