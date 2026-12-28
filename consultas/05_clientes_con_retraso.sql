-- ¿Qué clientes tienen facturas vencidas sin cobrar a 31/12/2025?
WITH pendientes AS (
    -- La cuenta 430 sube con la venta y baja con el cobro: si queda saldo, falta cobrar
    SELECT asientos.factura_id, SUM(apuntes.debe - apuntes.haber) AS saldo
    FROM apuntes
    JOIN asientos ON asientos.id = apuntes.asiento_id
    WHERE apuntes.cuenta = '430'
    GROUP BY asientos.factura_id
    HAVING saldo > 0
)
SELECT
    terceros.nombre AS cliente,
    COUNT(*) AS facturas,
    SUM(pendientes.saldo) / 100.0 AS importe_vencido,
    CAST(MAX(julianday('2025-12-31') - julianday(facturas.vencimiento)) AS INTEGER) AS dias_maximo
FROM pendientes
JOIN facturas ON facturas.id = pendientes.factura_id
JOIN terceros ON terceros.id = facturas.tercero_id
WHERE facturas.vencimiento < '2025-12-31'
GROUP BY terceros.id, terceros.nombre
ORDER BY importe_vencido DESC;
