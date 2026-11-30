"""
Módulo: lcs_algoritmos.py
Actividad 1: Diseño, análisis y comparación de algoritmos (Problema LCS)

Este archivo contiene la implementación de los tres algoritmos solicitados para
calcular la Subsecuencia Común Más Larga (LCS) de dos cadenas de caracteres,
sin utilizar librerías externas específicas de LCS:
    - Versión A: Recursiva directa (sin memorización).
    - Versión B: Estrategia divide y conquista de Hirschberg.
    - Versión C: Programación dinámica tabular.
"""


def lcs_recursivo(cadena_a: str, cadena_b: str) -> str:
    """
    Versión A - Algoritmo recursivo directo (sin memorización).

    Calcula la subsecuencia común más larga comparando recursivamente los
    caracteres desde el final de ambas cadenas hacia el inicio. En el peor caso,
    cuando los caracteres no coinciden, la recurrencia T(m, n) = T(m-1, n) + T(m, n-1) + O(1)
    produce un coste temporal exponencial acotado por O(2^(m+n)). La profundidad
    máxima de la pila de llamadas es O(m + n), y al considerar las subsecuencias
    parciales retenidas en las ramas activas, el espacio auxiliar total queda
    acotado por O((m + n) * (1 + min(m, n))) (equivalente a O(m * n) para
    entradas no vacías).
    """

    # Se define una función interna que trabaja con los índices actuales (i, j)
    # de ambas cadenas. De este modo, no se crean copias de las cadenas de entrada
    # en cada paso recursivo.
    def _resolver(i: int, j: int) -> str:
        # Caso base: cuando alguno de los dos prefijos queda vacío (i == 0 o j == 0),
        # no existen más caracteres por comparar y se devuelve la cadena vacía.
        if i == 0 or j == 0:
            return ""

        # Si los caracteres actuales de ambas cadenas son iguales, dicho carácter
        # forma parte de la subsecuencia común y se añade al resultado de avanzar
        # simultáneamente en ambas cadenas.
        if cadena_a[i - 1] == cadena_b[j - 1]:
            return _resolver(i - 1, j - 1) + cadena_a[i - 1]

        # Si los caracteres no coinciden, se prueban las dos opciones posibles
        # (descartar el carácter actual de la primera cadena o descartar el de la
        # segunda) y se selecciona la subsecuencia que tenga mayor longitud.
        subsecuencia_izq = _resolver(i - 1, j)
        subsecuencia_der = _resolver(i, j - 1)

        if len(subsecuencia_izq) >= len(subsecuencia_der):
            return subsecuencia_izq
        return subsecuencia_der

    return _resolver(len(cadena_a), len(cadena_b))


def _calcular_fila_forward(
    cadena_a: str, a_ini: int, a_fin: int, cadena_b: str, b_ini: int, b_fin: int
) -> list:
    """
    Función auxiliar para el algoritmo de Hirschberg (recorrido hacia adelante).

    Calcula la última fila de longitudes de la subsecuencia común entre los
    segmentos cadena_a[a_ini:a_fin] y cadena_b[b_ini:b_fin] empleando índices
    directos sin copiar ni cortar subcadenas. Utiliza únicamente dos filas de
    tamaño (b_fin - b_ini + 1) que se actualizan en cada iteración.
    """
    n = b_fin - b_ini
    fila_anterior = [0] * (n + 1)
    fila_actual = [0] * (n + 1)

    for i in range(a_ini, a_fin):
        caracter_a = cadena_a[i]
        fila_actual[0] = 0
        for j in range(1, n + 1):
            if caracter_a == cadena_b[b_ini + j - 1]:
                fila_actual[j] = fila_anterior[j - 1] + 1
            else:
                arriba = fila_anterior[j]
                izquierda = fila_actual[j - 1]
                fila_actual[j] = arriba if arriba >= izquierda else izquierda
        fila_anterior, fila_actual = fila_actual, fila_anterior

    return fila_anterior


def _calcular_fila_backward(
    cadena_a: str, a_ini: int, a_fin: int, cadena_b: str, b_ini: int, b_fin: int
) -> list:
    """
    Función auxiliar para el algoritmo de Hirschberg (recorrido hacia atrás).

    Calcula la fila de longitudes recorriendo los segmentos cadena_a[a_ini:a_fin]
    y cadena_b[b_ini:b_fin] en sentido inverso mediante índices decrecientes.
    Así pues, se evita invertir cadenas en memoria con [::-1] y se mantiene un
    uso de memoria proporcional únicamente a la longitud del segmento de B.
    """
    n = b_fin - b_ini
    fila_anterior = [0] * (n + 1)
    fila_actual = [0] * (n + 1)

    for i in range(a_fin - 1, a_ini - 1, -1):
        caracter_a = cadena_a[i]
        fila_actual[0] = 0
        for j in range(1, n + 1):
            if caracter_a == cadena_b[b_fin - j]:
                fila_actual[j] = fila_anterior[j - 1] + 1
            else:
                arriba = fila_anterior[j]
                izquierda = fila_actual[j - 1]
                fila_actual[j] = arriba if arriba >= izquierda else izquierda
        fila_anterior, fila_actual = fila_actual, fila_anterior

    return fila_anterior


