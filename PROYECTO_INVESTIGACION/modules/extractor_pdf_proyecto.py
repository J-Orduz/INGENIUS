import re
import io
from typing import Dict, Any, List, Tuple

import pdfplumber


def _norm(text: str) -> str:
    if not text:
        return ""
    return " ".join(text.replace("\xa0", " ").split())


def _norm_key(text: str) -> str:
    if not text:
        return ""
    t = text.lower()
    # quitar tildes simple para comparar claves
    reemplazos = str.maketrans("áéíóúÁÉÍÓÚ", "aeiouAEIOU")
    t = t.translate(reemplazos)
    t = re.sub(r"[^a-z0-9]+", " ", t)
    return " ".join(t.split()).strip()


def _norm_compact(text: str) -> str:
    # Comparar claves ignorando espacios/puntuación: pdfplumber a veces pega
    # las palabras ("Nombredelgrupo", "Códigodelproyecto")
    if not text:
        return ""
    return _norm_key(text).replace(" ", "")


def _normalizar_convocatoria(texto: str) -> str:
    # "Pr2 2025" / "Pr22025" / "PR2-2025" -> "PR2-2025"
    if not texto:
        return ""
    t = _norm(texto)
    # si viene con el prefijo "Convocatoria", quitarlo
    t = re.sub(r"^convocatoria\s*[:\-]?\s*", "", t, flags=re.IGNORECASE).strip()
    t = t.upper()
    t = re.sub(r"[^A-Z0-9]+$", "", t)  # puntuación final (puntos, etc.)
    m = re.search(r"(\d{4})$", t)
    anio = m.group(1) if m else ""
    if anio:
        t = t[: m.start()]
    t = re.sub(r"[^A-Z0-9]+", "-", t)
    t = re.sub(r"-{2,}", "-", t).strip("-")
    if anio:
        t = f"{t}-{anio}" if t else anio
    return t


def _extraer_texto_por_pagina(pdf_bytes: bytes) -> Tuple[str, List[str]]:
    # x_tolerance=2: el PDF usa kerning corto y con el default (3) pdfplumber
    # pierde los espacios entre palabras (ej. "Julio BaronVelandia").
    paginas: List[str] = []
    texto_total = ""
    with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
        for page in pdf.pages:
            t = page.extract_text(x_tolerance=2) or ""
            paginas.append(t)
            texto_total += "\n" + t
    return texto_total, paginas


def _limpiar_texto(texto: str) -> str:
    # Quitar cabeceras/pies que pdfplumber intercala entre páginas y que rompen las secciones
    lineas = []
    for l in texto.split("\n"):
        lk = _norm_key(l)
        if not l.strip():
            continue
        if "ficha de proyecto" in lk:
            continue
        if lk.startswith("macroproceso") or lk.startswith("proceso gestion de investigacion"):
            continue
        if lk.startswith("codigo") and "version" in lk:
            # cabecera de tabla superior, no confundir con "Código del proyecto"
            if "codigo del proyecto" not in lk:
                continue
        if "formato descargado desde siciud" in lk:
            continue
        if re.match(r"pagina \d+ de \d+", lk):
            continue
        if lk in ("sigud",):
            continue
        lineas.append(l)
    return "\n".join(lineas)


def _extraer_campos_tablas(pdf_bytes: bytes) -> Dict[str, str]:
    res: Dict[str, str] = {}
    try:
        with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
            for page in pdf.pages:
                for table in (page.extract_tables() or []):
                    for row in table:
                        if not row or len(row) < 2:
                            continue
                        k = _norm_key(row[0] or "")
                        v = _norm(row[1] or "")
                        if not v:
                            continue
                        kc = _norm_compact(row[0] or "")
                        if "titulodelproyecto" in kc:
                            res["nombre_proyecto"] = v
                        elif "codigodelproyecto" in kc:
                            res["codigo"] = v
                        elif "fechadeinicio" in kc:
                            res["fecha_inicio"] = v
                            if len(row) >= 4:
                                ff = _norm(row[3] or "")
                                if re.search(r"\d", ff):
                                    res["fecha_finalizacion"] = ff
                        elif "fechafinalizacion" in kc:
                            res["fecha_finalizacion"] = v
                        elif kc == "convocatoria":
                            # la celda llega pegada: "ConvocatoriaPr22025:ApoyoA..."
                            mv = re.search(r"(Pr\s?\d+\s?\d{4}|PR\s?-?\d+\s?-?\d{4})", v, flags=re.IGNORECASE)
                            if mv:
                                res["convocatoria"] = _normalizar_convocatoria(mv.group(1))
    except Exception:
        pass
    return res


