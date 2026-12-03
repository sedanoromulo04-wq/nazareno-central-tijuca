#!/usr/bin/env python3
"""Amostragem de 10 carrosséis com ENQUADRAMENTO AUTOMÁTICO (D-033).
O script decide sozinho, para cada moldura do template: qual foto entra, o ângulo (endireita foto torta),
o zoom e a posição do recorte, a partir do mapa de pessoas (rostos + silhueta). Depois o portão `conferir`
refaz as contas no slide pronto: rosto cortado, rosto coberto, mão ou cabeça cortada em cima.
Capa na linha da referência oficial; fotos do card em cor original (D-031/D-032); menina ajoelhada (01) só no Kids.
Uso: CENTRAL_RAIZ=. python3 projeto/ferramentas/arte_amostragem_enquadrada.py"""
import os, sys, json, importlib.util
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageOps, ImageDraw
from tratar_foto import tratar, recortar, abafar
from detectar_pessoas import mapa as mapear
import enquadrar as E
R = os.environ.get("CENTRAL_RAIZ", ".")
OUT = os.path.join(R, "saidas/amostragem-10e"); os.makedirs(OUT, exist_ok=True)
sp = importlib.util.spec_from_file_location("kk", os.path.join(R, "projeto/ferramentas/arte_carrossel_kids.py"))
kk = importlib.util.module_from_spec(sp); sys.argv = [sys.argv[0], OUT]; sp.loader.exec_module(kk)
cv = kk.cv; W, H = cv.W, cv.H

# ------------------------------------------------ acervo (escolha crítica, D-029 a D-032)
ADULTOS = [2, 3, 4, 5, 7, 9, 10, 13, 14, 15, 16]     # fora: 06, 08 (menores com rosto), 11 (cartaz atrás do rosto), 12 (tom de dor)
KIDS = [1, 17, 18]                                     # 01 = menina ajoelhada (de costas), 17 turma, 18 menino
DESTAQUE = {1, 2, 3}                                   # as três enviadas pelo dono: pelo menos uma em cada opção
AREA = {13: (0.0, 0.25, 1, 1), 14: (0.25, 0.42, 1, 1), 17: (0, 0.3, 1, 0.97), 18: (0, 0.28, 1, 1)}   # área útil (tira teto e cartaz)
RET = {2: [(0.73, 0, 1.0, 0.31)], 3: [(0.17, 0.13, 0.42, 0.58)]}   # cartaz com texto atrás da pessoa: borra e escurece

def arquivo(n):
    if n == 17: return os.path.join(R, "saidas/culto-kids-referencia/REF-I-culto-kids-01-turma-na-cozinha.jpg")
    if n == 18: return os.path.join(R, "saidas/culto-kids-referencia/REF-I-culto-kids-02-menino-hang-loose-sala.jpg")
    return cv.foto(n)

_f = {}
def foto(n):
    """foto pronta para enquadrar: retoque, ângulo corrigido, área útil, cor original tratada, mapa de pessoas."""
    if n not in _f:
        o = ImageOps.exif_transpose(Image.open(arquivo(n))).convert("RGB")
        for r in RET.get(n, []): o = abafar(o, r)
        o, ang = E.endireitar(o)
        o = recortar(o, AREA.get(n))
        t = tratar(o, original=True)
        _f[n] = (t, mapear(t), ang)
    return _f[n]

# ------------------------------------------------ templates: molduras (x, y, w, h, papel) na ordem de desenho + textos por cima
LAY = {
 "U1": {"a": (102, 136, 663, 855, "grande"), "b": (790, 433, 240, 362, "pequena"), "k": (650, 816, 392, 434, "kids"),
        "textos": [(130, 176, 570, 220)]},
 "U2": {"a": (70, 150, 940, 540, "grande"), "k": (70, 640, 520, 590, "kids"), "textos": []},
 "U3": {"a": (60, 300, 470, 840, "alta"), "k": (550, 380, 470, 840, "kids_alta"), "textos": [(84, 1044, 266, 1118), (574, 1124, 846, 1198)]},
}
E.PAPEL["kids_alta"] = (0.32, (0.09, 0.22))
ORDEM = ["a", "b", "k"]
CAPA = dict(titulo=(75, 440, 1005, 1120), cobre=[(58, 60, 208, 210), (330, 316, 750, 390), (690, 55, 1030, 135)])

