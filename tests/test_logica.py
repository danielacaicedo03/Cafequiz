"""Pruebas de la logica del juego. No abren ventanas ni navegador.

Ejecutar desde la carpeta del proyecto:
    python -m unittest discover -s tests -v
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from cafequiz.modelos import (  # noqa: E402
    AliasInvalido,
    Partida,
    PartidaError,
    Resultado,
    mejores,
    validar_alias,
)
from cafequiz.preguntas import BANCO  # noqa: E402


def opcion_incorrecta(pregunta):
    return (pregunta.correcta + 1) % 4


class PruebasObligatorias(unittest.TestCase):
    """U1, U2 y U3 de la guia."""

    def test_U1_respuesta_correcta_suma_un_acierto_y_10_puntos(self):
        partida = Partida("Luna", BANCO)
        self.assertTrue(partida.responder(partida.pregunta_actual.correcta))
        self.assertEqual(partida.aciertos, 1)
        self.assertEqual(partida.puntaje, 10)

    def test_U2_respuesta_incorrecta_no_suma_aciertos_ni_puntaje(self):
        partida = Partida("Luna", BANCO)
        self.assertFalse(partida.responder(opcion_incorrecta(partida.pregunta_actual)))
        self.assertEqual(partida.aciertos, 0)
        self.assertEqual(partida.puntaje, 0)

    def test_U3_registrar_dos_veces_la_misma_respuesta_cuenta_una_vez(self):
        partida = Partida("Luna", BANCO)
        correcta = partida.pregunta_actual.correcta
        partida.responder(correcta)
        partida.responder(correcta)
        self.assertEqual(partida.aciertos, 1)
        self.assertEqual(partida.puntaje, 10)


def jugar(partida, aciertos_deseados):
    """Responde todas las preguntas acertando solo las primeras N."""
    for i in range(partida.total):
        p = partida.pregunta_actual
        partida.responder(p.correcta if i < aciertos_deseados else opcion_incorrecta(p))
        partida.avanzar()


class PruebasAdicionales(unittest.TestCase):
    def test_siete_aciertos_tres_errores_70_puntos(self):
        partida = Partida("Luna", BANCO)
        jugar(partida, 7)
        self.assertTrue(partida.terminada)
        self.assertEqual((partida.aciertos, partida.errores, partida.puntaje), (7, 3, 70))

    def test_limites_0_y_100_puntos(self):
        perfecta, nula = Partida("Ana", BANCO), Partida("Beto", BANCO)
        jugar(perfecta, 10)
        jugar(nula, 0)
        self.assertEqual(perfecta.puntaje, 100)
        self.assertEqual((nula.aciertos, nula.errores, nula.puntaje), (0, 10, 0))

    def test_cambiar_respuesta_despues_de_confirmar_no_tiene_efecto(self):
        partida = Partida("Luna", BANCO)
        p = partida.pregunta_actual
        partida.responder(opcion_incorrecta(p))
        self.assertFalse(partida.responder(p.correcta))  # sigue valiendo la primera
        self.assertEqual(partida.puntaje, 0)

    def test_no_se_puede_avanzar_sin_responder(self):
        partida = Partida("Luna", BANCO)
        with self.assertRaises(PartidaError):
            partida.avanzar()
        self.assertFalse(partida.terminada)

    def test_opcion_invalida_se_rechaza(self):
        partida = Partida("Luna", BANCO)
        for mala in (-1, 4, None, "1"):
            with self.assertRaises(ValueError):
                partida.responder(mala)

    def test_partida_a_medias_no_esta_terminada(self):
        partida = Partida("Luna", BANCO)
        for _ in range(9):
            partida.responder(partida.pregunta_actual.correcta)
            partida.avanzar()
        self.assertFalse(partida.terminada)

    def test_serializacion_conserva_el_estado(self):
        partida = Partida("Luna", BANCO)
        partida.responder(partida.pregunta_actual.correcta)
        partida.avanzar()
        copia = Partida.desde_dict(partida.a_dict(), BANCO)
        self.assertEqual((copia.alias, copia.indice, copia.puntaje), ("Luna", 1, 10))


class PruebasAlias(unittest.TestCase):
    def test_quita_espacios_al_inicio_y_al_final(self):
        self.assertEqual(validar_alias("   Luna  "), "Luna")

    def test_rechaza_vacio_y_solo_espacios(self):
        for malo in ("", "     ", None):
            with self.assertRaises(AliasInvalido):
                validar_alias(malo)

    def test_limites_de_longitud(self):
        self.assertEqual(validar_alias("ab"), "ab")
        self.assertEqual(validar_alias("a" * 20), "a" * 20)
        for malo in ("a", "a" * 21, "  a  "):
            with self.assertRaises(AliasInvalido):
                validar_alias(malo)
def test_alias_con_espacios_internos_se_conserva(self):
            self.assertEqual(validar_alias("  Ana María "), "Ana María")

class PruebasClasificacion(unittest.TestCase):
    def test_P5_orden_top5_y_desempate_por_registro(self):
        puntajes = [50, 90, 90, 20, 80, 100]
        resultados = [Resultado(i + 1, f"J{i + 1}", p // 10, p) for i, p in enumerate(puntajes)]
        top = mejores(resultados)
        self.assertEqual([r.puntaje for r in top], [100, 90, 90, 80, 50])
        self.assertEqual([r.numero for r in top][1:3], [2, 3])  # empate: primero la #2

    def test_menos_de_cinco_muestra_todas(self):
        resultados = [Resultado(1, "A", 3, 30), Resultado(2, "B", 5, 50)]
        self.assertEqual([r.alias for r in mejores(resultados)], ["B", "A"])

    def test_un_alias_puede_tener_varias_partidas(self):
        resultados = [Resultado(1, "Luna", 7, 70), Resultado(2, "Luna", 9, 90)]
        self.assertEqual([r.numero for r in mejores(resultados)], [2, 1])
class PruebasBancoDePreguntas(unittest.TestCase):
    def test_hay_diez_preguntas_con_id_unico(self):
        ids = [p.id for p in BANCO]
        self.assertEqual(len(BANCO), 10)
        self.assertEqual(len(set(ids)), 10)

    def test_cada_pregunta_tiene_cuatro_opciones_distintas(self):
        for p in BANCO:
            self.assertEqual(len(set(p.opciones)), 4)
            self.assertTrue(p.enunciado.strip())

if __name__ == "__main__":
    unittest.main()