def _extraer_campos_texto(texto_total: str, paginas: List[str]) -> Dict[str, str]:
    out: Dict[str, str] = {"nombre_proyecto": "", "codigo": "", "fecha_inicio": "", "fecha_finalizacion": "", "convocatoria": ""}

    # Limpiar para que la búsqueda no se rompa por cabeceras intercaladas
    texto_limpio = _limpiar_texto(texto_total)
    paginas_limpias = [_limpiar_texto(p) for p in paginas]
    primera_limpia = paginas_limpias[0] if paginas_limpias else texto_limpio

    # Primero intentar por tablas (más fiable para este formato)
    try:
        # Nota: esta función requiere pdf_bytes, aquí no lo tenemos; el caller fusionará.
        # Dejamos este paso al caller; aquí solo heurística textual.
        pass
    except Exception:
        pass

    # --- Título: luego del avance (x_tolerance=2) el bloque queda así: ---
    #   1. FICHA GENERAL DEL PROYECTO
    #   <linea1 del título>
    #   Título del proyecto
    #   <linea2 del título>
    #   Tipo de proyecto ...
    # El título real es la concatenación de las líneas que NO son el label.
    try:
        bloque = ""
        m0 = re.search(r"\b1\.\s*FICHA GENERAL DEL PROYECTO\b", texto_limpio, flags=re.IGNORECASE)
        m1 = re.search(r"\bTipo de proyecto\b", texto_limpio, flags=re.IGNORECASE)
        if m0 and m1 and m1.start() > m0.end():
            bloque = texto_limpio[m0.end():m1.start()]
        lineas = []
        for l in bloque.split("\n"):
            lk = _norm_key(l)
            if lk in ("titulo del proyecto", ""):
                continue
            v = _norm(l)
            if v:
                lineas.append(v)
        if lineas:
            out["nombre_proyecto"] = " ".join(lineas)[:700]
    except Exception:
        pass

    # --- Código: PPNFF-2025-2079 ---
    try:
        m = re.search(r"C[óo]digo del proyecto\s*[:\-]?\s*([A-Z0-9\-]+)", texto_limpio, flags=re.IGNORECASE)
        if m:
            out["codigo"] = _norm(m.group(1))
        else:
            m2 = re.search(r"\b(PPNFF-\d{4}-\d+)\b", primera_limpia)
            if m2:
                out["codigo"] = m2.group(1)
    except Exception:
        pass

    # --- Fechas ---
    fecha_pat_ymd = r"(\d{4}[\/\-]\d{1,2}[\/\-]\d{1,2})"
    fecha_pat_dmy = r"(\d{1,2}[\/\-]\d{1,2}[\/\-]\d{4})"

    def buscar_fecha_por_label(label_regex: str, texto: str) -> str:
        pat = rf"{label_regex}\s*[:\-]?\s*({fecha_pat_ymd}|{fecha_pat_dmy})"
        m = re.search(pat, texto, flags=re.IGNORECASE)
        if m:
            for g in m.groups():
                if g and re.search(r"\d", g):
                    return _norm(g)
        return ""

    fi = buscar_fecha_por_label(r"Fecha de inicio", texto_limpio)
    ff = buscar_fecha_por_label(r"Fecha de finalizaci[oó]n", texto_limpio) or buscar_fecha_por_label(r"Fecha finalizaci[oó]n", texto_limpio)

    if not fi or not ff:
        for linea in primera_limpia.split("\n"):
            if _norm_key("Fecha de inicio") in _norm_key(linea):
                fechas_linea = re.findall(r"\d{4}[\/\-]\d{1,2}[\/\-]\d{1,2}|\d{1,2}[\/\-]\d{1,2}[\/\-]\d{4}", linea)
                if fechas_linea:
                    if not fi and len(fechas_linea) >= 1:
                        fi = fechas_linea[0]
                    if not ff and len(fechas_linea) >= 2:
                        ff = fechas_linea[1]
                    if fi and ff:
                        break

    out["fecha_inicio"] = fi
    out["fecha_finalizacion"] = ff

    # Helper antiguo como respaldo si sigue vacío (usa texto limpio)
    if not out["nombre_proyecto"] or not out["codigo"] or not out["fecha_inicio"]:
        primera = primera_limpia

        def valor_por_label(label_norm: str, texto: str) -> str:
            lineas = [l for l in texto.split("\n")]
            label_n = _norm_key(label_norm)
            for i, linea in enumerate(lineas):
                if label_n in _norm_key(linea):
                    partes = re.split(r":", linea, maxsplit=1)
                    if len(partes) == 2 and _norm(partes[1]):
                        return _norm(partes[1])
                    for j in range(i + 1, min(i + 4, len(lineas))):
                        cand = _norm(lineas[j])
                        if cand and _norm_key(cand) != label_n:
                            if _norm_key(cand) in ("codigo del proyecto", "fecha de inicio", "fecha de finalizacion", "titulo del proyecto"):
                                continue
                            return cand
            return ""

        if not out["nombre_proyecto"]:
            out["nombre_proyecto"] = valor_por_label("Título del proyecto", primera) or valor_por_label("Titulo del proyecto", texto_total)
        if not out["codigo"]:
            out["codigo"] = valor_por_label("Código del proyecto", primera) or valor_por_label("Codigo del proyecto", texto_total)

        fecha_pat = r"(\d{1,2}[\/\-]\d{1,2}[\/\-]\d{4}|\d{4}[\/\-]\d{1,2}[\/\-]\d{1,2})"

        def fecha_por_label(label: str, texto: str) -> str:
            v = valor_por_label(label, texto)
            m = re.search(fecha_pat, v)
            if m:
                return _norm(m.group(1))
            for linea in texto.split("\n"):
                if _norm_key(label) in _norm_key(linea):
                    m2 = re.search(fecha_pat, linea)
                    if m2:
                        return _norm(m2.group(1))
            return v

        if not out["fecha_inicio"]:
            out["fecha_inicio"] = fecha_por_label("Fecha de inicio", primera) or fecha_por_label("Fecha de inicio", texto_limpio)
        if not out["fecha_finalizacion"]:
            out["fecha_finalizacion"] = fecha_por_label("Fecha de finalización", primera) or fecha_por_label("Fecha de finalizacion", texto_limpio) or fecha_por_label("Fecha de finalizacion", primera)

    def norm_fecha_ddmmyyyy(fecha: str) -> str:
        f = _norm(fecha)
        if not f:
            return ""
        m = re.match(r"(\d{4})[\/\-](\d{1,2})[\/\-](\d{1,2})", f)
        if m:
            return f"{m.group(3).zfill(2)}/{m.group(2).zfill(2)}/{m.group(1)}"
        m2 = re.match(r"(\d{1,2})[\/\-](\d{1,2})[\/\-](\d{4})", f)
        if m2:
            return f"{m2.group(1).zfill(2)}/{m2.group(2).zfill(2)}/{m2.group(3)}"
        return f

    out["fecha_inicio"] = norm_fecha_ddmmyyyy(out["fecha_inicio"])
    out["fecha_finalizacion"] = norm_fecha_ddmmyyyy(out["fecha_finalizacion"])
    out["nombre_proyecto"] = _norm(out["nombre_proyecto"])
    out["codigo"] = _norm(out["codigo"])

    # --- Convocatoria: "Convocatoria Pr2 2025: Apoyo A..." -> PR2-2025 ---
    try:
        m = re.search(r"Convocatoria\s+([A-Za-z0-9\s\-_/.]{2,40}?)\s*:", texto_limpio, flags=re.IGNORECASE)
        if m and re.search(r"\d{4}", m.group(1)):
            out["convocatoria"] = _normalizar_convocatoria(m.group(1))
    except Exception:
        pass
    return out


