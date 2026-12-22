-- =====================================================================
-- Lab 2 local · Esquema inicial (se ejecuta solo al crear el contenedor)
-- Planta de ensamblaje inspirada en el caso Siemens / Bosch
-- =====================================================================

-- Maestro de líneas y sensores (dato estructurado, cambia poco)
CREATE TABLE linea (
    linea_id     TEXT PRIMARY KEY,
    nombre       TEXT NOT NULL,
    planta       TEXT NOT NULL
);

CREATE TABLE sensor (
    sensor_id    TEXT PRIMARY KEY,
    linea_id     TEXT NOT NULL REFERENCES linea(linea_id),
    tipo         TEXT NOT NULL CHECK (tipo IN ('temperatura', 'vibracion', 'presion')),
    unidad       TEXT NOT NULL,
    umbral_alarma NUMERIC NOT NULL
);

-- Órdenes de mantenimiento: carga típicamente OLTP (altas, cambios de estado)
CREATE TABLE orden_mantenimiento (
    orden_id     SERIAL PRIMARY KEY,
    sensor_id    TEXT NOT NULL REFERENCES sensor(sensor_id),
    descripcion  TEXT NOT NULL,
    estado       TEXT NOT NULL DEFAULT 'ABIERTA'
                 CHECK (estado IN ('ABIERTA', 'EN_CURSO', 'CERRADA')),
    tecnico      TEXT,
    creada_en    TIMESTAMPTZ NOT NULL DEFAULT now(),
    actualizada_en TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Lecturas de telemetría: se rellenan en la Parte 2 (carga OLAP)
CREATE TABLE lectura (
    sensor_id    TEXT NOT NULL,
    ts           TIMESTAMPTZ NOT NULL,
    valor        DOUBLE PRECISION NOT NULL
);

-- 5 líneas x 100 sensores = 500 sensores
INSERT INTO linea (linea_id, nombre, planta)
SELECT 'L' || n, 'Línea de ensamblaje ' || n, 'Planta Norte'
FROM generate_series(1, 5) AS n;

INSERT INTO sensor (sensor_id, linea_id, tipo, unidad, umbral_alarma)
SELECT
    'S' || lpad(n::text, 3, '0'),
    'L' || (((n - 1) / 100) + 1),
    (ARRAY['temperatura', 'vibracion', 'presion'])[(n % 3) + 1],
    (ARRAY['°C', 'mm/s', 'bar'])[(n % 3) + 1],
    (ARRAY[85, 7.1, 9.5])[(n % 3) + 1]
FROM generate_series(1, 500) AS n;

INSERT INTO orden_mantenimiento (sensor_id, descripcion, tecnico)
VALUES
    ('S007', 'Revisar rodamiento del motor principal', 'Ana'),
    ('S120', 'Calibrar sensor de presión', 'Jordi'),
    ('S333', 'Sustituir sonda de temperatura', NULL);
