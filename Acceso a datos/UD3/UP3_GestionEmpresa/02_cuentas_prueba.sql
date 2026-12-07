-- Sesión 1: ejecutar en pgAdmin sobre up3_hibernate.
-- El COMMIT es necesario: al ejecutar el script entero, sin él el ROLLBACK
-- de más abajo desharía también la creación de la tabla y los datos.
BEGIN;

DROP TABLE IF EXISTS cuentas_prueba;

CREATE TABLE cuentas_prueba (
    id SERIAL PRIMARY KEY,
    titular VARCHAR(50) NOT NULL UNIQUE,
    saldo NUMERIC(10, 2) NOT NULL CHECK (saldo >= 0)
);

INSERT INTO cuentas_prueba (titular, saldo) VALUES ('Ana', 500.00), ('Luis', 500.00);

COMMIT;

-- Prueba de ROLLBACK (repetir cambiando ROLLBACK por COMMIT)
BEGIN;
UPDATE cuentas_prueba SET saldo = saldo - 100 WHERE titular = 'Ana';
UPDATE cuentas_prueba SET saldo = saldo + 100 WHERE titular = 'Luis';
ROLLBACK;

SELECT * FROM cuentas_prueba;
