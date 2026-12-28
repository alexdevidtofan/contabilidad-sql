"""Dibuja docs/resumen.png a partir de las consultas 04 y 07. Necesita matplotlib."""
import sqlite3
from pathlib import Path

import matplotlib.pyplot as plt

CARPETA = Path(__file__).parent
MESES = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]


def consulta(nombre):
    return con.execute((CARPETA / "consultas" / nombre).read_text(encoding="utf-8")).fetchall()


con = sqlite3.connect(CARPETA / "contabilidad.db")
por_mes = consulta("04_por_mes.sql")
banco = consulta("07_saldo_banco.sql")
con.close()

plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False})
fig, (izq, der) = plt.subplots(1, 2, figsize=(12, 4.6))

x = range(12)
izq.bar([i - 0.2 for i in x], [f[1] / 1000 for f in por_mes], 0.38, color="#1f4e79", label="Ingresos")
izq.bar([i + 0.2 for i in x], [f[2] / 1000 for f in por_mes], 0.38, color="#9cc3e6", label="Gastos")
izq.set_title("Ingresos y gastos por mes", loc="left", pad=28)
izq.legend(frameon=False, ncols=2, loc="lower left", bbox_to_anchor=(-0.02, 0.99))

der.plot(x, [f[3] / 1000 for f in banco], color="#1f4e79", linewidth=2.5, marker="o", markersize=5)
der.set_title("Saldo en el banco a fin de mes", loc="left", pad=28)
der.set_ylim(0, 45)

for eje in (izq, der):
    eje.set_xticks(list(x), MESES)
    eje.set_ylabel("Miles de euros")
    eje.grid(axis="y", color="#e3e7eb")
    eje.set_axisbelow(True)
    eje.tick_params(length=0)

fig.tight_layout(w_pad=3)
(CARPETA / "docs").mkdir(exist_ok=True)
fig.savefig(CARPETA / "docs" / "resumen.png", dpi=150)
