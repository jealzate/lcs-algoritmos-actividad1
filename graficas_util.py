"""
Módulo: graficas_util.py
Actividad 1: Diseño, análisis y comparación de algoritmos (Problema LCS)

Genera las tres gráficas comparativas en formato PNG utilizando `matplotlib`
con un eje horizontal proporcional al tamaño de entrada y posicionamiento de
etiquetas sin solapamientos. También puede ejecutarse directamente (`python3 graficas_util.py`)
para regenerar las imágenes PNG a partir del archivo `resultados_experimentos.json`
sin necesidad de repetir los experimentos ni sobrescribir las mediciones.
"""

import json
import os


def generar_grafica_comparativa(
    ruta_salida: str,
    titulo: str,
    subtitulo: str,
    etiqueta_x: str,
    etiqueta_y: str,
    valores_x: list,
    series: list,
) -> bool:
    """
    Dibuja y guarda una gráfica comparativa de líneas con eje horizontal
    proporcional utilizando `matplotlib`. Devuelve True si la gráfica se
    generó con éxito o False si `matplotlib` no está instalado.
    """
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        return False

    fig, ax = plt.subplots(figsize=(8.6, 4.9), dpi=160)

    max_y = max(v for s in series for v in s["valores"] if v is not None)
    ax.set_ylim(-max_y * 0.04, max_y * 1.18)

    for idx_s, serie in enumerate(series):
        r, g, b = serie["color"]
        color_norm = (r / 255.0, g / 255.0, b / 255.0)
        valores_y = serie["valores"]

        estilo_linea = serie.get("linestyle", "-")
        marcador = serie.get("marker", "o")
        tam_marcador = serie.get("markersize", 6)
        grosor_linea = serie.get("linewidth", 2.2)

        ax.plot(
            valores_x,
            valores_y,
            linestyle=estilo_linea,
            marker=marcador,
            markersize=tam_marcador,
            linewidth=grosor_linea,
            color=color_norm,
            label=serie["nombre"],
        )

        # Se anotan los valores por encima del área del eje X para evitar que
        # se solapen con los números de las marcas del eje horizontal.
        for idx_p, (vx, vy) in enumerate(zip(valores_x, valores_y)):
            if len(series) == 3 and idx_s > 0:
                continue
            if len(valores_x) == 5 and valores_x[-1] >= 1000 and idx_p == 0 and idx_s == 1:
                continue

            if max_y >= 100:
                txt_val = f"{vy:.1f}"
            elif max_y >= 1:
                txt_val = f"{vy:.2f}"
            else:
                txt_val = f"{vy:.3f}"

            if idx_s == 0:
                offset_x, offset_y = 0, 9
            else:
                if vy < max_y * 0.12:
                    offset_x, offset_y = 14, 5
                else:
                    offset_x, offset_y = 0, -14

            ax.annotate(
                txt_val,
                (vx, vy),
                textcoords="offset points",
                xytext=(offset_x, offset_y),
                ha="center",
                fontsize=8,
                fontweight="bold",
                color=color_norm,
            )

    ax.set_title(f"{titulo}\n{subtitulo}", fontsize=10.5, fontweight="bold", pad=10)
    ax.set_xlabel(etiqueta_x, fontsize=9.5, fontweight="bold")
    ax.set_ylabel(etiqueta_y, fontsize=9.5, fontweight="bold")
    ax.set_xticks(valores_x)
    ax.tick_params(axis="both", labelsize=8.5)
    ax.grid(True, linestyle="--", alpha=0.45)
    ax.legend(fontsize=8.5, loc="upper left", frameon=True)

    fig.tight_layout()
    fig.savefig(ruta_salida)
    plt.close(fig)
    return True