def lcs_hirschberg(cadena_a: str, cadena_b: str) -> str:
    """
    Versión B - Estrategia divide y conquista de Hirschberg.

    Combina la división recursiva del problema con el cálculo de longitudes en
    espacio lineal. Para asegurar que los vectores auxiliares utilicen siempre
    el tamaño de la cadena más corta O(min(m, n)), al inicio se orientan las
    cadenas de modo que la segunda cadena sea siempre la de menor o igual
    longitud. Además, los vectores intermedios se eliminan antes de realizar las
    llamadas recursivas para que no se acumulen en la pila de ejecución,
    garantizando una complejidad temporal O(m * n) y una complejidad espacial
    auxiliar O(min(m, n) + log(max(m, n))).
    """
    if len(cadena_a) < len(cadena_b):
        cadena_a, cadena_b = cadena_b, cadena_a

    resultado = []

    # Función recursiva interna que opera exclusivamente mediante índices de
    # inicio y fin (a_ini, a_fin, b_ini, b_fin) sobre las dos cadenas originales,
    # evitando la creación de subcadenas intermedias en cada división.
    def _hirschberg_indices(a_ini: int, a_fin: int, b_ini: int, b_fin: int) -> None:
        m = a_fin - a_ini
        n = b_fin - b_ini

        # Casos base: si alguno de los segmentos está vacío, no se añade ningún
        # carácter. Si el segmento de la primera cadena tiene longitud 1, se busca
        # directamente ese carácter dentro del segmento activo de la segunda cadena.
        if m == 0 or n == 0:
            return
        if m == 1:
            objetivo = cadena_a[a_ini]
            for j in range(b_ini, b_fin):
                if cadena_b[j] == objetivo:
                    resultado.append(objetivo)
                    break
            return

        # Fase 1 (Dividir): se calcula el índice central del segmento de la
        # primera cadena y se obtienen los vectores de longitudes hacia adelante
        # y hacia atrás utilizando espacio O(n).
        a_mitad = a_ini + (m // 2)
        fila_adelante = _calcular_fila_forward(cadena_a, a_ini, a_mitad, cadena_b, b_ini, b_fin)
        fila_atras = _calcular_fila_backward(cadena_a, a_mitad, a_fin, cadena_b, b_ini, b_fin)

        # Fase 2 (Buscar punto de corte): se determina la posición mejor_k que
        # maximiza la suma de las longitudes de ambos recorridos. Una vez hallado
        # el corte, se liberan explícitamente las dos listas antes de descender
        # en la recursión para no retener memoria en la pila de llamadas.
        mejor_k = 0
        max_suma = -1
        for k in range(n + 1):
            suma = fila_adelante[k] + fila_atras[n - k]
            if suma > max_suma:
                max_suma = suma
                mejor_k = k

        b_corte = b_ini + mejor_k
        del fila_adelante
        del fila_atras

        # Fase 3 (Conquistar y combinar): se resuelven secuencialmente los dos
        # subproblemas izquierdo y derecho, añadiendo los caracteres de la LCS
        # en orden sobre la lista común de resultados.
        _hirschberg_indices(a_ini, a_mitad, b_ini, b_corte)
        _hirschberg_indices(a_mitad, a_fin, b_corte, b_fin)

    _hirschberg_indices(0, len(cadena_a), 0, len(cadena_b))
    return "".join(resultado)


def lcs_programacion_dinamica(cadena_a: str, cadena_b: str) -> str:
    """
    Versión C - Programación dinámica tabular.

    Resuelve el problema construyendo una tabla bidimensional completa de
    dimensiones (m + 1) x (n + 1) donde se almacenan las longitudes óptimas de
    todos los prefijos. Posteriormente, reconstruye la subsecuencia común más
    larga recorriendo la matriz desde la esquina inferior derecha hasta que
    alguno de los dos índices llega a cero. Su complejidad temporal y espacial
    para entradas no vacías es O(m * n).
    """
    m = len(cadena_a)
    n = len(cadena_b)

    # Fase 1 (Construcción de la matriz): se inicializa la tabla con ceros para
    # cubrir los casos base (fila 0 y columna 0) y se rellena fila por fila
    # comparando los caracteres de ambas cadenas.
    tabla = [[0] * (n + 1) for _ in range(m + 1)]

    for i in range(1, m + 1):
        caracter_a = cadena_a[i - 1]
        fila_actual = tabla[i]
        fila_anterior = tabla[i - 1]
        for j in range(1, n + 1):
            if caracter_a == cadena_b[j - 1]:
                fila_actual[j] = fila_anterior[j - 1] + 1
            else:
                arriba = fila_anterior[j]
                izquierda = fila_actual[j - 1]
                fila_actual[j] = arriba if arriba >= izquierda else izquierda

    # Fase 2 (Reconstrucción de la solución): se parte de la celda tabla[m][n] y
    # se retrocede mientras ambos índices sean mayores que cero (i > 0 y j > 0).
    # Cada vez que los caracteres cadena_a[i-1] y cadena_b[j-1] coinciden, se
    # guarda dicho carácter y se avanza en diagonal.
    i, j = m, n
    caracteres_lcs = []

    while i > 0 and j > 0:
        if cadena_a[i - 1] == cadena_b[j - 1]:
            caracteres_lcs.append(cadena_a[i - 1])
            i -= 1
            j -= 1
        elif tabla[i - 1][j] >= tabla[i][j - 1]:
            i -= 1
        else:
            j -= 1

    caracteres_lcs.reverse()
    return "".join(caracteres_lcs)
