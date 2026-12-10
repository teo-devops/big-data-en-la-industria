# Errores comunes en Colab

- [ ] **`FileNotFoundError`**: el archivo no se llama exactamente `chat.txt`
      (`chat.txt.txt`, `_chat.txt`, `chat (1).txt`…) o no se ha subido. Revisa
      el panel *Archivos*. Con `SUBIR_DESDE_COLAB = True` se renombra solo.
- [ ] **Tabla vacía / "No se ha reconocido ningún mensaje"**: se exportó
      **con** archivos multimedia y se subió el `.zip`, o el archivo no es el
      chat. Exporta *Sin archivos* y sube el `.txt`.
- [ ] **Ejecución colgada o resultados que no cambian**:
      *Entorno de ejecución > Reiniciar y ejecutar todo*.
- [ ] **Colab se queda esperando en la celda de carga**: `files.upload()`
      espera a que elijas un archivo; súbelo o pon `SUBIR_DESDE_COLAB = False`.
- [ ] **Muchos `formato_incorrecto`**: revisa en `df_no_est` qué escribieron
      las máquinas; suele faltar `|`, el `:` tras `TEMP` o hay números como `90..5`.
- [ ] **`NameError: name 'procesar_chat' is not defined`**: se ha saltado
      alguna celda del bloque "Código del parser". *Reiniciar y ejecutar todo*.

Antes de subir el notebook a Git: *Editar > Borrar todas las salidas*, para no
publicar mensajes ni teléfonos del chat.
