-- Lab 5 · Ruta reto. Consultas propias: no son del kit. Ejecuta cada sentencia por separado.
-- La vista v_alarmas_linea_turno se crea antes, con el final de 04_streaming.sql.

-- R1 · La vista: 15 filas; la primera, L2 tarde con 9.276
SELECT * FROM planta_norte.v_alarmas_linea_turno ORDER BY alarmas DESC;

-- R2 · Particiones con nombre. Mira qué horas hay (en UTC)…
SELECT hora, count(*) AS lecturas FROM planta_norte.stream_hora GROUP BY hora ORDER BY hora;

-- …y compara los datos escaneados: cambia '19' por la hora que haya salido arriba
SELECT count(*) AS lecturas, avg(valor) AS media FROM planta_norte.stream_hora
WHERE hora = '19' AND tipo = 'temperatura' AND valor <> -999;

-- Una hora sin datos: la poda evita leer ficheros
SELECT count(*) AS lecturas, avg(valor) AS media FROM planta_norte.stream_hora
WHERE hora = '99' AND tipo = 'temperatura' AND valor <> -999;

-- R3 · ¿Se perdió algo a ×30? Debe dar 30.000 en las dos columnas
SELECT count(*) AS lecturas, count(DISTINCT sensor_id || ts) AS distintas FROM planta_norte.stream_hora;

-- Extra para la reflexión 3: los dos envíos juntos son un reenvío completo.
-- Debe dar 60.000 lecturas y solo 30.000 distintas
SELECT count(*) AS lecturas, count(DISTINCT sensor_id || ts) AS distintas
FROM (SELECT sensor_id, ts FROM planta_norte.stream
      UNION ALL
      SELECT sensor_id, ts FROM planta_norte.stream_hora);