def _extraer_investigadores_texto(texto_total: str) -> Tuple[str, List[str]]:
    sec = ""
    try:
        limpio = _limpiar_texto(texto_total)
        m = re.search(
            r"2\.\s*INVESTIGADORES/INTEGRANTES PROYECTO\s*([\s\S]*?)\s*3\.\s*FINANCIADORES",
            limpio,
            flags=re.IGNORECASE,
        )
        if m:
            sec = m.group(1)
        else:
            sec = limpio
    except Exception:
        sec = _limpiar_texto(texto_total)

    # Cada investigador aparece como: Nombre  Documento  Rol  Proyecto  Fecha
    # Ej: "Julio Baron Velandia 79866835 Coinvestigador Ingenieria de ... 25/08/2025"
    # Usamos regex que captura nombre (2+ palabras con mayúscula inicial) + número + rol
    principal = ""
    coins: List[str] = []
    # normalizar espacios para regex más estable
    sec_norm = re.sub(r"\s+", " ", sec)
    # patrón: Nombre (2-4 palabras capitalizadas) + número 6-12 dígitos + rol
    pat = re.compile(
        r"([A-ZÁÉÍÓÚÑ][a-záéíóúñ]+(?:\s+[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+){1,3})\s+(\d{6,12})\s+((?i:Investigador Principal|Coinvestigador))",
    )
    for m in pat.finditer(sec_norm):
        nombre = _norm(m.group(1))
        rol = _norm_key(m.group(3))
        if "principal" in rol:
            if not principal:
                principal = nombre
            elif nombre.lower() != principal.lower():
                coins.append(nombre)
        elif "coinvestigador" in rol:
            coins.append(nombre)

    vistos = set()
    uniq: List[str] = []
    for n in coins:
        k = n.lower()
        if k == (principal or "").lower():
            continue
        if k not in vistos:
            vistos.add(k)
            uniq.append(n)
    return principal, uniq


