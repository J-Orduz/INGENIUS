"""Exporta las estadísticas de proyectos a Excel (4 hojas)."""

from typing import Any, Dict, List
import pandas as pd


class ExcelEstadisticasProyectosExporter:
    """Escribe Subtipos, Estados, Financiadores y Proyectos en un .xlsx."""

    def exportar(self, datos: Dict[str, Any], ruta: str) -> bool:
        try:
            subtipos = datos.get("subtipos", {})
            resumen = subtipos.get("resumen", {})

            # Hoja 1: subtipos con su desglose por tipo.
            filas_subtipos: List[Dict[str, Any]] = []
            for s in subtipos.get("donut", []):
                filas_subtipos.append(
                    {
                        "Subtipo": s["nombre"],
                        "Cantidad Proyectos": s["cantidad"],
                        "Porcentaje (%)": s["porcentaje"],
                    }
                )
            filas_subtipos.append({})
            filas_subtipos.append({"Subtipo": "TOTAL", "Cantidad Proyectos": resumen.get("total_pi", 0), "Porcentaje (%)": 100.0})
            filas_subtipos.append({})
            for d in subtipos.get("desglose", []):
                filas_subtipos.append(
                    {
                        "Subtipo": f"{d['nombre']} - Recursos en Especie",
                        "Cantidad Proyectos": d["especie"],
                        "Porcentaje (%)": "",
                    }
                )
                filas_subtipos.append(
                    {
                        "Subtipo": f"{d['nombre']} - Recursos en Dinero",
                        "Cantidad Proyectos": d["dinero"],
                        "Porcentaje (%)": "",
                    }
                )

            # Hoja 2: estados.
            filas_estados = [
                {
                    "Estado": e["nombre"],
                    "Cantidad Proyectos": e["cantidad"],
                    "Porcentaje (%)": e["porcentaje"],
                }
                for e in datos.get("estados", [])
            ]

            # Hoja 3: financiadores.
            filas_financiadores = [
                {
                    "Financiador": f["nombre_financiador"],
                    "Cantidad Proyectos": f["cantidad_proyectos"],
                    "Monto Especie": f["monto_especie"],
                    "Monto Dinero": f["monto_dinero"],
                }
                for f in datos.get("financiadores", [])
            ]

            # Hoja 4: lista de proyectos.
            filas_proyectos = [
                {
                    "Proyecto de Investigación": p["nombre_proyecto"],
                    "Estado": p["estado"],
                    "Tipo": p["nombre_tipo"],
                    "Subtipo": p["nombre_subtipo"],
                    "Fecha Inicio": p["fecha_inicio"],
                    "Fecha Finalización": p["fecha_finalizacion"],
                }
                for p in datos.get("proyectos", [])
            ]

            with pd.ExcelWriter(ruta, engine="openpyxl") as writer:
                pd.DataFrame(filas_subtipos).to_excel(writer, sheet_name="Subtipos", index=False)
                pd.DataFrame(filas_estados).to_excel(writer, sheet_name="Estados", index=False)
                pd.DataFrame(filas_financiadores).to_excel(
                    writer, sheet_name="Financiadores", index=False
                )
                pd.DataFrame(filas_proyectos).to_excel(writer, sheet_name="Proyectos", index=False)
            return True
        except Exception as e:  # noqa: BLE001 - el puerto devuelve bool
            print(f"Error al exportar estadísticas a Excel: {e}")
            return False
