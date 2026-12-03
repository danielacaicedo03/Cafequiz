# Pruebas unitarias de guardado en JSON, manejo de errores y ordenamiento del Top 5
"""Pruebas de persistencia (RF5) con archivos temporales."""

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from cafequiz.almacenamiento import Almacen, ErrorAlmacenamiento  # noqa: E402
from cafequiz.modelos import Partida  # noqa: E402
from cafequiz.preguntas import BANCO  # noqa: E402


def partida_terminada(alias="Luna", aciertos=7):
    partida = Partida(alias, BANCO)
    for i in range(partida.total):
        p = partida.pregunta_actual
        partida.responder(p.correcta if i < aciertos else (p.correcta + 1) % 4)
        partida.avanzar()
    return partida


class PruebasAlmacen(unittest.TestCase):
    def setUp(self):
        self.carpeta = tempfile.TemporaryDirectory()
        self.ruta = Path(self.carpeta.name) / "resultados.json"
        self.almacen = Almacen(self.ruta)

    def tearDown(self):
        self.carpeta.cleanup()

    def test_sin_archivo_el_historial_empieza_vacio(self):
        self.assertEqual(self.almacen.cargar(), [])

    def test_guarda_una_sola_entrada_por_partida(self):
        partida = partida_terminada()
        self.almacen.guardar_partida(partida)
        with self.assertRaises(ValueError):
            self.almacen.guardar_partida(partida)  # segundo intento rechazado
        guardados = self.almacen.cargar()
        self.assertEqual(len(guardados), 1)
        self.assertEqual((guardados[0].alias, guardados[0].aciertos, guardados[0].puntaje), ("Luna", 7, 70))

    def test_los_resultados_se_recuperan_al_reabrir(self):
        self.almacen.guardar_partida(partida_terminada("Luna", 7))
        reabierto = Almacen(self.ruta)  # simula cerrar y abrir la aplicacion
        self.assertEqual([r.alias for r in reabierto.cargar()], ["Luna"])

    def test_el_consecutivo_continua_despues_del_ultimo(self):
        for alias in ("A", "B", "C"):
            self.almacen.guardar_partida(partida_terminada(alias + alias))
        self.assertEqual([r.numero for r in self.almacen.cargar()], [1, 2, 3])

    def test_partida_incompleta_no_se_registra(self):
        partida = Partida("Luna", BANCO)
        partida.responder(partida.pregunta_actual.correcta)
        with self.assertRaises(ValueError):
            self.almacen.guardar_partida(partida)
        self.assertFalse(self.ruta.exists())

    def test_archivo_ilegible_no_se_sobrescribe(self):
        self.ruta.write_text("{esto no es json", encoding="utf-8")
        with self.assertRaises(ErrorAlmacenamiento):
            self.almacen.cargar()
        partida = partida_terminada()
        with self.assertRaises(ErrorAlmacenamiento):
            self.almacen.guardar_partida(partida)
        self.assertEqual(self.ruta.read_text(encoding="utf-8"), "{esto no es json")
        self.assertFalse(partida.guardada)

    def test_contenido_con_estructura_incorrecta_se_reporta(self):
        self.ruta.write_text(json.dumps([{"alias": "x"}]), encoding="utf-8")
        with self.assertRaises(ErrorAlmacenamiento):
            self.almacen.cargar()

    def test_fallo_de_escritura_se_reporta_sin_marcar_guardada(self):
        # la ruta del archivo es una carpeta: no se puede escribir encima
        os.mkdir(self.ruta)
        partida = partida_terminada()
        with self.assertRaises(ErrorAlmacenamiento):
            self.almacen.guardar_partida(partida)
        self.assertFalse(partida.guardada)


if __name__ == "__main__":
    unittest.main()