def _reconstruir_nombre(celda: str) -> str:
    # Las celdas llegan pegadas por el kerning ("Julio BaronVelandia",
    # "SebastianCamilo\nVanegasAyala"). Insertar espacio antes de cada
    # mayúscula que sigue a una minúscula, y normalizar.
    if not celda:
        return ""
    s = celda.replace("\xad", "").replace("|", " ")
    s = re.sub(r"(?<=[a-záéíóúñ])(?=[A-ZÁÉÍÓÚÑ])", " ", s)
    return _norm(s)


def _extraer_investigadores_tablas(pdf_bytes: bytes) -> Tuple[str, List[str], List[str]]:
    principal = ""
    coinvestigadores: List[str] = []
    estudiantes: List[str] = []

    def es_header(h: List[str]) -> bool:
        hn = [_norm_key(c or "") for c in h]
        return any("nombre" in x for x in hn) and any("rol" in x for x in hn)

    try:
        with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
            for page in pdf.pages:
                for table in (page.extract_tables() or []):
                    if not table:
                        continue
                    # 1) Buscar la fila header en cualquier posición de la tabla
                    idx_header = None
                    for i, row in enumerate(table):
                        if es_header(row or []):
                            idx_header = i
                            break
                    if idx_header is not None:
                        header = table[idx_header]
                        h_norm = [_norm_key(c or "") for c in header]
                        try:
                            idx_nombre = next(i for i, v in enumerate(h_norm) if "nombre" in v)
                            idx_rol = next(i for i, v in enumerate(h_norm) if "rol" in v)
                        except StopIteration:
                            continue
                        for row in table[idx_header + 1:]:
                            if not row:
                                continue
                            nombre = _reconstruir_nombre(row[idx_nombre] if idx_nombre < len(row) and row[idx_nombre] else "")
                            rol = _norm_key(row[idx_rol] if idx_rol < len(row) and row[idx_rol] else "")
                            if not nombre:
                                continue
                            if "principal" in rol:
                                if not principal:
                                    principal = nombre
                                elif nombre.lower() != principal.lower():
                                    coinvestigadores.append(nombre)
                            elif "coinvestigador" in rol or "co investigador" in rol:
                                coinvestigadores.append(nombre)
                            elif "estudiante" in rol:
                                estudiantes.append(nombre)
                    else:
                        # 2) Sin header (tabla partida entre páginas): detectar la
                        #    fila por documento + rol, la columna del nombre es la
                        #    que contiene texto no numérico y no es rol/documento.
                        for row in table:
                            if not row:
                                continue
                            rol_idx = doc_idx = None
                            for i, c in enumerate(row):
                                cv = _norm_key(c or "")
                                if "coinvestigador" in cv or "co investigador" in cv or "principal" in cv or "estudiante" in cv:
                                    rol_idx = i
                                if c and re.fullmatch(r"\d{6,12}", _norm(c)):
                                    doc_idx = i
                            if rol_idx is None or doc_idx is None:
                                continue
                            # nombre: celda inmediatamente a la izquierda del doc
                            nombre = _reconstruir_nombre(row[doc_idx - 1] if doc_idx >= 1 and row[doc_idx - 1] else "")
                            if not nombre:
                                continue
                            rol = _norm_key(row[rol_idx] or "")
                            if "principal" in rol and not principal:
                                principal = nombre
                            elif "principal" in rol:
                                if nombre.lower() != principal.lower():
                                    coinvestigadores.append(nombre)
                            elif "coinvestigador" in rol or "co investigador" in rol:
                                coinvestigadores.append(nombre)
                            elif "estudiante" in rol:
                                estudiantes.append(nombre)
    except Exception:
        pass

    # deduplicar
    vistos = set()
    uniq: List[str] = []
    for n in coinvestigadores:
        k = n.lower()
        if k == (principal or "").lower():
            continue
        if k not in vistos:
            vistos.add(k)
            uniq.append(n)

    vistos_e = set()
    uniq_e: List[str] = []
    for n in estudiantes:
        k = n.lower()
        if k == (principal or "").lower():
            continue
        if k not in vistos_e and k not in {x.lower() for x in uniq}:
            vistos_e.add(k)
            uniq_e.append(n)

    # Si no se encontró nada por tablas, intentar por texto
    if not principal and not uniq and not uniq_e:
        try:
            texto_total, _ = _extraer_texto_por_pagina(pdf_bytes)
            p2, c2 = _extraer_investigadores_texto(texto_total)
            if p2 or c2:
                return p2, c2, []
        except Exception:
            pass

    # Si solo faltó el principal pero hay coins por texto, completar
    if not principal:
        try:
            texto_total, _ = _extraer_texto_por_pagina(pdf_bytes)
            p2, c2 = _extraer_investigadores_texto(texto_total)
            if p2:
                principal = p2
            for n in c2:
                if n.lower() not in {x.lower() for x in uniq} and n.lower() != principal.lower():
                    uniq.append(n)
        except Exception:
            pass

    return principal, uniq, uniq_e


