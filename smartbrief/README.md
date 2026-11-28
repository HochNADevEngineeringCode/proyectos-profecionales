# SmartBrief — Claridad en segundos

Aplicación web minimalista enfocada en **UX/UI y Estructura de Datos** que transforma notas desordenadas, minutas o correos largos en un resumen ejecutivo claro, clasificación por prioridad y un checklist interactivo de tareas accionables.

![Vista previa de SmartBrief](./preview.png)

---

### 🔗 Enlaces en Vivo

* **Demo Interactivo (GitHub Pages):** [Probar SmartBrief](https://hochnadevengineeringcode.github.io/smartbrief/static/)
* **Backend API + SQL (Render):** *(Opcional: pega aquí tu enlace `https://...onrender.com` cuando lo actives)*

---

### ✨ Funcionalidades Principales

* **Estructuración Inteligente:** Convierte texto libre en un esquema JSON estricto (`título`, `resumen`, `tareas`, `prioridad` y `fecha límite`).
* **Soporte Dual (IA + Fallback Local):** Compatible con la API de Gemini mediante variable de entorno (`GEMINI_API_KEY`) o procesamiento automático local sin dependencias externas.
* **Historial Persistente & Filtros:** Guarda los análisis en **SQLite** (modo servidor Python) o en **LocalStorage** (modo demo estático), con búsqueda en tiempo real, filtrado por prioridad y eliminación individual.
* **Interfaz UX/UI Descansada:** Diseño oscuro editorial de bajo contraste, estados de carga (*skeleton loading*) y checklist interactivo con contador de progreso.

---

### 🛠️ Stack Tecnológico

* **Frontend:** HTML5, CSS3 (Grid, Flexbox, Custom Properties), JavaScript ES6+ (Fetch API).
* **Backend:** Python 3 (`http.server`, `urllib`, `json`).
* **Base de Datos:** SQLite3 con consultas parametrizadas e índices por prioridad.

---

### 🚀 Cómo ejecutarlo en local

1. Clona el repositorio:
   ```bash
   git clone [https://github.com/HochNADevEngineeringCode/smartbrief.git](https://github.com/HochNADevEngineeringCode/smartbrief.git)
   cd smartbrief