"""Ejecuta una consulta y muestra el resultado: python consultar.py consultas/01_cuadre.sql"""
import sqlite3
import sys
from pathlib import Path

base = Path(__file__).parent / "contabilidad.db"
if not base.exists():
    sys.exit("Primero crea la base de datos: python crear_base.py")

con = sqlite3.connect(base)
cursor = con.execute(Path(sys.argv[1]).read_text(encoding="utf-8"))
filas = [[c[0] for c in cursor.description]] + [["" if v is None else str(v) for v in f] for f in cursor]
anchos = [max(len(f[i]) for f in filas) for i in range(len(filas[0]))]
for fila in filas:
    print("  ".join(v.ljust(a) for v, a in zip(fila, anchos)))
con.close()
