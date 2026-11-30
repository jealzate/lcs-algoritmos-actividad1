"""
Módulo: pruebas.py
Actividad 1: Diseño, análisis y comparación de algoritmos (Problema LCS)

Contiene las funciones de verificación funcional para comprobar que las tres
versiones del algoritmo LCS (recursiva directa, Hirschberg y programación
dinámica tabular) devuelven subsecuencias comunes válidas y de longitud óptima
en casos generales, casos límite, cadenas desiguales, casos con múltiples
soluciones óptimas y en el problema de comparación de secuencias de ADN resuelto
en el Entrenamiento 3 del Tema 3 (páginas 23 y 24 de los apuntes de la
asignatura), que se ha tomado como referencia para validar los algoritmos frente
a una solución oficial conocida.
"""

from lcs_algoritmos import (
    lcs_hirschberg,
    lcs_programacion_dinamica,
    lcs_recursivo,
)


def es_subsecuencia(subsecuencia: str, cadena_original: str) -> bool:
    """
    Comprueba que todos los caracteres de `subsecuencia` aparecen dentro de
    `cadena_original` respetando el orden relativo de izquierda a derecha.
    """
    iterador = iter(cadena_original)
    return all(caracter in iterador for caracter in subsecuencia)


def verificar_algoritmos() -> None:
    """
    Ejecuta una batería de 13 pruebas funcionales: 11 casos sobre las tres
    implementaciones de LCS (cadenas vacías, caracteres únicos, cadenas sin
    símbolos comunes, cadenas idénticas, longitudes desiguales, entradas con
    varias subsecuencias óptimas posibles y caso general sobre "ALZTE") y 2
    pruebas adicionales con cadenas de 29 y 28 caracteres para validar las
    Versiones B y C tanto sobre "ALZTE" como sobre el ejemplo de secuencias de
    ADN resuelto en el Entrenamiento 3 del Tema 3 (páginas 23 y 24 de los
    apuntes).
    """
    print("=" * 82)
    print("1. VERIFICACIÓN FUNCIONAL DE LOS TRES ALGORITMOS LCS")
    print("=" * 82)

    # Se define una lista de casos de prueba con su descripción, las dos cadenas
    # de entrada (A y B) y la longitud exacta que debe tener la LCS óptima.
    casos_prueba = [
        ("Cadenas vacías", "", "", 0),
        ("Primera cadena vacía", "", "ALZTE", 0),
        ("Segunda cadena vacía", "ALZTE", "", 0),
        ("Un solo carácter igual", "A", "A", 1),
        ("Un solo carácter distinto", "A", "Z", 0),
        ("Sin caracteres comunes", "AAATTT", "LLLZZZ", 0),
        ("Cadenas idénticas", "ALZTEALZTE", "ALZTEALZTE", 10),
        ("Longitudes muy desiguales (2 y 11)", "AZ", "TTTAAALLLZZ", 2),
        ("Longitudes desiguales invertidas (11 y 2)", "TTTAAALLLZZ", "AZ", 2),
        ("Múltiples soluciones óptimas ('AL' o 'AZ')", "ALZ", "AZL", 2),
        ("Caso general sobre alfabeto ALZTE", "ALZTEALZ", "ZTEALZTA", 6),
    ]

    for descripcion, cad_a, cad_b, long_esperada in casos_prueba:
        res_a = lcs_recursivo(cad_a, cad_b)
        res_b = lcs_hirschberg(cad_a, cad_b)
        res_c = lcs_programacion_dinamica(cad_a, cad_b)

        for nombre, res in [
            ("Versión A (Recursiva)", res_a),
            ("Versión B (Hirschberg)", res_b),
            ("Versión C (PD Tabular)", res_c),
        ]:
            assert len(res) == long_esperada, (
                f"Fallo en '{descripcion}' con {nombre}: longitud obtenida {len(res)}, "
                f"esperada {long_esperada}"
            )
            assert es_subsecuencia(res, cad_a) and es_subsecuencia(res, cad_b), (
                f"Fallo en '{descripcion}' con {nombre}: '{res}' no es subsecuencia válida"
            )

        print(f" [OK] {descripcion:<44} -> LCS = '{res_c}' (longitud {len(res_c)})")

    # Pruebas adicionales en cadenas de mayor longitud (29 y 28 caracteres) para
    # validar que la versión B (Hirschberg) y la versión C (Programación dinámica
    # tabular) obtienen el mismo resultado óptimo en dos escenarios:
    #   1) Una pareja de cadenas sobre el alfabeto propio del proyecto ("ALZTE").
    #   2) El problema de comparación de dos secuencias de ADN resuelto en el
    #      Entrenamiento 3 del Tema 3 (páginas 23 y 24 de los apuntes de la
    #      asignatura), donde para las cadenas S1="ACCGGTCGAGTGCGCGGAAGCCGGCCGAA"
    #      y S2="GTCGTTCGGAATGCCGTTGCTCTGTAAA" la solución oficial de referencia
    #      es la subsecuencia S3="GTCGTCGGAAGCCGGCCGAA" de longitud 20.
    casos_largos = [
        (
            "Validación B y C sobre ALZTE (29 y 28)",
            "ALZTEALZTTEZZLAEETLZAALZTEAAA",
            "ZTEALZTTLAEEZALZTEAAALZTEZZZ",
            21,
        ),
        (
            "Ejemplo Tema 3, págs. 23-24 (29 y 28)",
            "ACCGGTCGAGTGCGCGGAAGCCGGCCGAA",
            "GTCGTTCGGAATGCCGTTGCTCTGTAAA",
            20,
        ),
    ]

    for descripcion, cad_larga_a, cad_larga_b, long_esperada in casos_largos:
        lcs_b = lcs_hirschberg(cad_larga_a, cad_larga_b)
        lcs_c = lcs_programacion_dinamica(cad_larga_a, cad_larga_b)

        assert len(lcs_b) == len(lcs_c) == long_esperada, (
            f"Discrepancia en '{descripcion}': len(B)={len(lcs_b)}, len(C)={len(lcs_c)}, "
            f"esperada={long_esperada}"
        )
        assert es_subsecuencia(lcs_b, cad_larga_a) and es_subsecuencia(lcs_b, cad_larga_b)
        assert es_subsecuencia(lcs_c, cad_larga_a) and es_subsecuencia(lcs_c, cad_larga_b)

        print(
            f" [OK] {descripcion:<44} -> "
            f"LCS = '{lcs_c}' (longitud {len(lcs_c)})"
        )
    print()
