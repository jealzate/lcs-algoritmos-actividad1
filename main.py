"""
Módulo: main.py
Actividad 1: Diseño, análisis y comparación de algoritmos (Problema LCS)

Punto de entrada principal del proyecto. Al ejecutarse con un único comando
(`python3 main.py` o `make`), realiza las siguientes acciones:
    1. Ejecuta las 13 pruebas funcionales de verificación (`verificar_algoritmos`).
    2. Ejecuta el bloque experimental en pequeña escala (longitudes 6 a 14)
       comparando las Versiones A, B y C sobre el alfabeto "ALZTE".
    3. Ejecuta el bloque experimental en gran escala con cinco parejas de
       longitud creciente (100, 250, 500, 1000 y 2000 símbolos), evaluando
       individualmente la Versión A en cada pareja mediante un subproceso con
       espera máxima `join(timeout=1.0)` tras `start()` y gestionando posibles
       excepciones de límite de profundidad de recursión (`RecursionError`).
    4. Realiza mediciones independientes para el tiempo de CPU (5 repeticiones
       por tamaño tomando la mediana, sin sobrecarga de `tracemalloc`) y para
       el pico de memoria rastreada por Python en KiB (`tracemalloc` en
       ejecución separada).
    5. Exporta los datasets y los resultados en tablas CSV y JSON, y actualiza
       las gráficas comparativas en formato PNG dentro de `resultados/`.
"""

import csv
import json
import multiprocessing
import os
import queue
import random
import statistics
import time
import tracemalloc

from graficas_util import generar_graficas_desde_resultados
from lcs_algoritmos import (
    lcs_hirschberg,
    lcs_programacion_dinamica,
    lcs_recursivo,
)
from pruebas import es_subsecuencia, verificar_algoritmos

ALFABETO_PROYECTO = "ALZTE"
REPETICIONES_TIEMPO = 5
LIMITE_TIEMPO_RECURSIVO_S = 1.0


def generar_pareja_cadenas(longitud: int, semilla: int) -> tuple:
    """
    Genera una pareja de cadenas pseudoaleatorias sobre el alfabeto "ALZTE"
    utilizando una semilla fija para asegurar que los datos de entrada sean
    reproducibles en distintas ejecuciones.
    """
    generador = random.Random(semilla)
    cadena_a = "".join(generador.choice(ALFABETO_PROYECTO) for _ in range(longitud))
    cadena_b = "".join(generador.choice(ALFABETO_PROYECTO) for _ in range(longitud))
    return cadena_a, cadena_b


def medir_tiempo_cpu(
    funcion_algoritmo, cadena_a: str, cadena_b: str, repeticiones: int = REPETICIONES_TIEMPO
) -> dict:
    """
    Mide el tiempo de CPU (en milisegundos) sin activar `tracemalloc` para no
    introducir sobrecarga en el intérprete. Ejecuta el algoritmo `repeticiones`
    veces y devuelve la mediana, el mínimo y el máximo registrados.
    """
    tiempos_ms = []
    resultado_lcs = ""

    for _ in range(repeticiones):
        inicio = time.process_time()
        resultado_lcs = funcion_algoritmo(cadena_a, cadena_b)
        fin = time.process_time()
        tiempos_ms.append((fin - inicio) * 1000.0)

    return {
        "lcs": resultado_lcs,
        "longitud_lcs": len(resultado_lcs),
        "mediana_ms": round(statistics.median(tiempos_ms), 4),
        "min_ms": round(min(tiempos_ms), 4),
        "max_ms": round(max(tiempos_ms), 4),
    }


def medir_memoria_pico(funcion_algoritmo, cadena_a: str, cadena_b: str) -> dict:
    """
    Mide de forma independiente el pico máximo de memoria asignada y rastreada
    por Python (en KiB, dividiendo los bytes entre 1024) durante una ejecución
    aislada del algoritmo mediante el módulo estándar `tracemalloc`.
    """
    tracemalloc.start()
    resultado_lcs = funcion_algoritmo(cadena_a, cadena_b)
    _, pico_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    return {
        "longitud_lcs": len(resultado_lcs),
        "memoria_kb": round(pico_bytes / 1024.0, 3),
        "memoria_bytes": pico_bytes,
    }


