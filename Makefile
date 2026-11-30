# Makefile para preparar el entorno virtual y ejecutar la Actividad 1 con un único comando (`make`)
# Funciona en macOS y Linux.
# Selecciona automáticamente una versión estable de Python con soporte binario de Matplotlib (3.14 a 3.10)
# o utiliza python3 por defecto.

PYTHON := $(shell for cmd in python3.14 python3.13 python3.12 python3.11 python3.10 python3; do \
	command -v $$cmd >/dev/null 2>&1 && { echo $$cmd; break; }; \
done)
VENV_DIR := .venv
VENV_PYTHON := $(VENV_DIR)/bin/python

.PHONY: all run venv graphs clean

all: run

# Crea el entorno virtual .venv e instala matplotlib automáticamente si aún no está disponible
venv:
	@if [ ! -x "$(VENV_PYTHON)" ]; then \
		echo "-> Creando entorno virtual en $(VENV_DIR) con $(PYTHON)..."; \
		$(PYTHON) -m venv $(VENV_DIR) || true; \
	fi
	@if [ -x "$(VENV_PYTHON)" ] && ! $(VENV_PYTHON) -c "import matplotlib" >/dev/null 2>&1; then \
		echo "-> Instalando dependencias desde requirements.txt en $(VENV_DIR)..."; \
		$(VENV_PYTHON) -m pip install --upgrade pip >/dev/null 2>&1 || true; \
		$(VENV_PYTHON) -m pip install -r requirements.txt || true; \
	fi

# Ejecuta el proyecto completo (si .venv está disponible lo usa; si no, usa python3 del sistema)
run: venv
	@if [ -x "$(VENV_PYTHON)" ]; then \
		$(VENV_PYTHON) main.py; \
	else \
		$(PYTHON) main.py; \
	fi

# Regenera únicamente las gráficas PNG a partir del JSON existente sin repetir los experimentos
graphs: venv
	@if [ -x "$(VENV_PYTHON)" ]; then \
		$(VENV_PYTHON) graficas_util.py; \
	else \
		$(PYTHON) graficas_util.py; \
	fi

clean:
	rm -rf __pycache__ $(VENV_DIR)
