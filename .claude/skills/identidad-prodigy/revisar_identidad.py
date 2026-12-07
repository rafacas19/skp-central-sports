# -*- coding: utf-8 -*-
"""Chequeo de la identidad Prodigy Players (Propuesta A) sobre la página PINTADA.

Abre cada pantalla del panel en un navegador sin ventana, a 1.440 y a 390 px de ancho, y mide
con getComputedStyle lo que de verdad se ve. Reprueba (sale con 1) si encuentra:

  - un color de texto, fondo, borde, relleno o trazo que no está en tokens.css
  - un tamaño de letra fuera de la escala, o una familia distinta de Anton y Poppins
  - un radio de esquina fuera de la lista (los círculos y las píldoras pasan)
  - texto con contraste menor a 4,5 (3 en letra de 24 px o más, o de 18,66 px en negrilla)
  - un atributo style con algo distinto de variables CSS (--x, --y, --w, --shirt, --ink...)
  - una página que se sale de lado a 390 px
  - tokens.css o las fuentes sin cargar

El texto sobre un color de la escala de la nota con contraste bajo sale como AVISO y no
reprueba, porque esos colores los aprobó el cliente. El color del equipo (--shirt, --ink) y los
selectores de color quedan fuera del chequeo de color, porque salen de los datos.

Solo abre enlaces (GET). Nunca envía un formulario. Córrelo contra la app en local.

Uso
  pip install playwright && playwright install chromium     (una vez)
  python .claude/skills/identidad-prodigy/revisar_identidad.py --base http://localhost:10000 \\
      --usuario <usuario> --clave <clave>
  (o con las variables PRODIGY_USUARIO y PRODIGY_CLAVE)

Opciones
  --rutas /dashboard,/dashboard/partidos   empezar por estas rutas (por defecto las de la navegación)
  --sin-rastreo                            revisar solo esas rutas, sin seguir enlaces
  --max 40                                 tope de páginas
  --anchos 1440,390                        anchos a revisar
  --capturas docs/identidad-prodigy/capturas
  --sin-login                              no iniciar sesión (para pruebas)
"""
import argparse
import json
import os
import pathlib
import re
import sys
from urllib.parse import urljoin, urlparse

AQUI = pathlib.Path(__file__).resolve().parent

ANTON = ("--p-t-pantalla", "--p-t-pantalla-cel", "--p-t-cifra", "--p-t-nota", "--p-t-nota-sm")
POPPINS = ("--p-t-campo", "--p-t-titulo", "--p-t-base", "--p-t-sec", "--p-t-min")
ESCALA = ("--p-n1", "--p-n2", "--p-n3", "--p-n4", "--p-n5")
RUTAS = ["/dashboard", "/dashboard/partidos", "/dashboard/jugadores", "/dashboard/selecciones",
         "/dashboard/decisiones", "/dashboard/usuarios", "/dashboard/cuenta/contrasena"]
SALTAR = re.compile(r"(logout|salir|cerrar-sesion|/foto/|/static/|\.pdf|pdf$|descargar|exportar|/excel$|\.xlsx|\.csv|/docs|/openapi)", re.I)


def leer_tokens(ruta):
    css = ruta.read_text(encoding="utf-8")
    raiz = css[css.index(":root"):]
    raiz = raiz[:raiz.index("\n}") + 2]
    raiz = re.sub(r"/\*.*?\*/", "", raiz, flags=re.S)
    var = dict(re.findall(r"(--p-[\w-]+)\s*:\s*([^;]+);", raiz))
    colores, escala = set(), set()
    for nombre, valor in var.items():
        for h in re.findall(r"#([0-9A-Fa-f]{6})\b", valor):
            rgb = tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
            colores.add(rgb)
            if nombre in ESCALA:
                escala.add(rgb)
        for r, g, b in re.findall(r"rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)", valor):
            colores.add((int(r), int(g), int(b)))
    px = lambda n: float(var[n].replace("px", "").strip())
    radios = sorted({0.0} | {px(n) for n in var if n.startswith("--p-r-")})
    return dict(colores=sorted(colores), escala=sorted(escala), radios=radios,
                anton=sorted({px(n) for n in ANTON}), poppins=sorted({px(n) for n in POPPINS}))


