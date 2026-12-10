"""Pruebas del paquete planta_demo.

Ejecutar desde la carpeta de la actividad:
    python -m unittest discover -s tests -v
"""

import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd

CARPETA_ACTIVIDAD = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CARPETA_ACTIVIDAD / "src"))

from planta_demo import (balance_mensajes, clasificar_mensaje, leer_chat,  # noqa: E402
                         maximos, procesar_chat, recomendar, resumen_por_maquina)
from planta_demo.clasificacion import minutos_del_dia  # noqa: E402

CHAT_EJEMPLO = CARPETA_ACTIVIDAD / "data" / "sample" / "sample_chat.txt"
CHAT_REAL = CARPETA_ACTIVIDAD / "data" / "raw" / "chat.txt"


def chat_temporal(texto: str) -> Path:
    archivo = tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8")
    archivo.write(texto)
    archivo.close()
    return Path(archivo.name)


class TestClasificacion(unittest.TestCase):
    def test_mensaje_valido(self):
        r = clasificar_mensaje("Alumno A", "MAQ-01 | 15:02 | TEMP: 82.5 | VIB: 4.2 | ESTADO: OK")
        self.assertEqual(r["tipo"], "valido")
        self.assertEqual((r["maquina"], r["temp"], r["vib"], r["estado"]), ("MAQ-01", 82.5, 4.2, "OK"))

    def test_tolerancias(self):
        for texto in ("maq-12 | 9:05 | temp: 70,5 | vib: 1,0 | estado: alerta",
                      "MAQ-05 | 19:15 | TEMP: 90.5| VIB: 6.2 | ESTADO:OK"):
            self.assertEqual(clasificar_mensaje("A", texto)["tipo"], "valido", texto)

    def test_limites_incluidos(self):
        for texto in ("MAQ-01 | 15:00 | TEMP: 65 | VIB: 1.0 | ESTADO: OK",
                      "MAQ-01 | 15:00 | TEMP: 105 | VIB: 8.0 | ESTADO: OK"):
            self.assertEqual(clasificar_mensaje("A", texto)["tipo"], "valido")

    def test_valores_invalidos(self):
        casos = {
            "MAQ-01 | 15:00 | TEMP: 64.9 | VIB: 4 | ESTADO: OK": "TEMP",
            "MAQ-01 | 15:00 | TEMP: 80 | VIB: 8.1 | ESTADO: OK": "VIB",
            "MAQ-01 | 15:00 | TEMP: 80 | VIB: 4 | ESTADO: ALERTO": "ESTADO",
        }
        for texto, campo in casos.items():
            r = clasificar_mensaje("A", texto)
            self.assertEqual(r["tipo"], "valor_invalido", texto)
            self.assertIn(campo, r["motivo"])

    def test_formato_incorrecto(self):
        for texto in ("MAQ-01 15:02 TEMP: 82.5 VIB: 4.2 ESTADO: OK",
                      "MAQ3 | 15:07 | TEMP 99.2 | VIB: 6.9 | ESTADO: ALERTA",
                      "MAQ-04 | 19:16 | TEMP: 90..5 | VIB: 7 | ESTADO: ALERTA"):
            self.assertEqual(clasificar_mensaje("A", texto)["tipo"], "formato_incorrecto", texto)
        self.assertEqual(clasificar_mensaje("A", "MAQ3 | TEMP 9")["maquina"], "MAQ-03")

    def test_mensaje_libre_que_menciona_maquina(self):
        self.assertEqual(clasificar_mensaje("Op", "MAQ-03 está muy caliente, ¿la paramos?")["tipo"], "libre")

    def test_sistema_multimedia_y_no_disponible(self):
        self.assertEqual(clasificar_mensaje(None, "X creó el grupo")["tipo"], "sistema")
        self.assertEqual(clasificar_mensaje(float("nan"), "X se unió")["tipo"], "sistema")
        self.assertEqual(clasificar_mensaje("A", "<Multimedia omitido>")["tipo"], "multimedia")
        self.assertEqual(clasificar_mensaje("A", "<documento omitido> a.pdf")["tipo"], "multimedia")
        self.assertEqual(clasificar_mensaje("A", "Se eliminó este mensaje.")["tipo"], "no_disponible")
        self.assertEqual(clasificar_mensaje("A", "Esperando el mensaje.… Esto puede demorar")["tipo"],
                         "no_disponible")

    def test_minutos_del_dia(self):
        self.assertEqual(minutos_del_dia("19:14"), 19 * 60 + 14)
        self.assertEqual(minutos_del_dia("7:14:19 PM"), 19 * 60 + 14)
        self.assertEqual(minutos_del_dia("12:05 a. m."), 5)


