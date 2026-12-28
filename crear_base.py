"""Crea contabilidad.db con un año de datos inventados (2025)."""
import random
import sqlite3
from datetime import date, timedelta
from pathlib import Path

CARPETA = Path(__file__).parent
FIN = date(2025, 12, 31)
IVA = 21

CUENTAS = [
    ("100", "Capital social", "patrimonio"),
    ("217", "Equipos para procesos de información", "activo"),
    ("2817", "Amortización acumulada de equipos", "activo"),
    ("400", "Proveedores", "pasivo"),
    ("430", "Clientes", "activo"),
    ("472", "IVA soportado", "activo"),
    ("4750", "Hacienda, acreedora por IVA", "pasivo"),
    ("4751", "Hacienda, acreedora por retenciones", "pasivo"),
    ("476", "Seguridad Social, acreedora", "pasivo"),
    ("477", "IVA repercutido", "pasivo"),
    ("572", "Bancos", "activo"),
    ("600", "Compras de mercaderías", "gasto"),
    ("621", "Alquiler", "gasto"),
    ("628", "Suministros", "gasto"),
    ("640", "Sueldos y salarios", "gasto"),
    ("642", "Seguridad Social a cargo de la empresa", "gasto"),
    ("681", "Amortización del inmovilizado", "gasto"),
    ("700", "Ventas de mercaderías", "ingreso"),
]
CLIENTES = ["Cliente Alfa", "Cliente Beta", "Cliente Gamma", "Cliente Delta", "Cliente Épsilon", "Cliente Zeta"]
PROVEEDORES = ["Proveedor Norte", "Proveedor Sur", "Proveedor Este"]


def euros(cantidad):
    return round(cantidad * 100)


def asiento(con, fecha, concepto, lineas, factura=None):
    """lineas: lista de (cuenta, debe, haber) en céntimos."""
    if fecha > FIN:
        return  # se cobrará o pagará el año siguiente
    if sum(l[1] for l in lineas) != sum(l[2] for l in lineas):
        raise ValueError(f"El asiento no cuadra: {concepto}")
    id_asiento = con.execute(
        "INSERT INTO asientos (fecha, concepto, factura_id) VALUES (?, ?, ?)",
        (fecha.isoformat(), concepto, factura)).lastrowid
    con.executemany("INSERT INTO apuntes (asiento_id, cuenta, debe, haber) VALUES (?, ?, ?, ?)",
                    [(id_asiento, *l) for l in lineas])


def factura(con, numero, tercero, fecha, base, es_venta, retraso):
    iva = round(base * IVA / 100)
    total = base + iva
    vence = fecha + timedelta(days=30)
    id_factura = con.execute(
        "INSERT INTO facturas (numero, tercero_id, fecha, vencimiento, base, iva) VALUES (?, ?, ?, ?, ?, ?)",
        (numero, tercero, fecha.isoformat(), vence.isoformat(), base, iva)).lastrowid
    pago = vence + timedelta(days=retraso)
    if es_venta:
        asiento(con, fecha, f"Venta {numero}", [("430", total, 0), ("700", 0, base), ("477", 0, iva)], id_factura)
        asiento(con, pago, f"Cobro {numero}", [("572", total, 0), ("430", 0, total)], id_factura)
    else:
        asiento(con, fecha, f"Compra {numero}", [("600", base, 0), ("472", iva, 0), ("400", 0, total)], id_factura)
        asiento(con, pago, f"Pago {numero}", [("400", total, 0), ("572", 0, total)], id_factura)


def gasto_con_iva(con, fecha, concepto, cuenta, base):
    iva = round(base * IVA / 100)
    asiento(con, fecha, concepto, [(cuenta, base, 0), ("472", iva, 0), ("572", 0, base + iva)])