def _extraer_grupos_texto(texto_total: str) -> List[str]:
    sec = ""
    try:
        limpio = _limpiar_texto(texto_total)
        m = re.search(
            r"6\.\s*GRUPOS DE INVESTIGACI[ÓO]N INTERNOS[\s\S]*?7\.\s*GRUPOS",
            limpio,
            flags=re.IGNORECASE,
        )
        sec = m.group(0) if m else limpio
    except Exception:
        sec = _limpiar_texto(texto_total)
    grupos: List[str] = []
    # palabras que son cabecera de la tabla de grupos externos, no nombres
    NO_GRUPO = {
        "institucion", "lineas de investigacion", "linea de investigacion",
        "director del grupo", "direccion del grupo", "minciencias",
        "categorizacion", "categorizacin", "director grupo",
    }
    for m in re.finditer(r"Nombre del grupo\s*[:\-]?\s*([^\n]+)", sec, flags=re.IGNORECASE):
        g = _norm(m.group(1))
        gk = _norm_key(g)
        if not g or len(g) <= 3 or gk in NO_GRUPO:
            continue
        # si el valor es la cabecera de columnas: "Institución Liíneas de..." no debe quedar
        if gk.startswith("institucion"):
            continue
        if "facultad" in gk:
            continue
        grupos.append(g)
    # deduplicar
    vistos = set()
    uniq: List[str] = []
    for g in grupos:
        k = g.lower()
        if k not in vistos:
            vistos.add(k)
            uniq.append(g)
    return uniq


