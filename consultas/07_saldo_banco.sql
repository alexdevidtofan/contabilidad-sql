-- ¿Cuánto dinero queda en el banco al final de cada mes?
WITH movimientos AS (
    SELECT
        strftime('%Y-%m', asientos.fecha) AS mes,
        SUM(apuntes.debe) AS entradas,
        SUM(apuntes.haber) AS salidas
    FROM apuntes
    JOIN asientos ON asientos.id = apuntes.asiento_id
    WHERE apuntes.cuenta = '572'
    GROUP BY mes
)
SELECT
    mes,
    entradas / 100.0 AS entradas,
    salidas / 100.0 AS salidas,
    -- Función de ventana: suma el mes actual y todos los anteriores
    SUM(entradas - salidas) OVER (ORDER BY mes) / 100.0 AS saldo
FROM movimientos
ORDER BY mes;
