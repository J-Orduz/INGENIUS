import re
import io
from typing import Dict, Any, List, Optional, Tuple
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


def _limpiar_texto(texto: str, preservar_vacias: bool = False) -> str:
    # Quitar cabeceras/pies que pdfplumber intercala entre páginas y que rompen las secciones
    lineas = []
    for l in texto.split("\n"):
        lk = _norm_key(l)
        if not l.strip():
            if preservar_vacias:
                lineas.append("")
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
                        elif "subtipoproyecto" in kc:
                            # va antes que "tipoproyecto" porque lo contiene
                            res["subtipo_proyecto"] = v
                        elif "tipoproyecto" in kc:
                            res["tipo_proyecto"] = v
                        elif "valortotaldelproyecto" in kc or kc == "valortotal":
                            res["valor_total"] = v
    except Exception:
        pass
    return res


def _parse_dinero(texto: Any) -> Optional[float]:
    # "$50,000,000.00" / "50.000.000,00" / "50000000" -> 50000000.0
    if texto is None:
        return None
    t = str(texto).replace("\xa0", " ").strip()
    if not t:
        return None
    t = t.replace("$", "")
    t = re.sub(r"[^0-9,.\-]", "", t)
    if not t or t in {"-", ".", ","}:
        return None
    if "," in t and "." in t:
        if t.rfind(",") > t.rfind("."):
            t = t.replace(".", "").replace(",", ".")
        else:
            t = t.replace(",", "")
    elif "," in t:
        partes = t.split(",")
        # "50,000,000" son miles; "50,00" es decimal
        if len(partes) > 1 and len(partes[-1]) == 3:
            t = "".join(partes)
        else:
            t = t.replace(",", ".")
    try:
        return float(t)
    except ValueError:
        return None


def _split_items(celda: Any) -> List[str]:
    # Celda con varios elementos (uno por línea o punto y coma); pdfplumber renderiza el salto de línea interno de la celda como "(cid:10)"
    if not celda:
        return []
    t = str(celda).replace("\xa0", " ")
    res: List[str] = []
    for parte in re.split(r"[\n;]+|\s*\|\s*|\(cid:\d+\)", t):
        p = _norm(parte)
        if p:
            res.append(p)
    return res


def _limpiar_prefijo_numerico(texto: str) -> str:
    # "2 - Hambre Cero" / "3. Salud y bienestar" -> "Hambre Cero" / "Salud y bienestar"
    if not texto:
        return ""
    return re.sub(r"^\s*\d+\s*[-–—.:)]+\s*", "", texto).strip()


def _extraer_listas_ficha(pdf_bytes: bytes) -> Tuple[List[str], List[str]]:
    """ODS y líneas de investigación desde la sección 1. FICHA GENERAL DEL PROYECTO."""
    ods: List[str] = []
    lineas: List[str] = []
    try:
        with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
            for page in pdf.pages:
                for table in (page.extract_tables() or []):
                    for row in table:
                        if not row or len(row) < 2:
                            continue
                        kc = _norm_compact(row[0] or "")
                        k = _norm_key(row[0] or "")
                        if "objetivos de desarrollo sostenible" in k or k in ("ods", "objetivos ods") or k.endswith(" ods"):
                            items = _split_items(row[1])
                            if items:
                                ods = [
                                    it for it in (_limpiar_prefijo_numerico(x) for x in items)
                                    if it and _norm_key(it) not in {"no aplica", "no", "ninguno", "ninguna"}
                                ]
                        elif "lineas de investigacion" in k or "lineasdeinvestigacion" in kc:
                            items = _split_items(row[1])
                            if items:
                                lineas = [
                                    it for it in items
                                    if _norm_key(it) not in {"no aplica", "no", "ninguno", "ninguna"}
                                ]
    except Exception:
        pass

    def dedupe(lista: List[str]) -> List[str]:
        vistos = set()
        out: List[str] = []
        for item in lista:
            k = _norm_key(item)
            if k and k not in vistos:
                vistos.add(k)
                out.append(item)
        return out

    return dedupe(ods), dedupe(lineas)


