# Contabilidad con SQL

Base de datos contable de una pequeña empresa y siete consultas SQL que responden a preguntas reales de negocio.

> Proyecto personal. La empresa, los clientes y todos los importes son inventados.

![Ingresos y gastos por mes, y saldo en el banco a fin de mes](docs/resumen.png)

## Qué problema resuelve

Un programa de contabilidad guarda miles de líneas de debe y haber, pero quien dirige la empresa necesita respuestas: si gana dinero, quién le debe y cuánto queda en el banco. Este proyecto saca esas respuestas directamente de los asientos.

## Resultados

| Pregunta | Respuesta | Consulta |
|---|---|---|
| ¿Cuadra la contabilidad? | Sí, la diferencia entre debe y haber es 0 € | [01](consultas/01_cuadre.sql) |
| ¿Ha ganado dinero? | Sí, 21.890 € en el año | [02](consultas/02_resultado.sql) |
| ¿En qué se gasta más? | En compras (39.258 €) y sueldos (21.600 €) | [03](consultas/03_por_cuenta.sql) |
| ¿Cómo van los meses? | Solo enero tiene pérdidas, de 174 € | [04](consultas/04_por_mes.sql) |
| ¿Quién paga tarde? | Cliente Delta: 5.927,79 € vencidos y hasta 56 días de retraso | [05](consultas/05_clientes_con_retraso.sql) |
| ¿Cuánto IVA sale a pagar? | Entre 1.558,83 € y 2.963,73 € por trimestre | [06](consultas/06_iva_trimestral.sql) |
| ¿Cuánto queda en el banco? | 40.140 € al cerrar el año | [07](consultas/07_saldo_banco.sql) |

**Beneficio no es lo mismo que dinero en el banco:** en febrero y marzo la empresa gana dinero, pero su saldo baja, porque los clientes tardan en pagar.

## Cómo están organizados los datos

```mermaid
erDiagram
    cuentas ||--o{ apuntes : "se usa en"
    asientos ||--|{ apuntes : "tiene"
    facturas |o--o{ asientos : "genera"
    terceros ||--o{ facturas : "compra o vende"
```

Cada asiento es una operación, y sus apuntes son las líneas del debe y del haber. Las cuentas siguen el Plan General Contable.

## Tecnologías

SQL (SQLite) y Python.

## Cómo ejecutarlo

Solo necesitas Python; SQLite viene incluido. Probado con Python 3.15.

```bash
git clone https://github.com/alexdevidtofan/contabilidad-sql.git
cd contabilidad-sql
python crear_base.py
python consultar.py consultas/02_resultado.sql
```

El primer programa crea `contabilidad.db`, siempre con los mismos datos. El segundo ejecuta cualquier consulta de la carpeta. Para volver a dibujar el gráfico, instala `matplotlib` y ejecuta `python grafico.py`.

## Estructura

```text
contabilidad-sql/
├── consultas/       siete consultas, una por pregunta
├── docs/
│   └── resumen.png
├── .gitignore
├── LICENSE
├── README.md
├── consultar.py     ejecuta una consulta
├── crear_base.py    crea la base con datos inventados
├── esquema.sql      tablas y reglas
└── grafico.py       dibuja el gráfico
```

## Decisiones técnicas

- **Importes en céntimos**, como números enteros, para que las sumas no tengan errores de redondeo.
- **Reglas en la base de datos:** no admite una línea sin importe, ni con debe y haber a la vez.
- **Asientos que cuadran:** el programa se detiene si el debe y el haber de un asiento no suman lo mismo.
- **Consultas de distinto nivel:** desde sumas sencillas hasta uniones, subconsultas con `WITH` y una función de ventana.

## Limitaciones

Es un modelo simplificado: no incluye existencias, impuesto de sociedades ni retención en el alquiler, y las cotizaciones de la nómina son aproximadas.

## Qué se practica

- Relacionar tablas y poner reglas que impidan guardar datos incorrectos.
- Filtrar antes de agrupar con `WHERE` y después con `HAVING`.
- Dividir una consulta en pasos con `WITH` y acumular un saldo con `OVER`.
- Comprobar los resultados con una idea contable: el debe y el haber tienen que sumar lo mismo.

## Próximos pasos

- Añadir el balance de situación.
- Conectar la base de datos a un panel de Power BI.
