# Observaciones técnicas

Puntos del enunciado que admiten más de una lectura y cómo los resuelve el código.

- **Ejemplo frente a formato validado.** El parser solo acepta el formato con
  `|` y `:` (`MAQ-01 | 15:02 | TEMP: 82.5 | VIB: 4.2 | ESTADO: OK`). Si el
  enunciado muestra el ejemplo sin separadores, hay que unificarlo antes de la
  sesión o esos mensajes contarán como perdidos.
- **"Mensajes perdidos".** El enunciado no dice sobre qué total se cuentan.
  Aquí son todos los registros de participantes que no son una lectura válida
  (incluidos los libres de Operario y Mantenimiento). El resumen por máquina da
  además los perdidos de cada máquina, que es la cifra que mide la calidad del
  dato. Para contar solo intentos de lectura:
  `balance[["valido", "formato_incorrecto", "valor_invalido", "duplicado"]]`.
- **Mensaje frente a registro.** Un mensaje con dos lecturas (una por línea)
  cuenta como dos registros. Incumple "una lectura por mensaje", pero los datos
  son correctos y se aprovechan. Se puede desactivar con
  `SEPARAR_LECTURAS_MULTIPLES = False`.
- **Duplicados.** Una lectura idéntica a otra anterior se descarta. Con
  temperatura y vibración con decimales es muy improbable que se repita por
  azar; lo normal es un reenvío.
- **Valores fuera de rango.** Se descartan, no se corrigen. Una lectura de
  60 °C podría ser real; en esta actividad se trata como error porque el
  enunciado fija el rango.
- **Hora de la lectura.** El enunciado pide la hora, pero no dice qué hacer si
  no coincide con la de envío. Se usa la lectura y se marca como
  `hora_incoherente` (más de 2 min de diferencia).
- **Coma decimal.** Se acepta `82,5` porque es habitual en teclados en
  español; para ser estricto, quitar `,` de `PATRON_MAQUINA`.
- **2 mensajes/minuto.** La hora de la lectura no tiene segundos, así que no
  se comprueba el intervalo de 30 s; se mide la cobertura (lecturas válidas /
  20 esperadas). Puede pasar de 1 si la simulación dura más de 10 min.
- **Unidad de VIB.** No se indica; se asume mm/s.
- **Umbrales de la recomendación** (30 % de alertas, 95 °C de media). No
  vienen en el enunciado: son un criterio explícito y ajustable para que la
  decisión sea reproducible.
- **Detección de intentos de máquina.** Es heurística: un mensaje libre que
  empiece por `MAQ-03` y mencione `TEMP` o `|` se contará como
  `formato_incorrecto`.
- **Más de 5 máquinas.** El patrón acepta `MAQ-` seguido de 2 o más dígitos.
