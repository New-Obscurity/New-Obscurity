#!/usr/bin/env python3
"""Desenha os cartões do perfil. Usa só a biblioteca padrão do Python.

  python3 perfil/gerar.py            redesenha tudo com perfil/dados.json
  python3 perfil/gerar.py --wakatime busca a semana no WakaTime e atualiza o cartão

O token do WakaTime vem da variável WAKATIME_TOKEN (segredo do repositório).
"""
import datetime as dt
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

AQUI = Path(__file__).resolve().parent
SAIDA = AQUI.parent / "assets"
DADOS = AQUI / "dados.json"
GLIFOS = json.loads((AQUI / "glifos.json").read_text("utf-8"))
API = "https://wakatime.com/api/v1/users/current/stats/last_7_days"

TEMAS = {
    "escuro": dict(capa="#0F0F13", cartao="#1C1C24", borda="#2C2C38", trilha="#2C2C38",
                   texto="#EDEBF2", suave="#9A97A8", barra="#B9B5C6", destaque="#FF4D6D",
                   vulto="#0F0F13", medio="#6E6A7C", claro="#E2DFE8", botao="#F7F5FA", chave="#3A3A48"),
    "claro": dict(capa="#E9E7EE", cartao="#FFFFFF", borda="#D9D6E0", trilha="#E6E3EC",
                  texto="#1B1A22", suave="#65616F", barra="#6E6A7C", destaque="#D92B4E",
                  vulto="#24222C", medio="#8B8698", claro="#FFFFFF", botao="#FFFFFF", chave="#D9D6E0"),
}


def largura(t, fonte, tam):
    g = GLIFOS[fonte]
    return sum(g.get(c, g[" "])[0] for c in t) * tam / 1000


def texto(t, x, y, tam, cor, fonte="r", fim=False):
    """Texto em contornos: sai igual em qualquer aparelho, sem depender de fonte instalada."""
    if fim:
        x -= largura(t, fonte, tam)
    g, partes, pos = GLIFOS[fonte], [], 0
    for c in t:
        avanco, d = g.get(c, g[" "])
        if d:
            partes.append(f'<path transform="translate({pos})" d="{d}"/>')
        pos += avanco
    e = tam / 1000
    return f'<g fill="{cor}" transform="translate({x:.2f} {y:.2f}) scale({e:g})">{"".join(partes)}</g>'