MEDIR = r"""
(t) => {
  const P = [];
  const css = getComputedStyle(document.documentElement);
  if (!css.getPropertyValue('--p-navy').trim()) P.push({g:'falla', k:'tokens', d:'tokens.css no está cargado (falta --p-navy en :root)'});
  if (document.fonts && !(document.fonts.check('16px Anton') && document.fonts.check('16px Poppins')))
    P.push({g:'falla', k:'fuentes', d:'Anton o Poppins no cargaron'});
  if (innerWidth < 720 && document.documentElement.scrollWidth > innerWidth + 1)
    P.push({g:'falla', k:'desborde', d:`la página mide ${document.documentElement.scrollWidth} px de ancho en una pantalla de ${innerWidth}`});

  const key = c => c.join(',');
  const okColor = new Set(t.colores.map(key)), escala = new Set(t.escala.map(key));
  const rgba = s => { const m = s && s.match(/rgba?\(([^)]+)\)/); if (!m) return null;
    const v = m[1].split(/[ ,\/]+/).filter(Boolean).map(Number); return [v[0], v[1], v[2], v.length > 3 ? v[3] : 1]; };
  const lum = c => { const f = x => { x /= 255; return x <= 0.03928 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4); };
    return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2]); };
  const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + .05) / (Math.min(x, y) + .05); };
  const mezcla = (arriba, abajo) => [0, 1, 2].map(i => Math.round(arriba[i] * arriba[3] + abajo[i] * (1 - arriba[3])));
  const quien = el => { let s = el.tagName.toLowerCase(); if (el.id) s += '#' + el.id;
    const c = (el.getAttribute('class') || '').trim().split(/\s+/).filter(Boolean).slice(0, 3); if (c.length) s += '.' + c.join('.');
    const p = el.parentElement; return p ? (p.tagName.toLowerCase() + ((p.getAttribute('class') || '').trim() ? '.' + p.getAttribute('class').trim().split(/\s+/)[0] : '') + ' > ' + s) : s; };
  const textoPropio = el => [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim()) ||
    (['INPUT', 'TEXTAREA', 'SELECT', 'BUTTON'].includes(el.tagName) && (el.value || el.textContent || '').trim());
  const exento = el => !!el.closest('[style*="--shirt"], [style*="--ink"], [data-identidad-exenta], input[type=color]');
  const fondo = el => { let capas = [];
    for (let e = el; e; e = e.parentElement) { const s = getComputedStyle(e);
      if (s.backgroundImage && s.backgroundImage !== 'none') return null;
      const c = rgba(s.backgroundColor); if (c && c[3] > 0) { capas.push(c); if (c[3] >= 1) break; } }
    let base = [255, 255, 255]; for (let i = capas.length - 1; i >= 0; i--) base = mezcla(capas[i], base); return base; };

  const nota = (g, k, el, d) => P.push({g, k, d, q: quien(el), x: (el.textContent || '').trim().slice(0, 40)});
  const visible = el => { const r = el.getBoundingClientRect(); const s = getComputedStyle(el);
    return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none' && parseFloat(s.opacity) > 0; };

  for (const el of document.body.querySelectorAll('*')) {
    if (['SCRIPT', 'STYLE', 'NOSCRIPT', 'TEMPLATE', 'BR', 'IMG', 'PICTURE', 'SOURCE', 'VIDEO'].includes(el.tagName)) continue;
    if (!visible(el)) continue;
    const s = getComputedStyle(el), svg = el instanceof SVGElement, tieneTexto = textoPropio(el);

    const st = el.getAttribute('style');
    if (st && !svg) for (const d of st.split(';').map(x => x.trim()).filter(Boolean)) {
      const prop = d.split(':')[0].trim(); if (!prop.startsWith('--')) nota('falla', 'style', el, `atributo style con "${d}"`); }

    if (!exento(el)) {
      const revisar = (cual, valor) => { const c = rgba(valor); if (!c || c[3] === 0) return;
        if (!okColor.has(key(c.slice(0, 3)))) nota('falla', 'color', el, `${cual} rgb(${c.slice(0, 3).join(', ')}) fuera de tokens.css`); };
      if (tieneTexto) revisar('color', s.color);
      revisar('fondo', s.backgroundColor);
      for (const lado of ['Top', 'Right', 'Bottom', 'Left'])
        if (parseFloat(s['border' + lado + 'Width']) > 0 && s['border' + lado + 'Style'] !== 'none') revisar('borde', s['border' + lado + 'Color']);
      if (svg) { if (s.fill && s.fill !== 'none') revisar('relleno', s.fill); if (s.stroke && s.stroke !== 'none') revisar('trazo', s.stroke); }
    }

    if (tieneTexto && !svg) {
      const fam = s.fontFamily.split(',')[0].replace(/["']/g, '').trim(), tam = Math.round(parseFloat(s.fontSize) * 2) / 2;
      if (fam === 'Anton') { if (!t.anton.includes(tam)) nota('falla', 'letra', el, `Anton a ${tam} px, la escala es ${t.anton.join(', ')}`); }
      else if (fam === 'Poppins') { if (!t.poppins.includes(tam)) nota('falla', 'letra', el, `Poppins a ${tam} px, la escala es ${t.poppins.join(', ')}`); }
      else nota('falla', 'familia', el, `familia ${fam}`);

      const fg = rgba(s.color), bg = fondo(el);
      if (fg && bg && !exento(el)) {
        const r = ratio(mezcla(fg, bg), bg), grande = tam >= 24 || (tam >= 18.66 && parseInt(s.fontWeight) >= 700), min = grande ? 3 : 4.5;
        if (r < min) nota(escala.has(key(bg)) ? 'aviso' : 'falla', 'contraste', el, `contraste ${r.toFixed(2)} (mínimo ${min}) en ${tam} px`);
      }
    }

    if (!svg) {
      const r = el.getBoundingClientRect(), medio = Math.min(r.width, r.height) / 2;
      for (const esq of ['TopLeft', 'TopRight', 'BottomRight', 'BottomLeft']) {
        const v = s['border' + esq + 'Radius']; if (!v || v === '0px') continue;
        if (v.includes('%')) { if (parseFloat(v) >= 50) continue; }
        const px = parseFloat(v); if (px >= medio - 0.5) continue;
        if (!t.radios.some(x => Math.abs(x - px) < 0.25)) { nota('falla', 'radio', el, `radio de ${v}, la lista es ${t.radios.join(', ')} px y los círculos`); break; }
      }
    }
  }
  return P;
}
"""


