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
    en_pie = False
    for l in texto.split("\n"):
        lk = _norm_key(l)
        lkc = lk.replace(" ", "")
        if not l.strip():
            if preservar_vacias:
                lineas.append("")
            continue
        if "fichadeproyecto" in lkc:
            continue
        if lkc.startswith("macroproceso") or lkc.startswith("procesogestiondeinvestigacion"):
            continue
        if lkc.startswith("codigo") and "version" in lkc:
            # cabecera de tabla superior, no confundir con "Código del proyecto"
            if "codigo del proyecto" not in lk:
                continue
        if "formatodescargadodesde" in lkc or re.match(r"pagina\d+de\d*", lkc):
            # pie de página ("Formato descargado desde SICIUD Página 8 de"); la
            # cantidad de páginas queda en la línea siguiente como "20" y debe
            # salir también (si no, arranca el resumen con "20 ...").
            en_pie = True
            continue
        if en_pie and re.fullmatch(r"\d{1,4}", l.strip()):
            continue
        if lk in ("sigud",):
            continue
        en_pie = False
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
    # Celda con varios elementos (uno por línea o punto y coma); pdfplumber renderiza el salto de línea interno de la celda como "(cid:10)".
    # Algunos formularios traen todo en una sola celda separado por coma y número
    # ("2-HambreCero,3-Saludybienestar"): se parte también antes de "<dígito> -".
    if not celda:
        return []
    t = str(celda).replace("\xa0", " ")
    res: List[str] = []
    for parte in re.split(r"[\n;]+|\s*\|\s*|\(cid:\d+\)|,(?=\s*\d+\s*[-–—.:)]\s*)", t):
        p = _norm(parte)
        if p:
            res.append(p)
    return res


def _limpiar_prefijo_numerico(texto: str) -> str:
    # "2 - Hambre Cero" / "3. Salud y bienestar" -> "Hambre Cero" / "Salud y bienestar"
    if not texto:
        return ""
    return re.sub(r"^\s*\d+\s*[-–—.:)]+\s*", "", texto).strip()


def _recortar_prefijo(linea: str, n_compact: int) -> str:
    """Devuelve `linea` sin los primeros `n_compact` caracteres de su versión
    compacta (sin espacios), conservando el texto original."Teoría de Sistemas"."""
    contados = 0
    for i, ch in enumerate(linea):
        if contados >= n_compact:
            return linea[i:].strip()
        contados += len(_norm_key(ch).replace(" ", ""))
    return ""


def _cortar_compacto(linea: str, ini: int, largo: int) -> str:
    """Corta de `linea` el tramo que ocupa [ini, ini+largo) en su versión
    compacta (sin espacios), sin cortar palabras a la mitad. Devuelve ""
    si los límites caen en medio de una palabra."""
    pos: List[int] = []
    for i, ch in enumerate(linea):
        if _norm_key(ch).replace(" ", ""):
            pos.append(i)
    if ini < 0 or largo <= 0 or ini + largo > len(pos):
        return ""
    i0 = pos[ini]
    i1 = pos[ini + largo - 1] + 1
    if i0 > 0 and _norm_key(linea[i0 - 1]).replace(" ", ""):
        return ""
    if i1 < len(linea) and _norm_key(linea[i1]).replace(" ", ""):
        return ""
    return linea[i0:i1].strip()


def _recuperar_espacios(items: List[str], texto: str) -> List[str]:
    """El PDF trae a veces las palabras pegadas en la celda
    ("TeoríadeSistemasComplejos"); se busca la misma frase en el texto
    (extraído con x_tolerance=2, que sí tiene espacios) para devolverla bien."""
    if not texto:
        return items
    lineas: List[Tuple[str, str]] = []
    for l in texto.split("\n"):
        limpia = _limpiar_prefijo_numerico(_norm(l))
        clave = _norm_key(limpia)
        if clave:
            lineas.append((clave, limpia))
    out: List[str] = []
    for it in items:
        if " " in it:
            out.append(it)
            continue
        clave = _norm_key(it).replace(" ", "")
        if not clave:
            out.append(it)
            continue
        cand = None
        # 1) una línea que sea exactamente el ítem ("9 - Infraestructuras resilientes")
        for kc, linea in lineas:
            if kc.replace(" ", "") == clave:
                cand = linea
                break
        # 2) una línea con la etiqueta delante ("Líneas de investigación Teoría de ...")
        if cand is None:
            PREFIJOS = ("lineasdeinvestigacion", "objetivosdedesarrollosostenibleods", "objetivosdedesarrollosostenible", "ods")
            for kc, linea in lineas:
                kc_c = kc.replace(" ", "")
                if kc_c != clave and kc_c.endswith(clave):
                    pref = kc_c[: len(kc_c) - len(clave)]
                    if pref in PREFIJOS:
                        cand = _recortar_prefijo(linea, len(pref))
                        break
        # 3) el ítem ocupa solo parte de una línea compacta
        #    ("HambreCero" dentro de "Hambre Cero, 3 - Salud y bienestar")
        if cand is None:
            for kc, linea in lineas:
                p = kc.replace(" ", "").find(clave)
                if p < 0:
                    continue
                trozo = _cortar_compacto(linea, p, len(clave))
                if trozo:
                    cand = _limpiar_prefijo_numerico(trozo)
                    break
        out.append(cand if cand else it)
    return out