def _trabajador_recursivo_tiempo(cadena_a: str, cadena_b: str, cola_salida) -> None:
    """
    Función ejecutada en un subproceso independiente para medir el tiempo de
    CPU de la Versión A sin `tracemalloc`, capturando `RecursionError` o
    cualquier otra excepción y enviando el resultado a través de la cola.
    """
    try:
        inicio = time.process_time()
        res = lcs_recursivo(cadena_a, cadena_b)
        fin = time.process_time()
        cola_salida.put(("OK", len(res), round((fin - inicio) * 1000.0, 4)))
    except RecursionError:
        cola_salida.put(("RecursionError", None, None))
    except Exception as exc:
        cola_salida.put((f"Error: {type(exc).__name__}", None, None))


def _trabajador_recursivo_memoria(cadena_a: str, cadena_b: str, cola_salida) -> None:
    """
    Función ejecutada en un subproceso independiente para medir de forma
    controlada el pico de memoria con `tracemalloc` cuando la Versión A ha
    finalizado dentro del tiempo límite.
    """
    try:
        tracemalloc.start()
        res = lcs_recursivo(cadena_a, cadena_b)
        _, pico_bytes = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        cola_salida.put(("OK", len(res), round(pico_bytes / 1024.0, 3)))
    except RecursionError:
        cola_salida.put(("RecursionError", None, None))
    except Exception as exc:
        cola_salida.put((f"Error: {type(exc).__name__}", None, None))


def _ejecutar_subproceso_con_cola(objetivo, args_tupla: tuple, limite_segundos: float) -> tuple:
    """
    Inicia un subproceso con contexto `spawn`, espera su finalización mediante
    `proceso.join(timeout=limite_segundos)` y extrae la respuesta de la cola
    usando `cola.get(timeout=0.5)` con captura de `queue.Empty`. Garantiza el
    cierre explícito del proceso y de la cola en un bloque `finally`.
    """
    ctx = multiprocessing.get_context("spawn")
    cola = ctx.Queue()
    proceso = ctx.Process(target=objetivo, args=(*args_tupla, cola))

    try:
        inicio_reloj = time.perf_counter()
        proceso.start()
        proceso.join(timeout=limite_segundos)
        duracion_reloj = round(time.perf_counter() - inicio_reloj, 3)

        if proceso.is_alive():
            proceso.terminate()
            proceso.join()
            return ("Timeout", None, None, duracion_reloj)

        try:
            codigo, long_lcs, valor = cola.get(timeout=0.5)
            return (codigo, long_lcs, valor, duracion_reloj)
        except queue.Empty:
            return (f"Error (salida {proceso.exitcode})", None, None, duracion_reloj)
    finally:
        if proceso.is_alive():
            proceso.terminate()
            proceso.join()
        proceso.close()
        cola.close()
        cola.join_thread()


