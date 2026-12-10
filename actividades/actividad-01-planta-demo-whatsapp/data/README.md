# data/ · Actividad 01

| Carpeta | ¿Se versiona? | Contenido |
|---|---|---|
| `raw/` | **No** | Datos originales: `chat.txt` exportado de WhatsApp (y `chat.md` si lo hay) |
| `sample/` | Sí | `sample_chat.txt`: chat **sintético** generado para pruebas, sin datos reales |
| `processed/` | **No** | `*_df_est.csv`, `*_df_no_est.csv`: tablas generadas que incluyen autores |

`raw/` y `processed/` solo contienen un `.gitkeep` en el repositorio: el
`.gitignore` excluye todo lo demás. Los resúmenes agregados sin datos
personales van a `../reports/`.

## Colocar tu `chat.txt`

1. Exporta el chat del grupo **Sin archivos** (sin multimedia).
2. Renombra el archivo a `chat.txt`:
   - Android: `Chat de WhatsApp con <grupo>.txt` → `chat.txt`
   - iOS: descomprime el `.zip` y renombra `_chat.txt` → `chat.txt`
3. Cópialo en `data/raw/chat.txt` (en Colab basta con subirlo junto al notebook).
4. Comprueba que Git no lo ve:

   ```bash
   git status --ignored data/
   ```

   `data/raw/chat.txt` debe aparecer en *Ignored files*.

## Privacidad

El chat exportado contiene **números de teléfono**, alias de contacto y todo lo
que se escribió en el grupo.

- No lo subas al repositorio, aunque sea privado. Para compartirlo con el
  profesorado, usa el canal de entrega de la asignatura.
- Si quieres guardar un ejemplo real, anonimízalo antes (teléfonos y nombres
  sustituidos por alias como `Alumno A` o `Operario`) y guárdalo como
  `sample/sample_<algo>.txt`.
- Los notebooks guardan las salidas, y `df_no_est` muestra autores: antes de
  hacer commit, *Editar > Borrar todas las salidas* (o
  `jupyter nbconvert --clear-output --inplace notebooks/*.ipynb`).
- Si un chat real llegó a subirse por error, borrarlo en un commit nuevo **no**
  lo elimina del historial: avisa al profesorado.

## Formatos que entiende el parser

```text
10/12/26, 15:02 - Alumno A: MAQ-01 | 15:02 | TEMP: 82.5 | VIB: 4.2 | ESTADO: OK
[10/12/26, 15:02:30] Alumno A: MAQ-01 | 15:02 | TEMP: 82.5 | VIB: 4.2 | ESTADO: OK
[12/10/26, 7:14:19 PM] Alumno A: MAQ-01 | 19:14 | TEMP: 82.5 | VIB: 4.2 | ESTADO: OK
```

Android, iOS y formato de 12 horas (AM/PM, "p. m.") funcionan sin tocar nada.
`chat.md` (exportación en Markdown de otras herramientas) no lo lee el parser;
se guarda en `raw/` solo como referencia.