def oclusoes(lay, slot):
    """partes da moldura cobertas por moldura desenhada depois ou por texto, em fração da moldura."""
    x, y, w, h, _ = LAY[lay][slot]; fr = (x, y, x + w, y + h); out = []
    depois = [LAY[lay][s] for s in ORDEM[ORDEM.index(slot) + 1:] if s in LAY[lay]]
    for c in [(a, b, a + c_, b + d) for a, b, c_, d, _ in depois] + LAY[lay]["textos"]:
        i = (max(fr[0], c[0]), max(fr[1], c[1]), min(fr[2], c[2]), min(fr[3], c[3]))
        if i[2] > i[0] and i[3] > i[1]: out.append(((i[0] - x) / w, (i[1] - y) / h, (i[2] - x) / w, (i[3] - y) / h))
    return out

_e = {}
def enq(n, lay, slot):
    k = (n, lay, slot)
    if k not in _e:
        im, mp, _ = foto(n)
        if slot == "capa":
            z = tuple(v / d for v, d in zip(CAPA["titulo"], (W, H, W, H)))
            oc = [tuple(v / d for v, d in zip(c, (W, H, W, H))) for c in CAPA["cobre"]]
            _e[k] = E.escolher(im.size, mp, W, H, "capa", oc, zona_titulo=z); _e[k]["oc"] = oc; _e[k]["zt"] = z
        else:
            x, y, w, h, papel = LAY[lay][slot]; oc = oclusoes(lay, slot)
            _e[k] = E.escolher(im.size, mp, w, h, papel, oc); _e[k]["oc"] = oc
    return _e[k]

# ------------------------------------------------ escolha autônoma das fotos por moldura
CAPA_FIXA = 15   # D-034: o dono escolheu a foto de capa da opção 1 para todas as opções (enquadramento do motor)
LAYOUTS = ["U1", "U3", "U2", "U1", "U3", "U2", "U1", "U3", "U2", "U1"]
AC = ["azul-ciano", "azul-ouro", "azul-amarelo", "azul-lima", "azul-coral", "azul-royal"]
def montar():
    usos = {}; usos_capa = {}; plano = []
    for i, lay in enumerate(LAYOUTS, 1):
        usadas = set(); v = {"lay": lay}
        def melhor(pool, slot, peso_uso=2.2, bonus=()):
            cand = []
            for n in pool:
                if n in usadas: continue
                e = enq(n, lay, slot)
                if not e["viavel"]: continue
                cand.append((e["nota"] + peso_uso * usos.get(n, 0) - (1.5 if n in bonus else 0), n))
            return min(cand)[1] if cand else None
        # capa: foto do culto, sem repetir capa
        if CAPA_FIXA:
            v["capa"] = CAPA_FIXA; usadas.add(v["capa"])
        else:
            cands = [(enq(n, lay, "capa")["nota"] + 4.0 * usos_capa.get(n, 0) + 0.8 * usos.get(n, 0), n) for n in ADULTOS if enq(n, lay, "capa")["viavel"]]
            v["capa"] = min(cands)[1]; usos_capa[v["capa"]] = usos_capa.get(v["capa"], 0) + 1; usadas.add(v["capa"])
        v["k"] = melhor(KIDS, "k", 1.0, bonus={1}); usadas.add(v["k"])
        tem_destaque = v["k"] in DESTAQUE
        v["a"] = melhor(ADULTOS, "a", bonus=(set() if tem_destaque else {2, 3})); usadas.add(v["a"])
        if "b" in LAY[lay]: v["b"] = melhor(ADULTOS, "b"); usadas.add(v["b"])
        for n in usadas: usos[n] = usos.get(n, 0) + 1
        plano.append(v)
    nao_coube = sorted({n for n in ADULTOS + KIDS if not any(enq(n, l, s)['viavel'] for l in LAY for s in LAY[l] if s != 'textos' and (s == 'k') == (n in KIDS))})
    print('não cabe em nenhuma moldura sem cortar rosto:', nao_coube)
    return plano

