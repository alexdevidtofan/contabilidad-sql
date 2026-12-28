-- ¿En qué se gana y en qué se gasta? Total del año por cuenta.
SELECT
    cuentas.codigo,
    cuentas.nombre,
    cuentas.tipo,
    ABS(SUM(apuntes.haber - apuntes.debe)) / 100.0 AS total
FROM apuntes
JOIN cuentas ON cuentas.codigo = apuntes.cuenta
WHERE cuentas.tipo IN ('ingreso', 'gasto')
GROUP BY cuentas.codigo, cuentas.nombre, cuentas.tipo
ORDER BY cuentas.tipo DESC, total DESC;
