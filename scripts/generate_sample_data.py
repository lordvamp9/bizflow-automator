from __future__ import annotations

import os
import random
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parent.parent
FACTURAS_DIR = ROOT / "examples" / "facturas"
VENTAS_FILE = ROOT / "examples" / "ventas.xlsx"


FACTURAS = [
    {"num": "F-2024-001", "fecha": "01/06/2024", "cliente": "Empresa ABC Ltda.", "rut": "76.123.456-7", "total": "1250000"},
    {"num": "F-2024-002", "fecha": "15/06/2024", "cliente": "Comercial XYZ S.A.", "rut": "77.654.321-K", "total": "890500"},
    {"num": "F-2024-003", "fecha": "28/06/2024", "cliente": "Servicios DEF SpA",  "rut": "76.999.888-3", "total": "2100000"},
    {"num": "F-2024-004", "fecha": "05/07/2024", "cliente": "Distribuidora GHI", "rut": "78.111.222-4", "total": "560000"},
    {"num": "F-2024-005", "fecha": "12/07/2024", "cliente": "Constructora JKL",  "rut": "76.555.777-9", "total": "3400000"},
]


def generate_pdfs() -> None:
    FACTURAS_DIR.mkdir(parents=True, exist_ok=True)
    for f in FACTURAS:
        pdf_path = FACTURAS_DIR / f"factura_{f['num'].split('-')[-1]}.pdf"
        c = canvas.Canvas(str(pdf_path), pagesize=letter)

        c.setFont("Helvetica-Bold", 18)
        c.drawString(72, 760, "FACTURA ELECTRONICA")
        c.setFont("Helvetica", 9)
        c.drawString(72, 745, "BizFlow Demo S.A.  ·  Av. Demo 1234, Santiago")

        c.setStrokeColorRGB(0.6, 0.6, 0.6)
        c.line(72, 738, 540, 738)

        c.setFont("Helvetica-Bold", 11)
        c.drawString(72, 715, f"Factura N°: {f['num']}")
        c.drawString(72, 698, f"Fecha: {f['fecha']}")
        c.setFont("Helvetica", 11)
        c.drawString(72, 681, f"Cliente: {f['cliente']}")
        c.drawString(72, 664, f"RUT: {f['rut']}")

        c.setFont("Helvetica-Bold", 10)
        c.drawString(72, 620, "Descripcion")
        c.drawString(330, 620, "Cantidad")
        c.drawString(410, 620, "Precio Unit.")
        c.drawString(495, 620, "Total")
        c.line(72, 614, 540, 614)

        c.setFont("Helvetica", 10)
        c.drawString(72, 595, "Servicios profesionales")
        c.drawString(345, 595, "1")
        c.drawString(420, 595, f"${f['total']}")
        c.drawString(495, 595, f"${f['total']}")

        c.line(72, 555, 540, 555)
        c.setFont("Helvetica-Bold", 13)
        c.drawString(395, 535, f"Total: ${f['total']}")

        c.setFont("Helvetica", 8)
        c.setFillColorRGB(0.45, 0.45, 0.45)
        c.drawString(72, 60, "Documento generado por BizFlow para fines de demostracion.")
        c.save()
        print(f"  PDF generado: {pdf_path.name}")


def generate_excel() -> None:
    VENTAS_FILE.parent.mkdir(parents=True, exist_ok=True)
    random.seed(42)

    ciudades = ["Santiago", "Valparaiso", "Concepcion", "La Serena", "Antofagasta", "Temuco", "santiago", "  Santiago  "]
    clientes = ["Juan Perez", "Maria Lopez", "Pedro Soto", "Ana Diaz", "Carlos Rojas",
                "Sofia Munoz", "Luis Castro", "Camila Herrera", "Diego Vargas", "Paula Ramirez"]

    rows = []
    base_date = datetime(2024, 1, 1)
    for i in range(1, 26):
        rows.append({
            "id_venta": f"V-{i:04d}",
            "nombre_cliente": random.choice(clientes) + ("  " if i % 4 == 0 else ""),
            "ciudad": random.choice(ciudades),
            "monto_total": random.choice([random.randint(50_000, 5_000_000), None]) if i % 7 == 0 else random.randint(50_000, 5_000_000),
            "cantidad": random.randint(1, 20),
            "fecha_venta": (base_date + timedelta(days=random.randint(0, 180))).strftime("%Y-%m-%d"),
        })

    rows.append(rows[2].copy())
    rows.append(rows[5].copy())

    df = pd.DataFrame(rows)
    df.to_excel(str(VENTAS_FILE), index=False)
    print(f"  Excel generado: {VENTAS_FILE.name}  ({len(df)} filas)")


def main() -> None:
    print("Generando datos de ejemplo para BizFlow...\n")
    generate_pdfs()
    print()
    generate_excel()
    print("\nListo. Ahora puedes ejecutar:")
    print("  bizflow run factura-processor")
    print("  bizflow run reporte-ventas")


if __name__ == "__main__":
    main()