class TestProcesado(unittest.TestCase):
    def test_formatos_android_ios_y_multilinea(self):
        ruta = chat_temporal(
            "10/12/26, 15:00 - Alumno A: MAQ-01 | 15:00 | TEMP: 80 | VIB: 3 | ESTADO: OK\n"
            "[10/12/26, 15:00:30] Alumno B: MAQ-02 | 15:00 | TEMP: 81 | VIB: 3 | ESTADO: OK\n"
            "10/12/26, 3:01\u202fp.\u00a0m. - Alumno C: MAQ-03 | 15:01 | TEMP: 99 | VIB: 7 | ESTADO: ALERTA\n"
            "10/12/26, 15:01 - Operario: primera línea\n"
            "segunda línea\n"
        )
        df, df_est, df_no_est = procesar_chat(ruta)
        self.assertEqual(len(df), 4)
        self.assertEqual(df_est["maquina"].tolist(), ["MAQ-01", "MAQ-02", "MAQ-03"])
        self.assertEqual(df_est["desfase_min"].tolist(), [0, 0, 0])
        self.assertEqual(df_no_est.loc[0, "texto"], "primera línea\nsegunda línea")

    def test_varias_lecturas_en_un_mensaje(self):
        ruta = chat_temporal(
            "[12/10/26, 7:15:41 PM] Tú: MAQ-07 | 19:15 | TEMP: 81.4 | VIB: 3.6 | ESTADO: OK\n"
            "MAQ-07 | 19:15 | TEMP: 82.0 | VIB: 3.8 | ESTADO: OK\n"
        )
        df, df_est, _ = procesar_chat(ruta)
        self.assertEqual(df["parte"].tolist(), [1, 2])
        self.assertEqual(df_est["temp"].tolist(), [81.4, 82.0])

    def test_duplicados(self):
        lectura = "MAQ-07 | 19:20 | TEMP: 86.5 | VIB: 4.5 | ESTADO: OK"
        ruta = chat_temporal(f"10/12/26, 19:20 - A: {lectura}\n10/12/26, 19:20 - A: {lectura}\n")
        df, df_est, df_no_est = procesar_chat(ruta)
        self.assertEqual(len(df_est), 1)
        self.assertEqual(df_no_est["tipo"].tolist(), ["duplicado"])

    def test_archivo_inexistente(self):
        with self.assertRaises(FileNotFoundError):
            leer_chat("no_existe/chat.txt")

    def test_archivo_sin_mensajes(self):
        df, df_est, df_no_est = procesar_chat(chat_temporal("esto no es un chat\n"))
        self.assertTrue(df.empty and df_est.empty and df_no_est.empty)
        self.assertEqual(recomendar(resumen_por_maquina(df_est, df_no_est)),
                         "Sin lecturas válidas: no se puede recomendar nada con datos.")

    def test_empates(self):
        self.assertEqual(maximos(pd.Series({"MAQ-01": 3, "MAQ-02": 3, "MAQ-03": 1})), ["MAQ-01", "MAQ-02"])


class TestChatEjemplo(unittest.TestCase):
    """El chat sintético de data/sample/ debe dar siempre las mismas respuestas."""

    def test_respuestas(self):
        df, df_est, df_no_est = procesar_chat(CHAT_EJEMPLO)
        balance = balance_mensajes(df)
        resumen = resumen_por_maquina(df_est, df_no_est)
        self.assertEqual((balance["valido"], balance.sum() - balance["valido"]), (92, 12))
        self.assertEqual(maximos(resumen["alertas"]), ["MAQ-03"])
        self.assertEqual(maximos(resumen["temp_media"]), ["MAQ-03"])
        self.assertTrue(recomendar(resumen).startswith("PARAR MAQ-03"))


@unittest.skipUnless(CHAT_REAL.is_file(), "data/raw/chat.txt no está (no se versiona)")
class TestChatSesion(unittest.TestCase):
    """Resultados de la sesión del 10/12/2026, si el chat real está en data/raw/."""

    def test_respuestas(self):
        df, df_est, df_no_est = procesar_chat(CHAT_REAL)
        balance = balance_mensajes(df)
        resumen = resumen_por_maquina(df_est, df_no_est)
        self.assertEqual((balance["valido"], balance.sum() - balance["valido"]), (112, 39))
        self.assertEqual(maximos(resumen["alertas"]), ["MAQ-01"])
        self.assertEqual(maximos(resumen["temp_media"]), ["MAQ-05"])
        self.assertTrue(recomendar(resumen).startswith("PARAR MAQ-05"))


class TestNotebook(unittest.TestCase):
    """El notebook se versiona sin salidas: pueden contener datos del chat real."""

    def test_sin_salidas(self):
        import json
        ruta = CARPETA_ACTIVIDAD / "notebooks" / "planta_demo_whatsapp.ipynb"
        celdas = json.loads(ruta.read_text(encoding="utf-8"))["cells"]
        con_salidas = [i for i, c in enumerate(celdas) if c.get("outputs")]
        self.assertEqual(con_salidas, [], "Borra las salidas antes del commit: "
                         "Editar > Borrar todas las salidas, o uv run python scripts/generar_notebook.py")


if __name__ == "__main__":
    unittest.main()