def _extraer_financiadores(pdf_bytes: bytes) -> List[Dict[str, Any]]:
    """Sección 3. FINANCIADORES DEL PROYECTO: tabla Financiador | Dinero | Especie | Monto total."""
    financiadores: List[Dict[str, Any]] = []
    NO_FINANCIADOR = {"financiador", "financiacion", "dinero", "especie", "monto total", "monto"}
    try:
        with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
            for page in pdf.pages:
                for table in (page.extract_tables() or []):
                    if not table:
                        continue
                    idx_header = None
                    for i, row in enumerate(table[:3]):
                        hn = [_norm_key(c or "") for c in (row or [])]
                        if any("financiador" in h for h in hn) and any(
                            ("dinero" in h) or ("especie" in h) or ("monto" in h) for h in hn
                        ):
                            idx_header = i
                            break
                    if idx_header is None:
                        continue
                    for row in table[idx_header + 1:]:
                        if not row:
                            continue
                        # primera celda no vacía = nombre; el resto, montos en orden
                        idx_nombre = next((i for i, c in enumerate(row) if str(c or "").strip()), None)
                        if idx_nombre is None:
                            continue
                        nombre = _reconstruir_nombre(row[idx_nombre] or "")
                        nk = _norm_key(nombre)
                        if not nombre or nk in NO_FINANCIADOR or nk.startswith("total"):
                            continue
                        valores = [v for v in (_parse_dinero(c) for c in row[idx_nombre + 1:]) if v is not None]
                        if not valores:
                            continue
                        dinero = valores[0]
                        especie = valores[1] if len(valores) > 1 else 0.0
                        monto_total = valores[2] if len(valores) > 2 else (dinero + especie)
                        financiadores.append({
                            "nombre": nombre,
                            "dinero": dinero,
                            "especie": especie,
                            "monto_total": monto_total,
                        })
    except Exception:
        pass

    # dedupe sumando montos por financiador
    uniq: List[Dict[str, Any]] = []
    seen: Dict[str, int] = {}
    for f in financiadores:
        k = _norm_key(f["nombre"])
        if k in seen:
            prev = uniq[seen[k]]
            prev["dinero"] += f["dinero"]
            prev["especie"] += f["especie"]
            prev["monto_total"] += f["monto_total"]
        else:
            seen[k] = len(uniq)
            uniq.append(dict(f))
    return uniq


def _subtipo_desde_financiadores(financiadores: List[Dict[str, Any]]) -> str:
    """Sin etiqueta explícita en el PDF: el subtipo se deduce de los aportes (Dinero/Especie)."""
    dinero = sum((f.get("dinero") or 0) for f in financiadores)
    especie = sum((f.get("especie") or 0) for f in financiadores)
    if dinero > 0 and especie <= 0:
        return "Recursos en Dinero"
    if especie > 0 and dinero <= 0:
        return "Recursos en Especie"
    if dinero > 0 and especie > 0:
        return "Recursos en Dinero" if dinero >= especie else "Recursos en Especie"
    return ""


# Etiquetas de la sección 9. DESCRIPCIONES DEL PROYECTO
ETIQUETAS_DESCRIPCIONES = (
    ("Resumen ejecutivo", "resumen"),
    ("Problema de investigación", "problema_investigacion"),
    ("Pregunta del problema", "pregunta_problema"),
    ("Objetivo General", "objetivo_general"),
)


def _patron_etiqueta(lbl: str) -> str:
    # Permite que "Problema de investigación" matchee con o sin tildes en el PDF
    equivalencias = {
        "a": "[aáà]", "e": "[eéè]", "i": "[iíì]", "o": "[oóò]", "u": "[uúüù]",
        "á": "[aáà]", "é": "[eéè]", "í": "[iíì]", "ó": "[oóò]", "ú": "[uúüù]", "ü": "[uúüù]",
    }
    out = []
    for c in lbl:
        bajo = c.lower()
        if bajo in equivalencias:
            clase = equivalencias[bajo]
            cuerpo = clase[1:-1]
            out.append("[" + (cuerpo if c.islower() else cuerpo.upper()) + "]")
        else:
            out.append(re.escape(c))
    return "".join(out)


def _unir_parrafos(lineas: List[str]) -> str:
    # Une las líneas envueltas de un mismo párrafo y separa párrafos en blanco
    parrafos: List[str] = []
    actual: List[str] = []
    for l in lineas:
        s = str(l).replace("\xa0", " ").strip()
        if not s:
            if actual:
                parrafos.append(" ".join(actual))
                actual = []
            continue
        actual.append(s)
    if actual:
        parrafos.append(" ".join(actual))
    return "\n\n".join(parrafos)