def liquidar_iva(con, trimestre):
    """Compara el IVA cobrado y el pagado en el trimestre y salda la diferencia."""
    fin = date(2025, trimestre * 3 + 1, 1) - timedelta(days=1) if trimestre < 4 else FIN
    inicio = date(2025, trimestre * 3 - 2, 1)

    def total(cuenta, columna):
        return con.execute(
            f"SELECT COALESCE(SUM({columna}), 0) FROM apuntes JOIN asientos ON asientos.id = asiento_id "
            "WHERE cuenta = ? AND fecha BETWEEN ? AND ?", (cuenta, inicio.isoformat(), fin.isoformat())).fetchone()[0]

    repercutido, soportado = total("477", "haber"), total("472", "debe")
    a_pagar = repercutido - soportado
    if a_pagar <= 0:
        raise ValueError(f"El trimestre {trimestre} sale a compensar y este modelo no lo contempla")
    asiento(con, fin, f"Liquidación IVA T{trimestre}", [("477", repercutido, 0), ("472", 0, soportado), ("4750", 0, a_pagar)])
    if trimestre < 4:
        asiento(con, fin + timedelta(days=20), f"Pago IVA T{trimestre}", [("4750", a_pagar, 0), ("572", 0, a_pagar)])


def generar(con):
    azar = random.Random(2025)
    con.executemany("INSERT INTO cuentas VALUES (?, ?, ?)", CUENTAS)
    con.executemany("INSERT INTO terceros (nombre, tipo) VALUES (?, ?)",
                    [(n, "cliente") for n in CLIENTES] + [(n, "proveedor") for n in PROVEEDORES])

    asiento(con, date(2025, 1, 1), "Aportación de capital", [("572", euros(30000), 0), ("100", 0, euros(30000))])
    gasto_con_iva(con, date(2025, 1, 2), "Compra de equipos informáticos", "217", euros(4800))

    ventas = compras = 0
    for mes in range(1, 13):
        for dia in sorted(azar.sample(range(1, 29), 8)):
            ventas += 1
            cliente = azar.randint(1, len(CLIENTES))
            # Cliente Delta (4) paga siempre tarde
            retraso = azar.randint(45, 90) if cliente == 4 else azar.choice([0, 0, 0, 5, 15])
            factura(con, f"V-{ventas:03}", cliente, date(2025, mes, dia), euros(azar.randint(500, 1700)), True, retraso)
        for dia in sorted(azar.sample(range(1, 29), 3)):
            compras += 1
            proveedor = len(CLIENTES) + azar.randint(1, len(PROVEEDORES))
            factura(con, f"C-{compras:03}", proveedor, date(2025, mes, dia), euros(azar.randint(700, 1500)), False, 0)

        gasto_con_iva(con, date(2025, mes, 5), "Alquiler", "621", euros(900))
        gasto_con_iva(con, date(2025, mes, 20), "Luz e internet", "628", euros(azar.randint(110, 190)))
        # Nómina: 1.800 € brutos, con retenciones y cotizaciones aproximadas
        asiento(con, date(2025, mes, 28), "Nómina", [
            ("640", euros(1800), 0), ("642", euros(570), 0),
            ("476", 0, euros(687)), ("4751", 0, euros(216)), ("572", 0, euros(1467))])
        asiento(con, date(2025, mes, 28) + timedelta(days=30), "Pago Seguridad Social",
                [("476", euros(687), 0), ("572", 0, euros(687))])
        asiento(con, date(2025, mes, 28), "Amortización de equipos", [("681", euros(100), 0), ("2817", 0, euros(100))])

    for trimestre in range(1, 5):
        liquidar_iva(con, trimestre)
        if trimestre < 4:
            asiento(con, date(2025, trimestre * 3 + 1, 20), f"Pago retenciones T{trimestre}",
                    [("4751", euros(648), 0), ("572", 0, euros(648))])


if __name__ == "__main__":
    ruta = CARPETA / "contabilidad.db"
    ruta.unlink(missing_ok=True)
    con = sqlite3.connect(ruta)
    con.execute("PRAGMA foreign_keys = ON")
    con.executescript((CARPETA / "esquema.sql").read_text(encoding="utf-8"))
    generar(con)
    con.commit()
    for tabla in ("cuentas", "terceros", "facturas", "asientos", "apuntes"):
        print(f"{tabla}: {con.execute(f'SELECT COUNT(*) FROM {tabla}').fetchone()[0]} filas")
    con.close()
