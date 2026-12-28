-- ¿Cuadra la contabilidad? La suma del debe tiene que ser igual a la del haber.
SELECT
    SUM(debe) / 100.0                AS total_debe,
    SUM(haber) / 100.0               AS total_haber,
    (SUM(debe) - SUM(haber)) / 100.0 AS diferencia
FROM apuntes;
