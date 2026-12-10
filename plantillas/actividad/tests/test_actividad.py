"""Pruebas de la actividad. Ejecutar: python -m unittest discover -s tests -v"""

import sys
import unittest
from pathlib import Path

CARPETA_ACTIVIDAD = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CARPETA_ACTIVIDAD / "src"))

import paquete_actividad  # noqa: E402  (renombra al nombre real del paquete)


class TestPaquete(unittest.TestCase):
    def test_importa(self):
        self.assertTrue(paquete_actividad.__version__)


if __name__ == "__main__":
    unittest.main()
