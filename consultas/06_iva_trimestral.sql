-- ¿Cuánto IVA sale a pagar cada trimestre? El cobrado en ventas menos el pagado en compras.
WITH iva AS (
    SELECT
        (CAST(strftime('%m', asientos.fecha) AS INTEGER) + 2) / 3 AS trimestre,
        CASE WHEN apuntes.cuenta = '477' THEN apuntes.haber ELSE 0 END AS repercutido,
        CASE WHEN apuntes.cuenta = '472' THEN apuntes.debe ELSE 0 END AS soportado
    FROM apuntes
    JOIN asientos ON asientos.id = apuntes.asiento_id
    WHERE apuntes.cuenta IN ('472', '477')
)
SELECT
    trimestre,
    SUM(repercutido) / 100.0 AS iva_repercutido,
    SUM(soportado) / 100.0 AS iva_soportado,
    SUM(repercutido - soportado) / 100.0 AS a_pagar
FROM iva
GROUP BY trimestre
ORDER BY trimestre;
