# Datos y privacidad

Las actividades trabajan con datos generados en clase (chats, registros de
sensores, formularios) que pueden contener **datos personales**: teléfonos,
nombres, alias o lo que cada persona escribió.

## Reglas

1. **Los datos reales viven en `data/raw/` y nunca se suben.** El
   `.gitignore` excluye `**/data/raw/*` y `**/data/processed/*`, y también
   cualquier `chat.txt`, `chat.md` o `.zip` fuera de esas carpetas.
2. **Cada actividad lleva un `data/sample/` sintético**, para que cualquiera
   pueda ejecutarla sin datos reales.
3. **`reports/` solo recibe agregados**: conteos y medias por máquina o por
   categoría. Nada con autor, teléfono o texto literal de una persona.
4. **Notebooks sin salidas en el repositorio**: *Editar > Borrar todas las
   salidas* antes del commit.
5. **Documentos de resultados sin datos personales**: se citan cifras, no
   personas.

## Comprobaciones antes de un commit

```bash
git status --ignored                    # los datos reales deben salir como ignorados
git diff --cached --stat                # qué entra exactamente en el commit
git grep -nE '\+[0-9]{2,3} ?[0-9]{3}'   # ningún teléfono en archivos versionados
```

## Si algo sensible se sube por error

Borrar el archivo en un commit nuevo **no** lo elimina del historial. No hagas
`push`; si ya está en el remoto, avisa al profesorado para reescribir el
historial y revocar el acceso que haga falta.
