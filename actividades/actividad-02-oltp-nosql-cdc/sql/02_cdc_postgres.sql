-- =====================================================================
-- PARTE 4A · CDC desde el log de PostgreSQL (WAL + decodificación lógica)
-- Mismo principio que usan Debezium o AWS DMS sobre Amazon RDS.
-- Ejecutar bloque a bloque en psql y observar la salida.
-- =====================================================================

-- 1) Crear un slot de replicación lógica con el plugin integrado test_decoding.
--    El slot "recuerda" hasta dónde ha leído el consumidor.
SELECT * FROM pg_create_logical_replication_slot('slot_lab2', 'test_decoding');

-- 2) Simular la operación de planta: varias transacciones sobre órdenes
INSERT INTO orden_mantenimiento (sensor_id, descripcion, tecnico)
VALUES ('S250', 'Fuga de aire comprimido', 'Pau');

UPDATE orden_mantenimiento
SET estado = 'CERRADA', actualizada_en = now()
WHERE orden_id = 1;

DELETE FROM orden_mantenimiento WHERE orden_id = 3;

-- 3) Mirar los cambios SIN consumirlos (peek): se pueden leer otra vez
SELECT lsn, xid, data
FROM pg_logical_slot_peek_changes('slot_lab2', NULL, NULL);

-- 4) Consumirlos (get): avanza la posición del slot
SELECT lsn, xid, data
FROM pg_logical_slot_get_changes('slot_lab2', NULL, NULL);

-- 5) Volver a consultar: ¿qué devuelve ahora? ¿Por qué?
SELECT lsn, xid, data
FROM pg_logical_slot_get_changes('slot_lab2', NULL, NULL);

-- 6) Para ver el valor ANTERIOR de la fila en UPDATE/DELETE:
ALTER TABLE orden_mantenimiento REPLICA IDENTITY FULL;
UPDATE orden_mantenimiento SET tecnico = 'Laura' WHERE orden_id = 2;
SELECT data FROM pg_logical_slot_get_changes('slot_lab2', NULL, NULL);

-- 7) Limpieza (IMPORTANTE: un slot abandonado retiene WAL y llena el disco)
SELECT pg_drop_replication_slot('slot_lab2');