def _extraer_descripciones(texto_total: str) -> Dict[str, str]:
    """Sección 9: resumen, problema, pregunta y objetivo general (texto tal cual)."""
    out = {k: "" for _, k in ETIQUETAS_DESCRIPCIONES}
    try:
        texto = _limpiar_texto(texto_total, preservar_vacias=True)
    except Exception:
        return out
    m = re.search(r"9\.\s*DESCRIPCIONES DEL PROYECTO", texto, flags=re.IGNORECASE)
    if not m:
        return out
    sec = texto[m.end():]
    # cortar en la siguiente sección numerada (10., 11., ...)
    m_fin = re.search(r"\n\s*\d{1,2}\.\s+[A-ZÁÉÍÓÚÑ0-9]", sec)
    if m_fin:
        sec = sec[: m_fin.start()]

    etiquetas_norm = {_norm_key(lbl): key for lbl, key in ETIQUETAS_DESCRIPCIONES}
    patrones = [(_patron_etiqueta(lbl), key) for lbl, key in ETIQUETAS_DESCRIPCIONES]

    actual: Optional[str] = None
    buffer: List[str] = []

    def cerrar():
        nonlocal actual, buffer
        if actual:
            out[actual] = _unir_parrafos(buffer)
        actual = None
        buffer = []

    for linea in sec.split("\n"):
        lk = _norm_key(linea)
        if lk in etiquetas_norm:
            cerrar()
            actual = etiquetas_norm[lk]
            buffer = []
            continue
        # etiqueta con contenido en la misma línea: "Resumen ejecutivo: texto..."
        encontrada = None
        resto = ""
        for patron, key in patrones:
            m2 = re.match(patron + r"\s*:\s*(.*)", linea, flags=re.IGNORECASE)
            if m2:
                encontrada = key
                resto = m2.group(1).strip()
                break
        if encontrada:
            cerrar()
            actual = encontrada
            buffer = [resto] if resto else []
            continue
        if actual is not None:
            buffer.append(linea)
    cerrar()
    return out


def _extraer_ficha_adicional_texto(texto_total: str) -> Dict[str, str]:
    """Respaldo textual de la sección 1 para valor_total / tipo / subtipo."""
    out: Dict[str, str] = {}
    try:
        limpio = _limpiar_texto(texto_total)
        m = re.search(r"Valor total del proyecto\s*[:\-]?\s*(\$?\s?[\d.,]+)", limpio, flags=re.IGNORECASE)
        if m and _parse_dinero(m.group(1)) is not None:
            out["valor_total"] = m.group(1)
        m = re.search(r"Tipo de proyecto\s*[:\-]?\s*([^\n]+)", limpio, flags=re.IGNORECASE)
        if m and re.search(r"interno|externo", _norm_key(m.group(1))):
            out["tipo_proyecto"] = _norm(m.group(1))
        m = re.search(r"Subtipo de proyecto\s*[:\-]?\s*([^\n]+)", limpio, flags=re.IGNORECASE)
        if m and re.search(r"especie|dinero", _norm_key(m.group(1))):
            out["subtipo_proyecto"] = _norm(m.group(1))
    except Exception:
        pass
    return out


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
        for k in (
            "nombre_proyecto", "codigo", "fecha_inicio", "fecha_finalizacion", "convocatoria",
            "valor_total", "tipo_proyecto", "subtipo_proyecto",
        ):
            if not campos.get(k) and campos_tab.get(k):
                campos[k] = campos_tab[k]
    except Exception:
        campos_tab = {}
    # Respaldo textual de la sección 1 para los campos nuevos
    try:
        for k, v in _extraer_ficha_adicional_texto(texto_total).items():
            if not campos.get(k):
                campos[k] = v
    except Exception:
        pass
    principal, coinvestigadores, estudiantes = _extraer_investigadores_tablas(pdf_bytes)
    grupos = _extraer_grupos_tablas(pdf_bytes)
    semilleros = _extraer_semilleros(pdf_bytes)
    productos = _extraer_productos_esperados(pdf_bytes)

    try:
        descripciones = _extraer_descripciones(texto_total)
    except Exception:
        descripciones = {"resumen": "", "problema_investigacion": "", "pregunta_problema": "", "objetivo_general": ""}
    try:
        ods_nombres, lineas_nombres = _extraer_listas_ficha(pdf_bytes)
    except Exception:
        ods_nombres, lineas_nombres = [], []
    try:
        financiadores = _extraer_financiadores(pdf_bytes)
    except Exception:
        financiadores = []
    if not campos.get("subtipo_proyecto") and financiadores:
        campos["subtipo_proyecto"] = _subtipo_desde_financiadores(financiadores)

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
        "valor_total": _parse_dinero(campos.get("valor_total")),
        "resumen": descripciones.get("resumen", ""),
        "problema_investigacion": descripciones.get("problema_investigacion", ""),
        "pregunta_problema": descripciones.get("pregunta_problema", ""),
        "objetivo_general": descripciones.get("objetivo_general", ""),
        "tipo_proyecto": campos.get("tipo_proyecto", ""),
        "subtipo_proyecto": campos.get("subtipo_proyecto", ""),
        "ods_nombres": ods_nombres,
        "lineas_investigacion_nombres": lineas_nombres,
        "financiadores": financiadores,
    }
