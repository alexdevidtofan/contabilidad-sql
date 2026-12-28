-- ¿Ha ganado o perdido dinero la empresa? Total de ingresos y de gastos del año.
SELECT
    cuentas.tipo,
    ABS(SUM(apuntes.haber - apuntes.debe)) / 100.0 AS total
FROM apuntes
JOIN cuentas ON cuentas.codigo = apuntes.cuenta
WHERE cuentas.tipo IN ('ingreso', 'gasto')
GROUP BY cuentas.tipo
ORDER BY cuentas.tipo DESC;