def generar_graficas_desde_resultados(directorio_resultados: str = None) -> bool:
    """
    Lee el archivo `resultados_experimentos.json` de `directorio_resultados` y
    regenera las tres gráficas PNG sin repetir las mediciones experimentales.
    """
    if directorio_resultados is None:
        directorio_base = os.path.dirname(os.path.abspath(__file__))
        directorio_resultados = os.path.join(directorio_base, "resultados")

    ruta_json = os.path.join(directorio_resultados, "resultados_experimentos.json")
    with open(ruta_json, "r", encoding="utf-8") as f_json:
        datos = json.load(f_json)

    resultados_pequenos = datos["experimento_pequena_escala"]
    resultados_grandes = datos["experimento_gran_escala"]
    longitudes_pequenas = [r["longitud"] for r in resultados_pequenos]
    longitudes_grandes = [r["longitud"] for r in resultados_grandes]

    ruta_g1 = os.path.join(directorio_resultados, "grafica_1_tiempo_recursivo.png")
    ok1 = generar_grafica_comparativa(
        ruta_salida=ruta_g1,
        titulo="Gráfica 1: Tiempo de CPU en pequeña escala (N = 6 a 14)",
        subtitulo="Crecimiento exponencial O(2^(m+n)) de la Versión A frente a las Versiones B y C",
        etiqueta_x="Longitud de las cadenas (N = m = n)",
        etiqueta_y="Tiempo de CPU (ms)",
        valores_x=longitudes_pequenas,
        series=[
            {
                "nombre": "Versión A (Recursiva directa)",
                "color": (210, 45, 45),
                "valores": [r["tiempo_a_ms"] for r in resultados_pequenos],
            },
            {
                "nombre": "Versión B (Hirschberg)",
                "color": (30, 110, 210),
                "valores": [r["tiempo_b_ms"] for r in resultados_pequenos],
                "linestyle": "-",
                "marker": "o",
                "markersize": 7,
                "linewidth": 2.6,
            },
            {
                "nombre": "Versión C (PD Tabular)",
                "color": (35, 160, 85),
                "valores": [r["tiempo_c_ms"] for r in resultados_pequenos],
                "linestyle": "--",
                "marker": "s",
                "markersize": 4.5,
                "linewidth": 1.8,
            },
        ],
    )
    if not ok1:
        return False

    ruta_g2 = os.path.join(directorio_resultados, "grafica_2_tiempo_gran_escala.png")
    generar_grafica_comparativa(
        ruta_salida=ruta_g2,
        titulo="Gráfica 2: Tiempo de CPU en gran escala (N = 100 a 2000)",
        subtitulo="Mediana de 5 ejecuciones independientes O(m·n) (sin sobrecarga de tracemalloc)",
        etiqueta_x="Longitud de las cadenas (símbolos)",
        etiqueta_y="Tiempo de CPU (ms)",
        valores_x=longitudes_grandes,
        series=[
            {
                "nombre": "Versión B (Hirschberg)",
                "color": (30, 110, 210),
                "valores": [r["tiempo_b_ms"] for r in resultados_grandes],
            },
            {
                "nombre": "Versión C (PD Tabular)",
                "color": (35, 160, 85),
                "valores": [r["tiempo_c_ms"] for r in resultados_grandes],
            },
        ],
    )

    ruta_g3 = os.path.join(directorio_resultados, "grafica_3_memoria_gran_escala.png")
    generar_grafica_comparativa(
        ruta_salida=ruta_g3,
        titulo="Gráfica 3: Pico de memoria en gran escala (N = 100 a 2000)",
        subtitulo="Espacio auxiliar O(min(m,n) + log(max(m,n))) de Hirschberg (B) frente a O(m·n) de PD (C)",
        etiqueta_x="Longitud de las cadenas (símbolos)",
        etiqueta_y="Memoria pico rastreada (KiB)",
        valores_x=longitudes_grandes,
        series=[
            {
                "nombre": "Versión C (PD Tabular)",
                "color": (35, 160, 85),
                "valores": [r["memoria_c_kb"] for r in resultados_grandes],
            },
            {
                "nombre": "Versión B (Hirschberg)",
                "color": (30, 110, 210),
                "valores": [r["memoria_b_kb"] for r in resultados_grandes],
            },
        ],
    )
    return True


if __name__ == "__main__":
    if generar_graficas_desde_resultados():
        print("Gráficas PNG regeneradas correctamente desde resultados_experimentos.json.")
    else:
        print(
            "Error: matplotlib no está instalado. Ejecute: python3 -m pip install -r requirements.txt"
        )
