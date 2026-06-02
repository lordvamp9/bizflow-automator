# BizFlow

[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Status](https://img.shields.io/badge/status-stable-brightgreen)]()

> Automatiza procesos de negocio con Python: PDFs, Excel, reportes y emails — sin código.

![Demo](assets/demo.gif)

BizFlow es una herramienta para empresas y freelancers que automatiza tareas manuales repetitivas: leer facturas en PDF, limpiar Excels, generar reportes HTML profesionales y enviar emails programados. Todo se configura desde archivos YAML, sin tocar código.

---

## Capacidades

| Módulo | Función |
|---|---|
| **PDF Extraction** | Extrae tablas y campos de PDFs (facturas, recibos, contratos) usando regex configurable |
| **Excel Transform** | Filtra, ordena, deduplica, renombra columnas y aplica transformaciones a Excels |
| **HTML Reports** | Genera reportes interactivos con resúmenes, gráficos SVG y exportación CSV |
| **Email Automation** | Envía emails HTML con adjuntos vía SMTP, con templates reutilizables |
| **Dashboard Web** | Interfaz local para disparar flows y monitorear ejecuciones en tiempo real |
| **Scheduler** | Programa flows con expresiones cron (APScheduler) |

---

## Quick Start

### Opción 1 — Ejecutable Windows (.exe)

1. Descarga `BizFlow.exe` desde la sección [Releases](../../releases).
2. Haz doble clic. Se abrirá el dashboard en `http://127.0.0.1:8000`.
3. Tu carpeta de trabajo se crea automáticamente en `~/BizFlow/`.

### Opción 2 — Instalación desde código

```bash
git clone https://github.com/lordvamp9/bizflow-automator.git
cd bizflow-automator

python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # Linux/Mac

pip install -e .

python scripts/generate_sample_data.py
bizflow run factura-processor
bizflow web
```

### Comandos disponibles

```bash
bizflow run <flow-name>     # Ejecuta un flow YAML
bizflow list                # Lista todos los flows disponibles
bizflow status              # Muestra historial de ejecuciones
bizflow web                 # Abre el dashboard web (localhost:8000)
bizflow version             # Muestra la versión instalada
```

---

## Cómo funciona

Cada proceso de negocio se define en un archivo YAML compuesto por pasos. Cada paso tiene un `type` (pdf_extract, excel_transform, report, email) y un `config` propio.

Ejemplo mínimo:

```yaml
name: facturas-mensual
description: Procesa facturas y envía reporte

steps:
  - name: Extraer datos
    type: pdf_extract
    config:
      input_dir: ./facturas
      output_file: ./output/datos.xlsx
      extract_mode: fields
      fields:
        numero: "Factura N°[:\\s]+([A-Z0-9\\-]+)"
        total: "Total[:\\s]+\\$?([\\d\\.]+)"

  - name: Generar reporte
    type: report
    config:
      input_file: ./output/datos.xlsx
      output_file: ./output/reporte.html
      title: Facturas del mes
      summary_columns: [total]
```

Ejecútalo con:

```bash
bizflow run facturas-mensual
```

---

## Casos de uso

- **Contadores** — extraer datos de cientos de facturas PDF y consolidarlas en un Excel limpio.
- **Logística** — limpiar planillas Excel de envíos y generar reportes diarios automáticos.
- **Ventas** — agregar métricas por ciudad/vendedor desde el ERP y enviar resumen semanal por email.
- **RRHH** — procesar reportes de asistencia mensuales y notificar incidencias.

---

## Dashboard web

```bash
bizflow web
```

Abre `http://127.0.0.1:8000` en tu navegador. Desde el dashboard puedes:

- Ver métricas en tiempo real (total de ejecuciones, éxitos, fallos, archivos procesados).
- Disparar cualquier flow con un clic.
- Consultar el historial completo con filtros por estado.
- La tabla se refresca automáticamente cada 5 segundos.

---

## Variables de entorno

Crea un `.env` desde `.env.example`:

```
EMAIL_USER=tu@gmail.com
EMAIL_PASSWORD=tu_app_password
BIZFLOW_FLOWS_DIR=./examples/flows
```

Para Gmail, usa una [app password](https://myaccount.google.com/apppasswords).

---

## Empaquetar como .exe

```bash
pip install pyinstaller reportlab
python scripts/build_exe.py
```

El ejecutable autónomo queda en `dist/BizFlow.exe`. Incluye Python, todas las dependencias, templates y flows de ejemplo. No requiere instalación.

---

## Estructura del proyecto

```
bizflow-automator/
├── bizflow/
│   ├── cli.py             Entry point CLI con Typer
│   ├── api.py             FastAPI con endpoints REST
│   ├── engine.py          Orquestador de flows
│   ├── database.py        SQLite con SQLModel
│   ├── scheduler.py       APScheduler para cron
│   ├── tui.py             Componentes Rich
│   └── processors/        PDF, Excel, reportes, emails
├── templates/             Jinja2 (dashboard, reporte, email)
├── examples/
│   ├── facturas/          PDFs de ejemplo
│   ├── ventas.xlsx        Excel de ejemplo
│   └── flows/             YAMLs de ejemplo
├── scripts/               Generación de samples y build .exe
└── pyproject.toml
```

---

## Licencia

MIT
