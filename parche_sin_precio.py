#!/usr/bin/env python3
"""
TaskFlow · parche: quitar el precio de la web (formulario, tarjetas, ofertas, perfiles).

Uso (desde la carpeta de index.html), DESPUÉS de ejecutar 14_sin_presupuesto_y_chat_previo.sql:
    python3 parche_sin_precio.py [ruta/index.html]

Crea index.html.bak. Si un fragmento no se encuentra, avisa y no toca nada.
"""
import re, shutil, sys

path = sys.argv[1] if len(sys.argv) > 1 else "index.html"
out = open(path, encoding="utf-8").read()


def rep(old, new, label, count=None):
    global out
    n = out.count(old)
    if n == 0 or (count is not None and n != count):
        sys.exit(f"ERROR: «{label}» (encontrados: {n}). No se ha modificado nada.")
    out = out.replace(old, new)
    print(f"OK  {label} ({n})")


def rx(pattern, new, label):
    global out
    out, n = re.subn(pattern, new, out, flags=re.S)
    if n == 0:
        sys.exit(f"ERROR: «{label}» no encontrado. No se ha modificado nada.")
    print(f"OK  {label} ({n})")


# ---- HTML ----
rx(r'\s*<select id="filter-orden">.*?</select>', '', 'selector de orden por precio')
rx(r'\s*<div class="field">\s*<label for="precio">.*?</div>(?=\s*<div class="field">\s*<label for="plazo">)', '', 'campo Presupuesto')
rx(r'\s*<span class="price" id="det-price">—</span>\s*<div>\s*<label id="det-offer-label">.*?</div>', '', 'precio y oferta en el detalle')

# ---- CSS ----
rep("</style>", "  .card-foot .deadline{margin-left:auto;}\n</style>", "estilo de pie de tarjeta", 1)

# ---- JS: listado ----
rx(r"\n\s*var order = document\.getElementById\('filter-orden'\)\.value;", '', 'lectura del orden')
rx(r"\n\s*if\(order === 'precio-asc' \|\| order === 'precio-desc'\)\{.*?\n    \}\n(?=\n    var totalPages)", '\n', 'ordenar por precio')
rx(r"\n\s*document\.getElementById\('filter-orden'\)\.addEventListener\('change', function\(\)\{.*?\}\);", '', 'evento del orden')
rx(r"\n\s*'<span class=\"price\">' \+ esc\(t\.price\) \+ '</span>' \+", '', 'precio en tarjetas')
rep("<div class=\"card-foot\"><span class=\"price\">' + esc(st.agreedPrice || t.price) + '</span><span class=\"deadline\">",
    "<div class=\"card-foot\"><span class=\"deadline\">", 'precio en pendientes', 1)

# ---- JS: detalle y candidatura ----
rx(r"\n\s*document\.getElementById\('det-price'\)\.textContent = t\.price;.*?document\.getElementById\('det-offer-label'\)\.textContent = [^\n]*", '', 'precio y oferta en openTask')
rx(r"\n\s*var rawOffer = .*?'€' \+ detUnit;", '', 'validación de la oferta')
rep("user_id: currentUser.id, price: price, message: msg", "user_id: currentUser.id, message: msg", 'candidatura sin precio', 1)
rx(r"\n\s*document\.getElementById\('det-offer'\)\.addEventListener\('keydown', function\(e\)\{.*?\n  \}\);", '', 'teclas de la oferta')

# ---- JS: crear / editar ----
rx(r"\n\s*var pn = parsePrice\(t\.price\);.*?editingUnit = um \? um\[1\] : '';", '', 'precio al editar')
rx(r"\n\s*document\.getElementById\('precio'\)\.addEventListener\('keydown', function\(e\)\{.*?\n  \}\);", '', 'teclas del presupuesto')
rx(r"\n\s*var rawPrice = [^\n]*", '', 'lectura del presupuesto')
rx(r"\n\s*var n = Number\(rawPrice\);\n\s*if\(!/\^.*?\n    \}", '', 'validación del presupuesto')
rx(r"\n\s*price: String\(Math\.round\(n \* 100\) / 100\)[^\n]*", '', 'precio al guardar la tarea')

# ---- JS: candidatos, perfil, admin, valoraciones ----
rx(r"\n\s*'<span class=\"cand-price\">' \+ esc\(c\.price\) \+ '</span>' \+", '', 'precio del candidato')
rep("' · ' + c.price + ' · ' + src.memberSince", "' · ' + src.memberSince", 'precio en el perfil del candidato', 1)
rep(" + ' · Acordado: ' + esc(st.agreedPrice)", "", 'precio acordado (admin)', 1)
rep("' · ' + esc(t.price) + ' · Cierra el '", "' · Cierra el '", 'precio en admin', 1)
rep(" + (j.price ? ' · ' + esc(j.price) : '')", "", 'precio en valoraciones', 1)

# ---- JS: carga de datos ----
rep(", price: j.price });", " });", 'completed_jobs sin precio', 1)
rep(" price: v.price || '',", "", 'reviews sin precio', 1)
rep("price: t.price, date:", "date:", 'tareas sin precio', 1)
rep(" price: a.price, message:", " message:", 'candidaturas sin precio (carga)', 1)
rep(" agreedPrice: t.agreed_price || t.price,", "", 'precio acordado (carga)', 1)

# ---- Asistente ----
rep("escribe tu oferta (un número positivo) y pulsa", "pulsa", 'asistente: candidatura', 1)
rep("el presupuesto (un número positivo)", "(sin presupuesto)", 'asistente: crear tarea', 1)
rep("el precio de cada tarea se acuerda entre el cliente y quien la realiza", "las condiciones de cada tarea se acuerdan entre el cliente y quien la realiza", 'asistente: pagos', 1)

for bad in ["t.price", "agreedPrice", "det-offer", "getElementById('precio')", "filter-orden", "c.price", "a.price", "v.price"]:
    if bad in out:
        sys.exit(f"ERROR: queda «{bad}». No se ha modificado nada.")

shutil.copyfile(path, path + ".bak")
open(path, "w", encoding="utf-8").write(out)
print("\nListo. Copia de seguridad en", path + ".bak")