PLANO_APRESENTADO = [  # D-034: cards como foram apresentados ao dono em D-033 (o motor escolheu; aqui ficam travados)
 {"lay": "U1", "a": 10, "b": 5, "k": 1},
 {"lay": "U3", "a": 4, "k": 1},
 {"lay": "U2", "a": 7, "k": 1},
 {"lay": "U1", "a": 3, "b": 9, "k": 18},
 {"lay": "U3", "a": 2, "k": 1},
 {"lay": "U2", "a": 7, "k": 18},
 {"lay": "U1", "a": 4, "b": 5, "k": 1},
 {"lay": "U3", "a": 3, "k": 18},
 {"lay": "U2", "a": 7, "k": 1},
 {"lay": "U1", "a": 9, "b": 2, "k": 18},
]

def principal(travar=True):
    plano = [dict(v, capa=CAPA_FIXA) for v in PLANO_APRESENTADO] if travar else montar()
    relatorio = []
    for i, v in enumerate(plano, 1):
        vid = f"ue{i:02d}"; lay = v["lay"]
        r = dict(id=vid, paleta=AC[(i - 1) % 6], **kk.COPY, sem_banner=False, layout=lay,
                 duo=0.9, cap=0.26, feixe=170, cunha=200, deslocar=30, faixa=120,
                 capa=v["capa"], foco=(0.5, 0.5), adulto=v["a"], adulto2=v.get("b"))
        imc, mpc, angc = foto(v["capa"]); ec = enq(v["capa"], lay, "capa")
        r["img_capa"] = E.recortar_janela(imc, ec["janela"], W, H)
        conf = {"capa": E.conferir("capa", mpc, ec["janela"], ec["oc"], "capa", ec["zt"])}
        detalhe = {"capa": dict(foto=v["capa"], janela=[round(t, 3) for t in ec["janela"]], zoom=ec["zoom"], angulo=angc, nota=ec["nota"])}
        for slot, chave, foco in (("a", "img_a", "foco_a"), ("b", "img_b", "foco_b"), ("k", "img_k", "foco_k")):
            if slot not in LAY[lay]: continue
            n = v[slot]; im, mp, ang = foto(n); e = enq(n, lay, slot); x, y, w, h, papel = LAY[lay][slot]
            r[chave] = E.recortar_janela(im, e["janela"], w, h); r[foco] = (0.5, 0.5)
            conf[slot] = E.conferir(slot, mp, e["janela"], e["oc"], papel)
            detalhe[slot] = dict(foto=n, janela=[round(t, 3) for t in e["janela"]], zoom=e["zoom"], angulo=ang, nota=e["nota"], papel=papel)
        kk.capa_ref(r).save(os.path.join(OUT, vid + "-1-capa.png"))
        kk.card_unido(r).save(os.path.join(OUT, vid + "-2-culto-e-kids.png"))
        falhas = [f for s in conf.values() for f in s[0]]
        relatorio.append({"id": vid, "layout": lay, "molduras": detalhe, "conferencia": {s: c[1] for s, c in conf.items()}, "falhas": falhas})
        spec = {"id": vid, "formato": "carrossel_4x5", "layout_card": lay, "paleta": r["paleta"],
                "enquadramento": "automático (enquadrar.py, D-033): foto, ângulo, zoom e posição escolhidos por código; portão de enquadramento",
                "molduras": detalhe, "portao_enquadramento": "aprovado" if not falhas else falhas,
                "capa": "linha da referência oficial (D-032)", "fotos_card": "cor original (D-031)",
                "assuncao_a_confirmar": "Culto Kids na quinta, 19h30",
                "imagem": {"autorizacao": "adultos: pendente (P-21/P-13); crianças: declarada pelo social media, termo a anexar (RS-03)", "divulgacao_ia": False},
                "prova_interna": True}
        json.dump(spec, open(os.path.join(R, "projeto/pecas", vid + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        print(vid, lay, {s: d["foto"] for s, d in detalhe.items()}, "OK" if not falhas else falhas)
    json.dump(relatorio, open(os.path.join(OUT, "conferencia-enquadramento.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    return relatorio

if __name__ == "__main__": principal()