def svg(w, h, titulo, corpo, estilo=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{titulo}">{estilo}{corpo}</svg>\n')


def caixa(w, h, cor, borda):
    return f'<rect x="6.5" y="6.5" width="{w-13}" height="{h-13}" rx="16" fill="{cor}" stroke="{borda}"/>'


def capa(c):
    w, h, e = 840, 372, 2.4
    est = json.loads((AQUI / "estatua.json").read_text("utf-8"))
    # Disco pontilhado atrás da cabeça, na mesma grade da estátua.
    cx, cy, r, disco = 68, 48, 52, []
    matriz = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            if (x - cx) ** 2 + (y - cy) ** 2 < r * r - r:
                nivel = 1.2 - (y - (cy - r)) / (2 * r) * 1.3
                if nivel > (matriz[y % 4][x % 4] + .5) / 16:
                    disco.append((x, y))
    trechos, i = [], 0
    while i < len(disco):
        x, y = disco[i]
        n = 1
        while i + n < len(disco) and disco[i + n] == (x + n, y):
            n += 1
        trechos.append(f"M{x} {y}h{n}v1h-{n}z")
        i += n
    estilo = ("<style>@media (prefers-reduced-motion:no-preference){"
              ".luz{animation:luz 7s ease-in-out infinite}"
              "@keyframes luz{50%{opacity:.62}}}</style>"
              f'<clipPath id="c"><rect x="7" y="7" width="{w-14}" height="{h-14}" rx="15.5"/></clipPath>')
    corpo = [caixa(w, h, c["capa"], c["borda"]), '<g clip-path="url(#c)">',
             f'<g transform="translate(481 44) scale({e})" shape-rendering="crispEdges">',
             f'<path class="luz" fill="{c["destaque"]}" d="{"".join(trechos)}"/>',
             f'<path fill="{c["vulto"]}" d="{est["vulto"]}"/>',
             f'<path fill="{c["medio"]}" d="{est["medio"]}"/>',
             f'<path fill="{c["claro"]}" d="{est["claro"]}"/></g></g>',
             texto("New", 44, 158, 132, c["texto"], "t"),
             texto("Obscurity", 44, 256, 132, c["texto"], "t"),
             texto("Aprendizado insano", 48, 308, 27, c["suave"], "r")]
    return svg(w, h, "New Obscurity. Aprendizado insano.", "".join(corpo), estilo)


def duracao(seg):
    m = int(seg // 60)
    if m >= 60:
        return f"{m // 60} h {m % 60:02d} min"
    return f"{m} min" if m else "<1 min"


def wakatime(c, dados):
    w, h = 420, 324
    ate = dt.date.fromisoformat(dados["ate"]).strftime("%d/%m/%Y")
    p = [caixa(w, h, c["cartao"], c["borda"]),
         texto("WakaTime", 28, 45, 18, c["texto"], "m"),
         texto(f"7 dias até {ate}", w - 28, 45, 13.5, c["suave"], "r", True)]
    n, passo = 25, (w - 56 + 3) / 25
    for i, (nome, seg, pct) in enumerate(dados["linguagens"][:5]):
        y = 82 + i * 47
        cor = c["destaque"] if i == 0 else c["barra"]
        p.append(texto(nome, 28, y, 15, c["texto"], "m"))
        p.append(texto(f"{pct:.2f}%".replace(".", ","), w - 28, y, 13.5, c["texto"], "n", True))
        p.append(texto(duracao(seg), w - 102, y, 13.5, c["suave"], "n", True))
        for k in range(n):
            x, cheio = 28 + k * passo, min(max(pct / 100 * n - k, 0), 1)
            p.append(f'<rect x="{x:.2f}" y="{y+10}" width="{passo-3:.2f}" height="9" rx="2" fill="{c["trilha"]}"/>')
            if cheio > .04:
                p.append(f'<rect x="{x:.2f}" y="{y+10}" width="{(passo-3)*cheio:.2f}" height="9" rx="{2 if cheio > .4 else .5}" fill="{cor}"/>')
    resumo = "; ".join(f"{a} {q:.2f}%" for a, _, q in dados["linguagens"][:5])
    return svg(w, h, f"WakaTime, 7 dias até {ate}: {resumo}", "".join(p))


def ajustes(c, tema):
    w, h = 420, 324
    p = [caixa(w, h, c["cartao"], c["borda"]), texto("Ajustes", 28, 45, 18, c["texto"], "m")]
    linhas = [("Tema", None), ("Aprendizado insano", None), ("Curso", "Engenharia de Software"),
              ("Ferramentas", "Python, HTML, CSS, Git"), ("Idiomas", "Português, inglês"),
              ("Pausa", "Leitura, xadrez")]
    for i, (rotulo, valor) in enumerate(linhas):
        topo = 62 + i * 41
        base = topo + 26
        p.append(f'<path d="M28 {topo}.5H{w-28}" stroke="{c["borda"]}"/>')
        p.append(texto(rotulo, 28, base, 15, c["texto"], "m"))
        if valor:
            p.append(texto(valor, w - 28, base, 14.5, c["suave"], "r", True))
        elif rotulo == "Tema":
            x = w - 28 - 132
            p.append(f'<rect x="{x}" y="{topo+7}" width="132" height="27" rx="8" fill="{c["trilha"]}"/>')
            sel = 0 if tema == "claro" else 1
            p.append(f'<rect x="{x+2+sel*64}" y="{topo+9}" width="64" height="23" rx="6.5" fill="{c["cartao"]}"/>')
            for k, nome in enumerate(("Claro", "Escuro")):
                larg = largura(nome, "m", 13)
                p.append(texto(nome, x + 34 + k * 64 - larg / 2, topo + 25, 13,
                               c["texto"] if k == sel else c["suave"], "m"))
        else:
            x = w - 28 - 44
            p.append(f'<rect x="{x}" y="{topo+8}" width="44" height="25" rx="12.5" fill="{c["destaque"]}"/>')
            p.append(f'<circle cx="{x+31.5}" cy="{topo+20.5}" r="9.5" fill="{c["botao"]}"/>')
    return svg(w, h, "Ajustes: aprendizado insano ligado; curso, Engenharia de Software; ferramentas, "
               "Python, HTML, CSS e Git; idiomas, português e inglês; pausa, leitura e xadrez.", "".join(p))


def buscar(token):
    pedido = urllib.request.Request(API, headers={"Authorization": f"Bearer {token}", "User-Agent": "perfil-readme"})
    for tentativa in range(4):
        with urllib.request.urlopen(pedido, timeout=60) as r:
            d = json.load(r)["data"]
        if d.get("is_up_to_date", True):
            break
        time.sleep(20 * (tentativa + 1))
    return d


def aproveitar(d, antigos, hoje):
    """Semana com código troca os dados. Semana vazia mantém a última, com a data dela."""
    ling = [[x["name"], round(x["total_seconds"]), round(x["percent"], 2)]
            for x in d.get("languages") or [] if x.get("total_seconds", 0) > 0][:5]
    novos = dict(antigos)
    if ling:
        novos.update(ate=(d.get("end") or hoje.isoformat())[:10], linguagens=ling)
    # Anota a verificação uma vez por semana: sem nenhum commit em 60 dias, o GitHub desliga a agenda.
    ultima = dt.date.fromisoformat(antigos.get("verificado", "2000-01-01"))
    if (hoje - ultima).days >= 7:
        novos["verificado"] = hoje.isoformat()
    return novos


def main():
    dados = json.loads(DADOS.read_text("utf-8"))
    so_waka = "--wakatime" in sys.argv
    if so_waka:
        token = os.environ.get("WAKATIME_TOKEN", "").strip()
        if not token:
            print("::notice::Falta o segredo WAKATIME_TOKEN. O cartão ficou como estava.")
            return
        try:
            dados = aproveitar(buscar(token), dados, dt.date.today())
        except urllib.error.HTTPError as e:
            sys.exit(f"::error::O WakaTime respondeu {e.code}. Confira o token em https://wakatime.com/oauth")
        DADOS.write_text(json.dumps(dados, ensure_ascii=False, indent=1) + "\n", "utf-8")
    SAIDA.mkdir(exist_ok=True)
    for tema, c in TEMAS.items():
        (SAIDA / f"wakatime-{tema}.svg").write_text(wakatime(c, dados), "utf-8")
        if not so_waka:
            (SAIDA / f"capa-{tema}.svg").write_text(capa(c), "utf-8")
            (SAIDA / f"ajustes-{tema}.svg").write_text(ajustes(c, tema), "utf-8")


if __name__ == "__main__":
    main()