def probar_recursivo_con_limite(cadena_a: str, cadena_b: str, limite_segundos: float) -> dict:
    """
    Evalúa la Versión A (recursiva directa) aplicando un tiempo máximo de espera
    `join(timeout=limite_segundos)` tras iniciar el subproceso. Debido a que el
    subproceso se crea con `spawn`, el tiempo de reloj observado incluye la
    sobrecarga de arranque y cierre del proceso en el sistema operativo.
    Si la medición de tiempo finaliza en estado `OK`, realiza una segunda
    ejecución controlada con el mismo límite de tiempo para medir el pico de
    memoria en KiB con `tracemalloc` sin bloquear el programa principal.
    """
    codigo_t, long_lcs, tiempo_ms, duracion_t = _ejecutar_subproceso_con_cola(
        _trabajador_recursivo_tiempo, (cadena_a, cadena_b), limite_segundos
    )

    if codigo_t == "Timeout":
        return {
            "codigo_estado": "Timeout",
            "estado_tiempo": f"Timeout (> {limite_segundos:.1f} s)",
            "estado_memoria": "No completado (Timeout)",
            "tiempo_reloj_s": duracion_t,
        }

    if codigo_t == "RecursionError":
        return {
            "codigo_estado": "RecursionError",
            "estado_tiempo": "RecursionError (pila)",
            "estado_memoria": "Límite de profundidad de recursión",
            "tiempo_reloj_s": duracion_t,
        }

    if codigo_t == "OK":
        codigo_m, _, memoria_kib, _ = _ejecutar_subproceso_con_cola(
            _trabajador_recursivo_memoria, (cadena_a, cadena_b), limite_segundos
        )
        if codigo_m == "OK" and memoria_kib is not None:
            estado_mem = memoria_kib
        elif codigo_m == "Timeout":
            estado_mem = f"Timeout en tracemalloc (> {limite_segundos:.1f} s)"
        elif codigo_m == "RecursionError":
            estado_mem = "Límite de profundidad de recursión"
        else:
            estado_mem = codigo_m

        return {
            "codigo_estado": "OK",
            "estado_tiempo": round(tiempo_ms, 2),
            "estado_memoria": estado_mem,
            "longitud_lcs": long_lcs,
            "tiempo_reloj_s": duracion_t,
        }

    return {
        "codigo_estado": "Error",
        "estado_tiempo": codigo_t,
        "estado_memoria": codigo_t,
        "tiempo_reloj_s": duracion_t,
    }