def _extraer_listas_ficha(pdf_bytes: bytes, texto_total: str = "") -> Tuple[List[str], List[str]]:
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
            k = _norm_key(item).replace(" ", "")
            if k and k not in vistos:
                vistos.add(k)
                out.append(item)
        return out

    return _recuperar_espacios(dedupe(ods), texto_total), _recuperar_espacios(dedupe(lineas), texto_total)


def _extraer_financiadores(pdf_bytes: bytes) -> List[Dict[str, Any]]:
    """Sección 3. FINANCIADORES DEL PROYECTO: tabla Financiador | Dinero | Especie | Monto total."""
    financiadores: List[Dict[str, Any]] = []
    NO_FINANCIADOR = {"financiador", "financiacion", "dinero", "especie", "monto total", "monto", "rubro"}
    try:
        with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
            for page in pdf.pages:
                for table in (page.extract_tables() or []):
                    if not table:
                        continue
                    idx_header = None
                    for i, row in enumerate(table[:3]):
                        hn = [_norm_compact(c or "") for c in (row or [])]
                        no_vacios = [h for h in hn if h]
                        # la primera columna debe ser "Financiador"; la sección 4
                        # (RUBROS GENERALES DEL PROYECTO) también trae "Financiador"
                        # pero empieza por "Rubro": esa tabla NO es la de aquí.
                        if not no_vacios or no_vacios[0] != "financiador":
                            continue
                        if any("rubro" in h for h in hn):
                            continue
                        # el encabezado a veces se parte en dos filas:
                        # fila 0 = Financiador | Financiación ... ; fila 1 = Dinero | Especie | Monto total
                        hn2 = [_norm_compact(c or "") for c in (table[i + 1] or [])] if i + 1 < len(table) else []
                        if any(("dinero" in h) or ("especie" in h) or ("monto" in h) for h in hn + hn2):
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
                        # se ignoran las celdas de porcentaje ("100.00%")
                        celdas_valores = [c for c in row[idx_nombre + 1:] if "%" not in str(c or "")]
                        valores = [v for v in (_parse_dinero(c) for c in celdas_valores) if v is not None]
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


def _subtipo_desde_tipo(tipo: str) -> str:
    """La ficha trae las dos cosas en una sola celda:
    "Proyectos Internos - Recursos en Especie" -> subtipo = "Recursos en Especie"."""
    if not tipo:
        return ""
    for parte in re.split(r"\s*[-–—]\s*|:", tipo):
        np_ = _norm_key(parte)
        if "especie" in np_ and "dinero" not in np_:
            return _norm(parte)
        if "dinero" in np_ and "especie" not in np_:
            return _norm(parte)
    return ""


# Valores del CHECK de tipo_plazo en IMPACTOS_PROYECTO_INVESTIGACION
PLAZOS_IMPACTO = ("Corto Plazo", "Mediano Plazo", "Largo Plazo")


def _marcado(texto: Any) -> bool:
    """True si la celda trae un check ("✓", "X", "1", "Sí"...)."""
    t = str(texto or "").replace("\xa0", " ").strip()
    if not t:
        return False
    if any(c in t for c in "✓✔☑√"):
        return True
    return _norm_compact(t) in {"x", "xx", "1", "si", "true", "ok", "v"}


