-- Base de datos contable de una empresa inventada.
-- Los importes se guardan en céntimos (12,50 € = 1250) para evitar errores de redondeo.

CREATE TABLE cuentas (
    codigo TEXT PRIMARY KEY,          -- código del Plan General Contable
    nombre TEXT NOT NULL,
    tipo   TEXT NOT NULL CHECK (tipo IN ('activo', 'pasivo', 'patrimonio', 'ingreso', 'gasto'))
);

CREATE TABLE terceros (
    id     INTEGER PRIMARY KEY,
    nombre TEXT NOT NULL,
    tipo   TEXT NOT NULL CHECK (tipo IN ('cliente', 'proveedor'))
);

-- Cada factura de venta o de compra
CREATE TABLE facturas (
    id          INTEGER PRIMARY KEY,
    numero      TEXT NOT NULL UNIQUE,
    tercero_id  INTEGER NOT NULL REFERENCES terceros (id),
    fecha       TEXT NOT NULL,
    vencimiento TEXT NOT NULL,
    base        INTEGER NOT NULL CHECK (base > 0),
    iva         INTEGER NOT NULL CHECK (iva >= 0)
);

-- Un asiento es una operación; sus apuntes son las líneas del debe y del haber
CREATE TABLE asientos (
    id         INTEGER PRIMARY KEY,
    fecha      TEXT NOT NULL,
    concepto   TEXT NOT NULL,
    factura_id INTEGER REFERENCES facturas (id)
);

CREATE TABLE apuntes (
    id         INTEGER PRIMARY KEY,
    asiento_id INTEGER NOT NULL REFERENCES asientos (id),
    cuenta     TEXT NOT NULL REFERENCES cuentas (codigo),
    debe       INTEGER NOT NULL DEFAULT 0 CHECK (debe >= 0),
    haber      INTEGER NOT NULL DEFAULT 0 CHECK (haber >= 0),
    CHECK ((debe > 0) <> (haber > 0))  -- cada línea va al debe o al haber, nunca a los dos
);