def ejecutar_experimentos() -> None:
    """
    Ejecuta los dos bloques experimentales sobre el alfabeto "ALZTE", guarda
    los datasets de entrada tanto de pequeña como de gran escala, exporta las
    tablas CSV y JSON y actualiza las gráficas comparativas PNG.
    """
    directorio_base = os.path.dirname(os.path.abspath(__file__))
    directorio_resultados = os.path.join(directorio_base, "resultados")
    directorio_datasets = os.path.join(directorio_base, "datasets")
    os.makedirs(directorio_resultados, exist_ok=True)
    os.makedirs(directorio_datasets, exist_ok=True)

    # Experimento 1: Pequeña escala (longitudes 6, 8, 10, 12 y 14).
    # Se ejecutan las tres versiones (A, B y C) realizando 5 repeticiones para el
    # tiempo de CPU y una medición independiente para la memoria pico en KiB.
    print("=" * 82)
    print(
        f"2. EXPERIMENTO 1: PEQUEÑA ESCALA (N = 6 A 14, ALFABETO '{ALFABETO_PROYECTO}', {REPETICIONES_TIEMPO} REP.)"
    )
    print("=" * 82)
    cabecera_exp1 = (
        f"{'Longitud':>8} | {'LCS':>4} | {'T. Rec (ms)':>12} | {'T. Hirs (ms)':>12} | "
        f"{'T. PD (ms)':>11} | {'Mem Rec (KiB)':>13} | {'Mem Hirs (KiB)':>14} | {'Mem PD (KiB)':>12}"
    )
    print(cabecera_exp1)
    print("-" * len(cabecera_exp1))

    longitudes_pequenas = [6, 8, 10, 12, 14]
    resultados_pequenos = []

    for idx, longitud in enumerate(longitudes_pequenas):
        cad_a, cad_b = generar_pareja_cadenas(longitud, semilla=100 + idx)

        ruta_dataset_peq = os.path.join(
            directorio_datasets, f"pequena_{idx + 1}_len_{longitud}.txt"
        )
        with open(ruta_dataset_peq, "w", encoding="utf-8") as f_peq:
            f_peq.write(f"CADENA_A={cad_a}\nCADENA_B={cad_b}\n")

        t_a = medir_tiempo_cpu(lcs_recursivo, cad_a, cad_b)
        t_b = medir_tiempo_cpu(lcs_hirschberg, cad_a, cad_b)
        t_c = medir_tiempo_cpu(lcs_programacion_dinamica, cad_a, cad_b)

        m_a = medir_memoria_pico(lcs_recursivo, cad_a, cad_b)
        m_b = medir_memoria_pico(lcs_hirschberg, cad_a, cad_b)
        m_c = medir_memoria_pico(lcs_programacion_dinamica, cad_a, cad_b)

        assert t_a["longitud_lcs"] == t_b["longitud_lcs"] == t_c["longitud_lcs"]

        fila = {
            "longitud": longitud,
            "longitud_lcs": t_c["longitud_lcs"],
            "tiempo_a_ms": t_a["mediana_ms"],
            "tiempo_b_ms": t_b["mediana_ms"],
            "tiempo_c_ms": t_c["mediana_ms"],
            "memoria_a_kb": m_a["memoria_kb"],
            "memoria_b_kb": m_b["memoria_kb"],
            "memoria_c_kb": m_c["memoria_kb"],
        }
        resultados_pequenos.append(fila)

        print(
            f"{longitud:>8} | {fila['longitud_lcs']:>4} | {fila['tiempo_a_ms']:>12.4f} | "
            f"{fila['tiempo_b_ms']:>12.4f} | {fila['tiempo_c_ms']:>11.4f} | "
            f"{fila['memoria_a_kb']:>13.3f} | {fila['memoria_b_kb']:>14.3f} | "
            f"{fila['memoria_c_kb']:>12.3f}"
        )

    print()

    # Experimento 2: Gran escala (longitudes 100, 250, 500, 1000 y 2000).
    # Se ejecuta realmente la Versión A para cada una de las cinco parejas en un
    # subproceso independiente con join(timeout=1.0), registrando si se produce
    # Timeout (> 1.0 s) o RecursionError (pila).
    print("=" * 82)
    print(
        f"3. EXPERIMENTO 2: GRAN ESCALA (N = 100 A 2000, ALFABETO '{ALFABETO_PROYECTO}', {REPETICIONES_TIEMPO} REP.)"
    )
    print("=" * 82)
    cabecera_exp2 = (
        f"{'Longitud':>8} | {'LCS':>5} | {'Resultado Ver. A':>21} | {'T. Hirs (ms)':>12} | "
        f"{'T. PD (ms)':>11} | {'Mem Hirs (KiB)':>14} | {'Mem PD (KiB)':>13} | {'Ahorro Mem':>10}"
    )
    print(cabecera_exp2)
    print("-" * len(cabecera_exp2))

    longitudes_grandes = [100, 250, 500, 1000, 2000]
    resultados_grandes = []

    for idx, longitud in enumerate(longitudes_grandes):
        cad_a, cad_b = generar_pareja_cadenas(longitud, semilla=500 + idx)

        ruta_dataset = os.path.join(directorio_datasets, f"pareja_{idx + 1}_len_{longitud}.txt")
        with open(ruta_dataset, "w", encoding="utf-8") as f_data:
            f_data.write(f"CADENA_A={cad_a}\nCADENA_B={cad_b}\n")

        prueba_a = probar_recursivo_con_limite(cad_a, cad_b, LIMITE_TIEMPO_RECURSIVO_S)

        t_b = medir_tiempo_cpu(lcs_hirschberg, cad_a, cad_b)
        t_c = medir_tiempo_cpu(lcs_programacion_dinamica, cad_a, cad_b)

        m_b = medir_memoria_pico(lcs_hirschberg, cad_a, cad_b)
        m_c = medir_memoria_pico(lcs_programacion_dinamica, cad_a, cad_b)

        assert t_b["longitud_lcs"] == t_c["longitud_lcs"], "Error: longitudes LCS distintas"
        assert es_subsecuencia(t_b["lcs"], cad_a) and es_subsecuencia(t_b["lcs"], cad_b)
        assert es_subsecuencia(t_c["lcs"], cad_a) and es_subsecuencia(t_c["lcs"], cad_b)

        ahorro_memoria = (1.0 - (m_b["memoria_kb"] / m_c["memoria_kb"])) * 100.0

        fila = {
            "longitud": longitud,
            "longitud_lcs": t_c["longitud_lcs"],
            "estado_a": prueba_a["codigo_estado"],
            "tiempo_a_ms": prueba_a["estado_tiempo"],
            "tiempo_b_ms": round(t_b["mediana_ms"], 2),
            "tiempo_b_min_ms": round(t_b["min_ms"], 2),
            "tiempo_b_max_ms": round(t_b["max_ms"], 2),
            "tiempo_c_ms": round(t_c["mediana_ms"], 2),
            "tiempo_c_min_ms": round(t_c["min_ms"], 2),
            "tiempo_c_max_ms": round(t_c["max_ms"], 2),
            "memoria_a_kb": prueba_a["estado_memoria"],
            "memoria_b_kb": round(m_b["memoria_kb"], 2),
            "memoria_c_kb": round(m_c["memoria_kb"], 2),
            "ahorro_memoria_pct": round(ahorro_memoria, 2),
        }
        resultados_grandes.append(fila)

        print(
            f"{longitud:>8} | {fila['longitud_lcs']:>5} | {str(fila['tiempo_a_ms']):>21} | "
            f"{fila['tiempo_b_ms']:>12.2f} | {fila['tiempo_c_ms']:>11.2f} | "
            f"{fila['memoria_b_kb']:>14.2f} | {fila['memoria_c_kb']:>13.2f} | "
            f"{fila['ahorro_memoria_pct']:>9.2f}%"
        )

    # Se guardan las tablas de resultados en formato CSV y JSON dentro de la
    # carpeta `resultados/`.
    ruta_csv_peq = os.path.join(directorio_resultados, "tabla_pequena_escala.csv")
    with open(ruta_csv_peq, "w", newline="", encoding="utf-8") as f_csv:
        escritor = csv.DictWriter(f_csv, fieldnames=list(resultados_pequenos[0].keys()))
        escritor.writeheader()
        escritor.writerows(resultados_pequenos)

    ruta_csv_gra = os.path.join(directorio_resultados, "tabla_gran_escala.csv")
    with open(ruta_csv_gra, "w", newline="", encoding="utf-8") as f_csv:
        escritor = csv.DictWriter(f_csv, fieldnames=list(resultados_grandes[0].keys()))
        escritor.writeheader()
        escritor.writerows(resultados_grandes)

    ruta_json = os.path.join(directorio_resultados, "resultados_experimentos.json")
    with open(ruta_json, "w", encoding="utf-8") as f_json:
        json.dump(
            {
                "alfabeto": ALFABETO_PROYECTO,
                "repeticiones_tiempo": REPETICIONES_TIEMPO,
                "limite_tiempo_recursivo_s": LIMITE_TIEMPO_RECURSIVO_S,
                "experimento_pequena_escala": resultados_pequenos,
                "experimento_gran_escala": resultados_grandes,
            },
            f_json,
            indent=4,
        )

    # Se actualizan las tres gráficas comparativas a partir del archivo JSON
    # recién generado utilizando Matplotlib.
    matplotlib_disponible = generar_graficas_desde_resultados(directorio_resultados)

    print("\n" + "=" * 82)
    print("4. ARCHIVOS Y GRÁFICAS EN CARPETA RESULTADOS")
    print("=" * 82)
    print(f" - Tabla CSV (pequeña escala) : {ruta_csv_peq}")
    print(f" - Tabla CSV (gran escala)    : {ruta_csv_gra}")
    print(f" - Datos JSON                 : {ruta_json}")
    if not matplotlib_disponible:
        print(
            " Aviso: matplotlib no está instalado en este entorno. Se han actualizado "
            "los CSV y JSON; para regenerar las imágenes PNG con los valores de esta "
            "ejecución, instale las dependencias (python3 -m pip install -r requirements.txt)."
        )
    print("=" * 82)


if __name__ == "__main__":
    verificar_algoritmos()
    ejecutar_experimentos()
