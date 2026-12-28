-- ¿Cómo evolucionan los ingresos y los gastos cada mes?
SELECT
    strftime('%Y-%m', asientos.fecha) AS mes,
    SUM(CASE WHEN cuentas.tipo = 'ingreso' THEN apuntes.haber - apuntes.debe ELSE 0 END) / 100.0 AS ingresos,
    SUM(CASE WHEN cuentas.tipo = 'gasto' THEN apuntes.debe - apuntes.haber ELSE 0 END) / 100.0 AS gastos,
    SUM(apuntes.haber - apuntes.debe) / 100.0 AS resultado
FROM apuntes
JOIN asientos ON asientos.id = apuntes.asiento_id
JOIN cuentas ON cuentas.codigo = apuntes.cuenta
WHERE cuentas.tipo IN ('ingreso', 'gasto')
GROUP BY mes
ORDER BY mes;