def _plazo_desde_texto(texto: Any) -> str:
    """'Corto/Mediano/Largo Plazo' si el texto lo menciona, si no ''.

    Acepta con o sin espacios ("Medianoplazo") y con o sin tildes.
    """
    k = _norm_key(str(texto or ""))
    kc = k.replace(" ", "")
    for plazo in PLAZOS_IMPACTO:
        pk = _norm_key(plazo)
        if pk in k or pk.replace(" ", "") in kc:
            return plazo
    return ""


# --- Sección 13 (IMPACTOS): extracción línea por línea con coordenadas --------

def _es_titulo_seccion(texto: str, x0: float) -> bool:
    """Título numerado de sección: "13. IMPACTOS DEL PROYECTO", "14. RIESGOS..."."""
    if x0 > 80:
        return False
    return bool(re.match(r"^\s*\d{1,2}\s*[.)]\s*\S", texto))


def _es_titulo_impactos(texto: str) -> bool:
    return "impacto" in _norm_compact(texto)


def _es_ruido_linea(texto: str) -> bool:
    """Pies de página, encabezados de la ficha y totales: nunca son datos."""
    lc = _norm_compact(texto)
    if not lc:
        return True
    if "formatodescarga" in lc or "fichadeproyecto" in lc:
        return True
    if re.fullmatch(r"pagina\d+de\d+", lc) or re.fullmatch(r"\d{1,3}", lc):
        return True
    return lc.startswith(("macroproceso", "procesogestionde", "total"))


def _es_cabecera_impactos(texto: str) -> bool:
    lc = _norm_compact(texto)
    return "tipo" in lc and "impacto" in lc and "justificacion" in lc


def _lineas_pagina(page: Any) -> List[Dict[str, Any]]:
    """Líneas de la página con coordenadas: palabras agrupadas por su 'top'."""
    palabras = page.extract_words()
    palabras.sort(key=lambda w: (w["top"], w["x0"]))
    lineas: List[Dict[str, Any]] = []
    for w in palabras:
        if lineas and abs(w["top"] - lineas[-1]["top"]) <= 3:
            ln = lineas[-1]
        else:
            ln = {"top": w["top"], "x0": w["x0"], "x1": w["x1"], "palabras": []}
            lineas.append(ln)
        ln["palabras"].append((w["x0"], w["x1"], w["text"]))
        ln["x0"] = min(ln["x0"], w["x0"])
        ln["x1"] = max(ln["x1"], w["x1"])
    for ln in lineas:
        ln["texto"] = " ".join(p[2] for p in ln["palabras"])
    return lineas


def _columna_por_x(center: float, edges: List[float]) -> Optional[int]:
    for i in range(len(edges) - 1):
        if edges[i] <= center < edges[i + 1]:
            return i
    return None


def _edges_desde_celdas(cells: Any) -> List[float]:
    return sorted({round(float(v), 2) for c in cells for v in (c[0], c[2])})


def _edges_desde_palabras(palabras: List[Tuple[float, float, str]]) -> List[float]:
    """Columnas por los huecos entre etiquetas del encabezado (sin celdas)."""
    ws = sorted(palabras, key=lambda p: p[0])
    grupos: List[List[float]] = [[ws[0][0], ws[0][1]]]
    for x0, x1, _ in ws[1:]:
        if x0 - grupos[-1][1] > 15:
            grupos.append([x0, x1])
        else:
            grupos[-1][1] = max(grupos[-1][1], x1)
    edges = [grupos[0][0] - 20.0]
    for i in range(len(grupos) - 1):
        edges.append((grupos[i][1] + grupos[i + 1][0]) / 2)
    edges.append(grupos[-1][1] + 20.0)
    return edges


def _coincide_layout(edges: List[float], esperado: List[float], tol: float = 6.0) -> bool:
    return len(edges) == len(esperado) and all(abs(a - b) <= tol for a, b in zip(edges, esperado))


def _layout_desde_encabezado(
    palabras: List[Tuple[float, float, str]], edges: List[float], fuente: str
) -> Dict[str, Any]:
    labels = ["" for _ in range(len(edges) - 1)]
    for x0, x1, txt in palabras:
        col = _columna_por_x((x0 + x1) / 2, edges)
        if col is not None:
            labels[col] = (labels[col] + " " + txt).strip()
    lc = [_norm_compact(l) for l in labels]
    tipo = next((i for i, c in enumerate(lc) if c.startswith("tipo") and "impacto" in c), 0)
    plazo = [i for i, c in enumerate(lc) if "plazo" in c]
    just = next((i for i, c in enumerate(lc) if "justificacion" in c), None)
    ind = next((i for i, c in enumerate(lc) if "indicador" in c), None)
    return {
        "edges": edges, "tipo": tipo, "plazo": plazo, "just": just, "ind": ind,
        "labels": labels, "fuente": fuente,
    }