def _extraer_grupos_tablas(pdf_bytes: bytes) -> List[str]:
    grupos: List[str] = []

    # Preferir el texto (x_tolerance=2 recupera los espacios correctamente)
    try:
        texto_total, _ = _extraer_texto_por_pagina(pdf_bytes)
        gtxt = _extraer_grupos_texto(texto_total)
        if gtxt:
            return gtxt
    except Exception:
        pass

    # Respaldos por tablas si el texto no dio resultados
    NO_GRUPO = {
        "institucion", "lineas de investigacion", "linea de investigacion",
        "director del grupo", "direccion del grupo", "minciencias",
        "categorizacion", "categorizacin", "director grupo",
    }
    try:
        with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
            for page in pdf.pages:
                tables = page.extract_tables() or []
                for table in tables:
                    if not table:
                        continue
                    for row in table:
                        if not row or len(row) < 2:
                            continue
                        clave = _norm_compact(row[0] or "")
                        if "nombredelgrupo" not in clave:
                            continue
                        valor = _norm(row[1] or "")
                        if not valor or _norm_key(valor) in NO_GRUPO:
                            continue
                        grupos.append(_reconstruir_nombre(row[1] or ""))
    except Exception:
        pass

    vistos = set()
    uniq: List[str] = []
    for g in grupos:
        k = g.lower()
        if k not in vistos:
            vistos.add(k)
            uniq.append(g)
    return uniq


def _celda_texto(caja, words: List[dict]) -> str:
    # Unir las palabras (con x_tolerance=2) que caen dentro de la celda de la tabla,
    # agrupadas por línea visual (top) para reconstruir las mayúsculas/espacios.
    if not caja:
        return ""
    x0, top, x1, bottom = caja
    ws = [w for w in words if w["x0"] >= x0 - 1 and w["x1"] <= x1 + 1 and w["top"] >= top - 1 and w["bottom"] <= bottom + 1]
    ws = sorted(ws, key=lambda w: (round(w["top"], 1), w["x0"]))
    lineas: List[str] = []
    linea = ""
    last_top = None
    for w in ws:
        if last_top is not None and abs(w["top"] - last_top) > 2:
            lineas.append(linea.strip())
            linea = ""
        last_top = w["top"]
        linea += w["text"] + " "
    if linea.strip():
        lineas.append(linea.strip())
    return " ".join(lineas)


def _extraer_semilleros(pdf_bytes: bytes) -> List[str]:
    semilleros: List[str] = []
    # 1) Campo de la portada ("Semilleros de investigación e innovación")
    try:
        with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
            for page in pdf.pages[:1]:
                for table in (page.extract_tables() or []):
                    for row in table:
                        if not row or len(row) < 2:
                            continue
                        kc = _norm_compact(row[0] or "")
                        if "semilleros" in kc:
                            v = _norm(row[1] or "")
                            if v:
                                semilleros.append(v)
    except Exception:
        pass
    # 2) Texto como respaldo
    try:
        texto_total, _ = _extraer_texto_por_pagina(pdf_bytes)
        limpio = _limpiar_texto(texto_total)
        for m in re.finditer(r"Semilleros de investigaci[oó]n e innovaci[oó]n\s*[:\-]?\s*([^\n]+)", limpio, flags=re.IGNORECASE):
            v = _norm(m.group(1))
            if v and v.lower() != "no aplica":
                semilleros.append(v)
    except Exception:
        pass
    # 3) Separar por comas/punto y coma/saltos, limpiar y deduplicar
    res: List[str] = []
    vistos = set()
    NO_SEMILLERO = {"no aplica", "(no aplica)", "ninguno", "ninguna"}
    for sv in semilleros:
        for parte in re.split(r"\s*,\s*|\s*;\s*|\n", sv):
            p = _reconstruir_nombre(parte).strip()
            if not p or _norm_key(p) in NO_SEMILLERO:
                continue
            k = _norm_key(p)
            if k in vistos:
                continue
            vistos.add(k)
            res.append(p)
    return res