def principal():
    for flujo in (sys.stdout, sys.stderr):
        try:
            flujo.reconfigure(encoding="utf-8")
        except Exception:
            pass
    ap = argparse.ArgumentParser(description="Chequeo de la identidad Prodigy sobre la página pintada")
    ap.add_argument("--base", default="http://localhost:10000")
    ap.add_argument("--usuario", default=os.environ.get("PRODIGY_USUARIO"))
    ap.add_argument("--clave", default=os.environ.get("PRODIGY_CLAVE"))
    ap.add_argument("--rutas")
    ap.add_argument("--sin-rastreo", action="store_true")
    ap.add_argument("--sin-login", action="store_true")
    ap.add_argument("--max", type=int, default=40)
    ap.add_argument("--anchos", default="1440,390")
    ap.add_argument("--capturas", default="docs/identidad-prodigy/capturas")
    a = ap.parse_args()

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("Falta Playwright. Instálalo con: pip install playwright && playwright install chromium")
        return 2

    tok = leer_tokens(AQUI / "tokens.css")
    anchos = [int(x) for x in a.anchos.split(",")]
    pendientes = [r.strip() for r in (a.rutas.split(",") if a.rutas else RUTAS) if r.strip()]
    vistas, formas, resultados = [], {}, []
    salida = pathlib.Path(a.capturas)
    raiz = urlparse(a.base)

    with sync_playwright() as pw:
        try:
            nav = pw.chromium.launch(channel="chrome")
        except Exception:
            nav = pw.chromium.launch()
        ctx = nav.new_context(viewport={"width": anchos[0], "height": 900}, locale="es-CO")
        pag = ctx.new_page()

        if not a.sin_login:
            if not (a.usuario and a.clave):
                print("Falta --usuario y --clave (o PRODIGY_USUARIO y PRODIGY_CLAVE).")
                return 2
            pag.goto(urljoin(a.base, "/dashboard/login"))
            pag.fill("#username", a.usuario)
            pag.fill("#password", a.clave)
            pag.click("form [type=submit]")
            pag.wait_for_load_state("networkidle")
            if "/login" in pag.url:
                print("No se pudo iniciar sesión con ese usuario y clave.")
                return 2

        while pendientes and len(vistas) < a.max:
            ruta = pendientes.pop(0)
            forma = re.sub(r"\d+", "N", ruta)
            if ruta in vistas or formas.get(forma, 0) >= 2:
                continue
            vistas.append(ruta)
            formas[forma] = formas.get(forma, 0) + 1
            for w in anchos:
                pag.set_viewport_size({"width": w, "height": 900 if w >= 720 else 844})
                resp = pag.goto(urljoin(a.base, ruta))
                pag.wait_for_load_state("networkidle")
                if resp is not None and resp.status >= 400:
                    resultados.append(dict(ruta=ruta, ancho=w, g="aviso", k="http", d=f"respondió {resp.status}", q="", x=""))
                    break
                nombre = re.sub(r"[^\w-]+", "_", ruta.strip("/")) or "inicio"
                (salida / str(w)).mkdir(parents=True, exist_ok=True)
                pag.screenshot(path=str(salida / str(w) / f"{nombre}.png"), full_page=True)
                for p in pag.evaluate(MEDIR, tok):
                    resultados.append(dict(ruta=ruta, ancho=w, **{k: p.get(k, "") for k in ("g", "k", "d", "q", "x")}))
                if w == anchos[0] and not a.sin_rastreo:
                    for href in pag.eval_on_selector_all("a[href]", "as => as.map(a => a.getAttribute('href'))"):
                        u = urlparse(urljoin(pag.url, href))
                        if u.netloc and u.netloc != raiz.netloc:
                            continue
                        if not u.path.startswith("/dashboard") or SALTAR.search(u.path):
                            continue
                        if u.path not in vistas and u.path not in pendientes:
                            pendientes.append(u.path)
        nav.close()

    agrupado = {}
    for r in resultados:
        clave = (r["g"], r["k"], r["d"], r["q"])
        agrupado.setdefault(clave, {"veces": 0, "rutas": set(), "anchos": set(), "x": r["x"]})
        agrupado[clave]["veces"] += 1
        agrupado[clave]["rutas"].add(r["ruta"])
        agrupado[clave]["anchos"].add(r["ancho"])
    fallas = sorted((k, v) for k, v in agrupado.items() if k[0] == "falla")
    avisos = sorted((k, v) for k, v in agrupado.items() if k[0] == "aviso")

    print(f"Páginas revisadas {len(vistas)} en {', '.join(map(str, anchos))} px. Capturas en {salida}")
    for titulo, lista in (("FALLAS", fallas), ("AVISOS", avisos)):
        print(f"\n{titulo} ({len(lista)})")
        for (g, k, d, q), v in lista[:80]:
            rutas = ", ".join(sorted(v["rutas"])[:3]) + (" y más" if len(v["rutas"]) > 3 else "")
            print(f"  [{k}] {d} · {q} · «{v['x']}» · {v['veces']} {'vez' if v['veces'] == 1 else 'veces'} en {rutas} ({'/'.join(map(str, sorted(v['anchos'])))})")
        if len(lista) > 80:
            print(f"  ... y {len(lista) - 80} más en revision.json")
    salida.mkdir(parents=True, exist_ok=True)
    (salida / "revision.json").write_text(json.dumps(
        [dict(grado=k[0], tipo=k[1], detalle=k[2], elemento=k[3], texto=v["x"], veces=v["veces"],
              rutas=sorted(v["rutas"]), anchos=sorted(v["anchos"])) for k, v in fallas + avisos],
        ensure_ascii=False, indent=1), encoding="utf-8")
    print("\nOK, sin fallas." if not fallas else f"\nREPRUEBA, {len(fallas)} falla(s).")
    return 1 if fallas else 0


if __name__ == "__main__":
    sys.exit(principal())