def _bandas_desde_celdas(cells: Any) -> List[Tuple[float, float]]:
    """Bandas verticales = filas de la tabla (agrupando celdas con el mismo 'top')."""
    bandas: List[List[float]] = []
    for c in sorted(cells, key=lambda c: c[1]):
        t, b = float(c[1]), float(c[3])
        if bandas and abs(t - bandas[-1][0]) <= 2:
            bandas[-1][1] = max(bandas[-1][1], b)
        else:
            bandas.append([t, b])
    return [(t, b) for t, b in bandas]


def _partes_vacias() -> Dict[str, Any]:
    return {"tipo": [], "plazo": {}, "just": [], "ind": [], "otras": {}}


def _fila_desde_palabras(palabras: List[Tuple[float, float, str]], layout: Dict[str, Any]) -> Dict[str, Any]:
    partes = _partes_vacias()
    for x0, x1, txt in palabras:
        col = _columna_por_x((x0 + x1) / 2, layout["edges"])
        if col is None:
            continue
        if col == layout["tipo"]:
            partes["tipo"].append(txt)
        elif col in layout["plazo"]:
            partes["plazo"].setdefault(col, []).append(txt)
        elif col == layout["just"]:
            partes["just"].append(txt)
        elif col == layout["ind"]:
            partes["ind"].append(txt)
        else:
            partes["otras"].setdefault(col, []).append(txt)
    return partes


def _fusionar_partes(dest: Dict[str, Any], orig: Dict[str, Any]) -> None:
    dest["tipo"].extend(orig["tipo"])
    dest["just"].extend(orig["just"])
    dest["ind"].extend(orig["ind"])
    for c, ws in orig["plazo"].items():
        dest["plazo"].setdefault(c, []).extend(ws)
    for c, ws in orig["otras"].items():
        dest["otras"].setdefault(c, []).extend(ws)


def _plazo_de_fila(partes: Dict[str, Any], layout: Dict[str, Any]) -> str:
    """El plazo sale del check (o del texto) en la(s) columna(s) de plazo."""
    for col in layout["plazo"]:
        txt = _norm(" ".join(partes["plazo"].get(col, [])))
        if not txt:
            continue
        if _marcado(txt):
            nombre = _plazo_desde_texto(layout["labels"][col]) or _plazo_desde_texto(txt)
            if nombre:
                return nombre
            continue
        nombre = _plazo_desde_texto(txt)
        if nombre:
            return nombre
        if len(layout["plazo"]) == 1 and len(txt) <= 6:
            # check ilegible en una sola columna de plazo: se toma su encabezado
            return _plazo_desde_texto(layout["labels"][col])
    return ""