def _extraer_productos_esperados(pdf_bytes: bytes) -> List[Dict[str, Any]]:
    productos: List[Dict[str, Any]] = []

    def _es_fila_producto(textos: List[str]) -> Optional[Tuple[str, int]]:
        # Formato: [tipología, subtipología, categoría, fecha, cantidad].
        # Acepta tablas continuadas entre páginas donde la fila 0 ya no trae el
        # encabezado y el tipología viene fusionado verticalmente (ej: "Ciencia.").
        if len(textos) < 4:
            return None
        fecha_idx = None
        for i, t in enumerate(textos):
            if t and re.search(r"\b\d{1,2}[/\-]\d{1,2}[/\-]\d{4}\b", t):
                fecha_idx = i
                break
        if fecha_idx is None or fecha_idx < 1 or fecha_idx + 1 >= len(textos):
            return None
        cant_txt = _norm(textos[fecha_idx + 1])
        if not re.fullmatch(r"\d+(?:[.,]\d+)?", cant_txt):
            return None
        cat = _norm(textos[fecha_idx - 1])
        if not cat or len(cat) < 4 or not re.search(r"\([^)]*\)", cat):
            return None
        cm = re.search(r"\d+", cant_txt)
        if not cm:
            return None
        return cat, int(cm.group(0))

    try:
        with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
            for page in pdf.pages:
                words = page.extract_words(x_tolerance=2, use_text_flow=False, keep_blank_chars=False)
                for table in (page.find_tables() or []):
                    rows = table.rows
                    if not rows:
                        continue
                    head_boxes = rows[0].cells
                    head_tokens = [_norm_key(_celda_texto(b, words)) for b in head_boxes]
                    es_header = any("tipologia" in h for h in head_tokens) and any("cantidad" in h for h in head_tokens)
                    # Con header la fila 0 es el encabezado; sin header se intenta
                    # igualmente: es una tabla continuada entre páginas.
                    inicio = 1 if es_header else 0
                    for row in rows[inicio:]:
                        boxes = row.cells
                        if not boxes:
                            continue
                        textos = [_celda_texto(b, words) for b in boxes]
                        clas = _es_fila_producto(textos)
                        if clas:
                            cat, cantidad = clas
                            productos.append({"categoria": cat, "cantidad": cantidad})
    except Exception:
        pass

    # dedupe por categoría (sumar cantidades si se repiten)
    uniq: List[Dict[str, Any]] = []
    seen = {}
    for p in productos:
        k = _norm_key(p["categoria"])
        if k in seen:
            uniq[seen[k]]["cantidad"] += p["cantidad"]
        else:
            seen[k] = len(uniq)
            uniq.append(p)
    return uniq


def extraer_proyecto_desde_pdf(pdf_bytes: bytes) -> Dict[str, Any]:
    texto_total, paginas = _extraer_texto_por_pagina(pdf_bytes)
    campos = _extraer_campos_texto(texto_total, paginas)
    # Fusionar con lo que se pueda sacar de tablas (cabecera limpia)
    try:
        campos_tab = _extraer_campos_tablas(pdf_bytes)
        for k in ("nombre_proyecto", "codigo", "fecha_inicio", "fecha_finalizacion", "convocatoria"):
            if not campos.get(k) and campos_tab.get(k):
                campos[k] = campos_tab[k]
    except Exception:
        pass
    principal, coinvestigadores, estudiantes = _extraer_investigadores_tablas(pdf_bytes)
    grupos = _extraer_grupos_tablas(pdf_bytes)
    semilleros = _extraer_semilleros(pdf_bytes)
    productos = _extraer_productos_esperados(pdf_bytes)

    return {
        "nombre_proyecto": campos.get("nombre_proyecto", ""),
        "codigo": campos.get("codigo", ""),
        "fecha_inicio": campos.get("fecha_inicio", ""),
        "fecha_finalizacion": campos.get("fecha_finalizacion", ""),
        "convocatoria": campos.get("convocatoria", ""),
        "investigador_principal_nombre": principal,
        "coinvestigadores_nombres": coinvestigadores,
        "estudiantes_nombres": estudiantes,
        "grupos_nombres": grupos,
        "semilleros_nombres": semilleros,
        "productos_esperados": productos,
    }
