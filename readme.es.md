# 🏭 AI Factory Wizard

<p align="center">
  <img src="banner.svg" alt="AI Factory Wizard Banner" width="100%" />
</p>

[![en](https://img.shields.io/badge/lang-en-red.svg)](https://github.com/satrianivzla/ai-factory-wizard/blob/master/README.md)
[![es](https://img.shields.io/badge/lang-es-yellow.svg)](https://github.com/satrianivzla/ai-factory-wizard/blob/master/README.es.md)

Generador web tipo **Step Wizard** construido con **FastAPI** que crea líneas de ensamblaje de desarrollo asistido por IA (*Software Factories*) repetibles, auditables y agnósticas al editor.

Permite estandarizar el flujo de trabajo con agentes (**Brain + Spec Writer + Builder TDD + Revisores en Paralelo + Gatekeeper Determinista**) y exportar toda la configuración en un archivo `.zip` listo para descomprimir en cualquier proyecto, ya sea que utilices **VS Code** (Cline, Kilo Code, Roo Code, GitHub Copilot, CodeGPT) o editores independientes como **Google Antigravity**.

## ✨ Características Principales

* **Perfiles de Costo Preconfigurados (1 clic):**
  * **Opción A (Máxima Potencia - Pago):** Configura modelos comerciales de alto razonamiento (Claude Opus/Sonnet, GPT-4.1, Gemini Pro).
  * **Opción B (Costo Cero - Gratis + Local):** Combina la capa gratuita de **Google AI Studio (Gemini)** para planificación con modelos locales en **Ollama** (`Qwen 2.5 Coder`, `DeepSeek R1`) para programación y auditoría sin sesgos.
* **Tour Interactivo Guiado:** Incluye un recorrido práctico con un caso real (una tienda online) pensado para usuarios sin experiencia previa en programación.
* **Editor Visual de Catálogos y Multi-idioma (`i18n`):** Interfaz bilingüe (**Español / Inglés**) con modo **Oscuro / Claro** y editor integrado en la web para actualizar `models.json` y `targets.json` sin tocar código.
* **Control Determinista + Git Hooks (`Gatekeeper`):** Incluye `gatekeeper.py` y un instalador automático de *Git Hook* (`pre-commit`) que bloquea el *commit* si los agentes modifican rutas críticas (como `/migrations`, `/auth` o `.env`), exigiendo aprobación humana.

---

## 📂 Estructura del Proyecto

```text
ai-factory-wizard/
├── main.py                  # Backend FastAPI, API de registros y generador ZIP
├── requirements.txt         # Dependencias de Python
├── diagram.svg              # Diagrama vectorial de arquitectura
├── README.md                # Documentación del proyecto
├── registry/                # Catálogos editables desde la web o manualmente
│   ├── models.json          # Estaciones y perfiles (Opción A vs Opción B)
│   └── targets.json         # Mapeo de rutas por editor y extensión
├── static/
│   ├── style.css            # Estilos Dark / Light Mode sin dependencias externas
│   ├── i18n.js              # Diccionario de idiomas (ES / EN) y textos del Tour
│   └── wizard.js            # Lógica reactiva del Step Wizard
└── templates/
    └── index.html           # Interfaz web UX/UI
```

---

## 🚀 Instalación y Uso del Generador

### 1. Clonar e instalar dependencias
```bash
git clone https://github.com/ai-factory-wizard
cd ai-factory-wizard

python -m venv .venv
# En Windows (PowerShell):
.venv\Scripts\Activate.ps1
# En Linux / macOS:
source .venv/bin/activate

pip install -r requirements.txt
```

### 2. Iniciar el servidor web
```bash
uvicorn main:app --reload
```
Abre `http://127.0.0.1:8000` en tu navegador, configura tu proyecto (o pulsa **🎓 Tour Guiado** para ver un ejemplo) y descarga el archivo `.zip`.

---

## 🛠️ Cómo usar la fábrica paso a paso dentro de VS Code / Antigravity

Una vez descargado el archivo `ai-factory-tu-proyecto.zip`, sigue estos pasos en tu repositorio:

### Paso 1: Extraer e instalar el Gatekeeper
1. Descomprime el contenido del `.zip` directamente en la **carpeta raíz** de tu proyecto.
2. *(Opcional recomendado)* Abre una terminal en la raíz de tu proyecto y activa el bloqueo automático de seguridad antes de cada *commit*:
   ```bash
   python .ai/scripts/install_git_hook.py
   ```

### Paso 2: Ejecutar las estaciones en VS Code (Kilo Code / Cline / Roo Code)
Las extensiones leerán automáticamente `.kilocodemodes` / `.roomodes` y mostrarán tus estaciones en el selector de modos:
1. **Modo `1. Spec Writer (Arquitecto)`:** Escribe tu petición (ej. *"Crea el módulo de registro de usuarios"*). El agente leerá `.ai/brain/architecture.md` y generará el plan técnico en `.ai/specs/current-spec.md` sin tocar código.
2. **Revisión Rápida:** Lee `.ai/specs/current-spec.md` para confirmar que el plan coincide con lo que buscas.
3. **Modo `2. Builder (Programador TDD)`:** Dile *"Implementa la spec actual"*. El agente creará primero las pruebas unitarias, escribirá el código hasta que pasen y verificará las reglas del *Brain*.
4. **Modo `3. Revisor Auditor`:** Pídele *"Audita los cambios actuales"* para detectar vulnerabilidades o deuda técnica antes de cerrar.

### Paso 3: Ejecutar en Google Antigravity
Antigravity detecta automáticamente `.agent/rules/factory-rules.md` y `GEMINI.md` como contexto global del espacio de trabajo:
1. Abre el panel de agente en modo **Planning** y pídele: *"Lee `.ai/brain/architecture.md` y genera una spec en `.ai/specs/` para [tu tarea]"*.
2. Tras aprobar el plan generado en el artefacto, cambia a ejecución para que implemente siguiendo el flujo TDD definido en las reglas.

### Paso 4: Auditoría Determinista (`Gatekeeper`)
Cuando intentes hacer `git commit` (o ejecutando `python .ai/scripts/gatekeeper.py`), el script inspeccionará los archivos modificados:
* Si **no** toca rutas críticas, aprobará el cambio (`[SAFE]`).
* Si toca archivos sensibles (`/auth`, `/migrations`, `.env`), bloqueará el *commit* (`[ALERT] HUMAN APPROVAL REQUIRED`) para que revises el `git diff` manualmente.

---

## 🤝 Contribuciones (Añadir Idiomas o Modelos)

Este proyecto está diseñado para recibir contribuciones sin tocar el backend:
* **Nuevos Idiomas:** Añade una nueva clave de idioma (ej. `pt`, `fr`, `de`) dentro de `static/i18n.js`.
* **Nuevos Modelos o Editores:** Edita `registry/models.json` o `registry/targets.json` (o usa el botón **⚙️ Editar Modelos / Editores** en la interfaz web) y envía un *Pull Request*.

---

## License

Bajo Creative Commons Zero v1.0 Universal