def _fila_final(partes: Dict[str, Any], layout: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    tipo = _norm(" ".join(partes["tipo"]))
    if not tipo:
        return None
    clave = _norm_compact(tipo)
    if clave.startswith("total") or clave in ("tipoimpacto", "justificacion", "indicadoresdefinidos"):
        return None
    just = _norm(" ".join(partes["just"]))
    if not just and layout["just"] is None and partes["otras"]:
        # sin columna de justificación explícita: la celda más larga que no sea el tipo
        just = _norm(" ".join(max(partes["otras"].values(), key=len)))
    plazo = _plazo_de_fila(partes, layout)
    if not plazo and not just:
        return None
    return {"tipo_impacto": tipo, "tipo_plazo": plazo, "justificacion": just}


def _unir_fragmentos(items: List[Dict[str, Any]], layout: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Une fragmentos de tipo generados por el salto de línea (modo línea)."""
    out: List[Dict[str, Any]] = []
    for item in items:
        partes = item["fila"]
        if out and item["frag"] and not _plazo_de_fila(partes, layout) and not partes["ind"]:
            tipo = _norm(" ".join(partes["tipo"]))
            if tipo and (tipo[:1].islower() or not _norm_compact(tipo).startswith("impacto")):
                _fusionar_partes(out[-1]["fila"], partes)
                continue
        out.append(item)
    return out


def _dentro_tabla(ln: Dict[str, Any], cubiertos: List[Tuple[float, float, float, float]]) -> bool:
    for bx0, by0, bx1, by1 in cubiertos:
        if by0 <= ln["top"] < by1 and bx0 - 2 <= ln["x0"] < bx1:
            return True
    return False


def _extraer_impactos(pdf_bytes: bytes) -> List[Dict[str, Any]]:
    """Sección 13. IMPACTOS DEL PROYECTO.

    Recorre las páginas línea por línea con sus coordenadas: la cabecera fija el
    layout de columnas (compartido entre páginas y tablas), las celdas dan las
    bandas de fila y una fila sin palabras en la columna de tipo es la
    continuación de la justificación de la fila anterior (el texto que se corta
    en el cambio de página se anexa a su fila).
    """
    items: List[Dict[str, Any]] = []
    layout: Optional[Dict[str, Any]] = None
    pendiente: Optional[Dict[str, Any]] = None
    try:
        with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
            for page in pdf.pages:
                lineas = _lineas_pagina(page)
                layout_prev = layout is not None
                tablas = page.find_tables()

                # --- cabecera de la sección: define el layout de columnas ---
                h: Optional[Tuple[int, int]] = None
                for i, ln in enumerate(lineas):
                    if _es_titulo_seccion(ln["texto"], ln["x0"]):
                        continue  # el título nunca es parte de la cabecera
                    if _es_cabecera_impactos(ln["texto"]):
                        h = (i, i)
                        break
                    lc = _norm_compact(ln["texto"])
                    if (
                        "tipo" in lc
                        and "impacto" in lc
                        and i + 1 < len(lineas)
                        and _es_cabecera_impactos(ln["texto"] + " " + lineas[i + 1]["texto"])
                    ):
                        h = (i, i + 1)  # cabecera partida en dos líneas
                        break
                header_top: Optional[float] = None
                if h is not None:
                    palabras_h = list(lineas[h[0]]["palabras"])
                    if h[1] != h[0]:
                        palabras_h += list(lineas[h[1]]["palabras"])
                    header_top = lineas[h[0]]["top"]
                    tabla_h = next(
                        (t for t in tablas if t.cells and t.bbox[1] <= header_top < t.bbox[3]),
                        None,
                    )
                    if tabla_h is not None:
                        layout = _layout_desde_encabezado(
                            palabras_h, _edges_desde_celdas(tabla_h.cells), "celdas"
                        )
                    else:
                        layout = _layout_desde_encabezado(
                            palabras_h, _edges_desde_palabras(palabras_h), "huecos"
                        )

                # --- cierre: un título de sección posterior termina la sección ---
                cierre_top: Optional[float] = None
                if layout_prev and layout is not None:
                    for ln in lineas:
                        if _es_titulo_seccion(ln["texto"], ln["x0"]) and not _es_titulo_impactos(
                            ln["texto"]
                        ):
                            cierre_top = (
                                ln["top"] if cierre_top is None else min(cierre_top, ln["top"])
                            )

                # --- tablas con celdas del layout: bandas de fila ---
                cubiertos: List[Tuple[float, float, float, float]] = []
                tablas_procesar: List[Any] = []
                if layout is not None and layout["fuente"] == "celdas":
                    for t in tablas:
                        if not t.cells:
                            continue
                        cubiertos.append(tuple(t.bbox))
                        if cierre_top is not None and t.bbox[1] >= cierre_top:
                            continue  # tabla posterior al título que cierra la sección
                        if _coincide_layout(_edges_desde_celdas(t.cells), layout["edges"]):
                            tablas_procesar.append(t)

                todas = [
                    (ln["top"], p[0], p[1], p[2]) for ln in lineas for p in ln["palabras"]
                ]
                for t in tablas_procesar:
                    for bt, bb in _bandas_desde_celdas(t.cells):
                        banda = [(x0, x1, txt) for (top, x0, x1, txt) in todas if bt <= top < bb]
                        if not banda:
                            continue
                        if _es_cabecera_impactos(" ".join(p[2] for p in banda)):
                            continue  # cabecera repetida
                        partes = _fila_desde_palabras(banda, layout)
                        if not partes["tipo"]:
                            if items:
                                _fusionar_partes(items[-1]["fila"], partes)  # continuación
                            continue
                        items.append({"frag": False, "fila": partes})

                # --- líneas fuera de tablas: modo línea con el mismo layout ---
                if layout is not None:
                    saltos = set(range(h[0], h[1] + 1)) if h else set()
                    for idx, ln in enumerate(lineas):
                        if idx in saltos or _dentro_tabla(ln, cubiertos):
                            continue
                        if cierre_top is not None and ln["top"] >= cierre_top:
                            continue
                        if _es_titulo_seccion(ln["texto"], ln["x0"]) or _es_ruido_linea(
                            ln["texto"]
                        ):
                            continue
                        if _es_cabecera_impactos(ln["texto"]):
                            continue
                        partes = _fila_desde_palabras(ln["palabras"], layout)
                        if partes["tipo"]:
                            if pendiente is not None:
                                partes["just"] = pendiente["just"] + partes["just"]
                                partes["ind"] = pendiente["ind"] + partes["ind"]
                                for c, ws in pendiente["plazo"].items():
                                    partes["plazo"][c] = list(ws) + partes["plazo"].get(c, [])
                                for c, ws in pendiente["otras"].items():
                                    partes["otras"][c] = list(ws) + partes["otras"].get(c, [])
                                pendiente = None
                            items.append({"frag": True, "fila": partes})
                        elif items:
                            _fusionar_partes(items[-1]["fila"], partes)
                        elif pendiente is None:
                            pendiente = partes
                        else:
                            _fusionar_partes(pendiente, partes)

                if cierre_top is not None:
                    break
    except Exception:
        pass

    if layout is None:
        return []
    items = _unir_fragmentos(items, layout)

    # dedupe: conserva la primera fila por tipo de impacto y completa los vacíos
    uniq: List[Dict[str, Any]] = []
    seen: Dict[str, int] = {}
    for item in items:
        imp = _fila_final(item["fila"], layout)
        if imp is None:
            continue
        k = _norm_compact(imp["tipo_impacto"])
        if not k:
            continue
        if k in seen:
            prev = uniq[seen[k]]
            if not prev["tipo_plazo"] and imp["tipo_plazo"]:
                prev["tipo_plazo"] = imp["tipo_plazo"]
            if not prev["justificacion"] and imp["justificacion"]:
                prev["justificacion"] = imp["justificacion"]
        else:
            seen[k] = len(uniq)
            uniq.append(dict(imp))
    return uniq


# Etiquetas de la sección 9. DESCRIPCIONES DEL PROYECTO
ETIQUETAS_DESCRIPCIONES = (
    ("Resumen ejecutivo", "resumen"),
    ("Problema de investigación", "problema_investigacion"),
    ("Pregunta del problema", "pregunta_problema"),
    ("Objetivo General", "objetivo_general"),
)

# Etiquetas que CIERRAN el campo en curso sin abrir uno nuevo (la justificación
# no es parte del problema y los objetivos específicos no son el objetivo general)
ETIQUETAS_CIERRE = (
    "Justificación",
    "Objetivos Específicos",
)


def _clave_etiqueta(texto: str) -> str:
    """Clave de comparación de una etiqueta/linea sin espacios, para que matchee
    aunque el PDF traiga las palabras pegadas ("Resumenejecutivo")."""
    return _norm_key(texto).replace(" ", "")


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

    etiquetas_norm = {_clave_etiqueta(lbl): key for lbl, key in ETIQUETAS_DESCRIPCIONES}
    cierres_norm = {_clave_etiqueta(lbl) for lbl in ETIQUETAS_CIERRE}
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
        lk_c = lk.replace(" ", "")
        if lk_c in cierres_norm:
            # "Justificación" / "Objetivos Específicos": cierra lo que esté abierto
            cerrar()
            continue
        if lk_c in etiquetas_norm:
            cerrar()
            actual = etiquetas_norm[lk_c]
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
        ods_nombres, lineas_nombres = _extraer_listas_ficha(pdf_bytes, texto_total)
    except Exception:
        ods_nombres, lineas_nombres = [], []
    try:
        financiadores = _extraer_financiadores(pdf_bytes)
    except Exception:
        financiadores = []
    try:
        impactos = _extraer_impactos(pdf_bytes)
    except Exception:
        impactos = []
    if not campos.get("subtipo_proyecto"):
        # primero la celda "Tipo de proyecto" ("Proyectos Internos - Recursos en
        # Especie"); solo si no viene, se deduce de los aportes del financiador
        subtipo_tipo = _subtipo_desde_tipo(campos.get("tipo_proyecto", ""))
        if subtipo_tipo:
            campos["subtipo_proyecto"] = subtipo_tipo
        elif financiadores:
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
        "impactos": impactos,
    }
