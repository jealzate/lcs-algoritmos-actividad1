# Actividad 1: Diseño, análisis y comparación de algoritmos (Problema LCS)

**Autor:** Jhon Eduard Alzate Gómez  
**Asignatura:** Diseño Avanzado de Algoritmos — Bàtxelor en Informàtica (UNIPRO)

## Descripción del proyecto

Este proyecto implementa, analiza y compara experimentalmente tres algoritmos en Python para calcular y reconstruir la **Subsecuencia Común Más Larga (LCS - *Longest Common Subsequence*)** de dos cadenas de caracteres $A$ y $B$, sin utilizar librerías externas específicas de LCS:

1. **Versión A – Recursiva directa (`lcs_recursivo`)**: Evaluación directa de la recurrencia $T(m, n) = T(m-1, n) + T(m, n-1) + O(1)$ sin memorización, con coste temporal exponencial $O(2^{m+n})$ en el peor caso, profundidad de pila $O(m+n)$ y espacio auxiliar total acotado por $O((m+n)(1+\min(m,n)))$ (equivalente a $O(m \cdot n)$ para entradas no vacías).
2. **Versión B – Estrategia divide y conquista de Hirschberg (`lcs_hirschberg`)**: Combinación de divide y conquista con programación dinámica en espacio lineal mediante índices (sin copias ni inversión de cadenas en memoria), logrando coste temporal $O(m \cdot n)$ y complejidad espacial auxiliar $O(\min(m, n) + \log(\max(m, n)))$.
3. **Versión C – Programación dinámica tabular (`lcs_programacion_dinamica`)**: Construcción ascendente de la matriz $(m+1) \times (n+1)$ y reconstrucción de la subsecuencia óptima mediante recorrido inverso hasta que alguno de los índices llega a cero, con coste temporal y espacial $O(m \cdot n)$ para entradas no vacías.

---

## Estructura del proyecto

```text
.
├── lcs_algoritmos.py   # Implementación de las Versiones A, B y C comentadas en español
├── pruebas.py          # Verificación funcional (13 pruebas: casos límite, ALZTE y Entrenamiento 3 del Tema 3)
├── main.py             # Ejecución de experimentos (tiempo y memoria separados, 5 repeticiones)
├── graficas_util.py    # Generación de gráficas comparativas PNG con Matplotlib (eje X proporcional)
├── requirements.txt    # Dependencia opcional para generación de gráficas (matplotlib>=3.5.0)
├── Makefile            # Creación automática de .venv, instalación y ejecución (`make`) en macOS/Linux
├── ejecutar.bat        # Creación automática de .venv, instalación y ejecución (`ejecutar.bat`) en Windows
├── .gitignore          # Exclusión de archivos temporales (.venv, .DS_Store, __pycache__, etc.)
├── README.md           # Documentación e instrucciones de ejecución local
├── datasets/           # 5 parejas de pequeña escala (6 a 14) y 5 de gran escala (100 a 2000)
└── resultados/         # Tablas CSV, datos JSON y gráficas PNG generadas con Matplotlib
```

---

## Requisitos e instrucciones de ejecución

* **Python 3.8 o superior** (compatible con Windows, macOS y Linux).
* **Dependencias**: Los algoritmos, las pruebas funcionales y las mediciones de tiempo y memoria emplean únicamente la librería estándar de Python (`time`, `tracemalloc`, `multiprocessing`, `queue`, `statistics`, `csv`, `json`). Para la generación de las gráficas PNG se utiliza `matplotlib` (`requirements.txt`).

Existen **tres formas** de ejecutar el proyecto desde una terminal situada en la carpeta raíz del repositorio:

### Opción 1: Ejecución automatizada con un único comando (Recomendada)

Si no deseas crear el entorno virtual ni instalar librerías manualmente, puedes utilizar el automatizador incluido. Este comando crea automáticamente un entorno virtual local `.venv` (si no existe), instala `matplotlib` desde `requirements.txt` dentro de `.venv` y ejecuta `main.py` generando tanto las tablas CSV/JSON como las 3 gráficas PNG:

* **En macOS / Linux:**
  ```bash
  make
  ```
* **En Windows (CMD o PowerShell):**
  ```bat
  ejecutar.bat
  ```

### Opción 2: Ejecución manual paso a paso con entorno virtual (`.venv`)

Si prefieres crear el entorno virtual e instalar las dependencias manualmente desde la terminal antes de lanzar el programa:

* **En macOS / Linux:**
  ```bash
  python3 -m venv .venv
  .venv/bin/python -m pip install -r requirements.txt
  .venv/bin/python main.py
  ```
* **En Windows:**
  ```bat
  python -m venv .venv
  .venv\Scripts\python -m pip install -r requirements.txt
  .venv\Scripts\python main.py
  ```

### Opción 3: Ejecución directa sin instalar dependencias externas

Si ejecutas directamente el script principal con el intérprete del sistema sin haber instalado `matplotlib`:

```bash
python3 main.py
```

El programa ejecutará igualmente las **13 pruebas funcionales**, los **experimentos de pequeña y gran escala** y exportará las tablas **CSV y JSON** en `resultados/` utilizando exclusivamente la librería estándar de Python (mostrando únicamente un aviso informativo si `matplotlib` no está instalado en ese entorno).

---

### Regeneración de gráficas sin repetir los experimentos

Si deseas regenerar únicamente las tres imágenes PNG a partir de las mediciones ya guardadas en `resultados/resultados_experimentos.json` (sin volver a ejecutar los experimentos ni sobrescribir los CSV/JSON de referencia), ejecuta:

```bash
make graphs
```
*(O bien `.venv/bin/python graficas_util.py` / `python3 graficas_util.py`).*

---

## Metodología experimental y estados de la Versión A en gran escala

Al ejecutar `main.py`, el programa:
1. Lanza la batería de **13 pruebas funcionales** (`verificar_algoritmos()`).
2. Ejecuta el **Experimento 1 (pequeña escala, longitudes 6 a 14)** sobre el alfabeto `"ALZTE"` comparando las Versiones A, B y C.
3. Ejecuta el **Experimento 2 (gran escala, longitudes 100, 250, 500, 1000 y 2000 símbolos)**:
   * Para las **Versiones B y C**, mide de forma separada el **tiempo de CPU** (mediana de 5 repeticiones con `time.process_time()` y sin `tracemalloc`) y el **pico de memoria rastreada por Python en KiB** (`tracemalloc.get_traced_memory()`).
   * Para la **Versión A**, evalúa individualmente cada pareja en un subproceso independiente (`spawn`) aplicando una espera `proceso.join(timeout=1.0)` tras iniciar el proceso, gestionando cuatro estados posibles:
     * `OK`: el subproceso termina dentro del límite y a continuación se mide su pico de memoria en KiB en un segundo subproceso controlado con el mismo límite de tiempo.
     * `Timeout (> 1.0 s)`: el subproceso sigue activo tras `join(timeout=1.0)` y se detiene (observado en el entorno de referencia para $N \in \{100, 250, 500\}$).
     * `RecursionError (pila)`: se alcanza el límite de profundidad de recursión de Python (observado en el entorno de referencia para $N \in \{1000, 2000\}$, con estado de memoria `"Límite de profundidad de recursión"`).
     * `Error`: cualquier otra excepción controlada.
   * *Nota sobre el entorno*: Dado que el tiempo de espera de `join(timeout=1.0)` se aplica sobre un subproceso creado con `spawn`, la sobrecarga de creación, ejecución y cierre del proceso depende del sistema operativo y del hardware, por lo que los estados registrados pueden variar según el entorno de ejecución.
