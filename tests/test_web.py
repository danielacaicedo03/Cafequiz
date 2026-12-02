"""Pruebas de la interfaz web: reproducen P1 a P7 de la guia sin navegador.

Ejecutar:  python -m unittest discover -s tests -v
"""

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from cafequiz.preguntas import BANCO  # noqa: E402
from cafequiz.web import crear_app  # noqa: E402


class BaseWeb(unittest.TestCase):
    def setUp(self):
        self.carpeta = tempfile.TemporaryDirectory()
        self.ruta = Path(self.carpeta.name) / "resultados.json"
        self.app = crear_app(ruta_datos=self.ruta)
        self.cliente = self.app.test_client()

    def tearDown(self):
        self.carpeta.cleanup()

    # --- ayudas -----------------------------------------------------
    def pagina(self, ruta="/", **kw):
        return self.cliente.get(ruta, follow_redirects=True, **kw).get_data(as_text=True)

    def enviar(self, ruta, **datos):
        return self.cliente.post(ruta, data=datos, follow_redirects=True).get_data(as_text=True)

    def iniciar(self, alias="Luna"):
        return self.enviar("/iniciar", alias=alias)

    def jugar(self, alias="Luna", aciertos=7):
        """Juega una partida completa acertando las primeras `aciertos`."""
        self.iniciar(alias)
        html = ""
        for i, p in enumerate(BANCO):
            opcion = p.correcta if i < aciertos else (p.correcta + 1) % 4
            self.enviar("/responder", indice=i, opcion=opcion)
            html = self.enviar("/siguiente", indice=i)
        return html

    def guardados(self):
        return json.loads(self.ruta.read_text(encoding="utf-8"))


class PruebasManualesAutomatizadas(BaseWeb):
    def test_P1_alias_vacio_o_con_espacios_no_inicia(self):
        for malo in ("", "     "):
            html = self.iniciar(malo)
            self.assertIn("Escribe un alias", html)
            self.assertIn("Iniciar partida", html)
            self.assertNotIn("Pregunta 1 de", html)

    def test_P1_alias_con_longitud_incorrecta(self):
        self.assertIn("entre 2 y 20", self.iniciar("a"))
        self.assertIn("entre 2 y 20", self.iniciar("a" * 21))
        self.assertIn("Pregunta 1 de 10", self.iniciar("  Luna  "))

    def test_P2_no_avanza_sin_seleccion_y_no_suma_doble(self):
        self.iniciar()
        self.assertIn("Selecciona una opción", self.enviar("/responder", indice=0))
        self.assertIn("Pregunta 1 de 10", self.pagina("/pregunta"))
        correcta = BANCO[0].correcta
        for _ in range(3):  # varios clics en Confirmar
            self.enviar("/responder", indice=0, opcion=correcta)
        for _ in range(3):  # varios clics en Siguiente
            self.enviar("/siguiente", indice=0)
        # termina la partida acertando solo esa primera pregunta
        for i in range(1, 10):
            self.enviar("/responder", indice=i, opcion=(BANCO[i].correcta + 1) % 4)
            self.enviar("/siguiente", indice=i)
        html = self.pagina("/resultado")
        self.assertIn("10 <span>de 100 puntos", html)
        self.assertIn("Aciertos: <strong>1</strong>", html)

    def test_P3_siete_aciertos_tres_errores_y_un_solo_registro(self):
        html = self.jugar("Luna", 7)
        self.assertIn("70 <span>de 100 puntos", html)
        self.assertIn("Aciertos: <strong>7</strong>", html)
        self.assertIn("Errores: <strong>3</strong>", html)
        for _ in range(3):  # recargar el resultado no duplica
            self.pagina("/resultado")
        self.assertEqual(len(self.guardados()), 1)
        self.assertEqual(self.guardados()[0]["puntaje"], 70)

    def test_P4_jugar_de_nuevo_reinicia_y_conserva_lo_anterior(self):
        self.jugar("Luna", 7)
        self.enviar("/nueva")
        html = self.jugar("Luna", 0)
        self.assertIn("0 <span>de 100 puntos", html)
        self.assertEqual([g["puntaje"] for g in self.guardados()], [70, 0])

    def test_P5_clasificacion_top5_con_empates(self):
        for i, puntos in enumerate([50, 90, 90, 20, 80, 100]):
            self.enviar("/nueva")
            self.jugar(f"Jugador{i + 1}", puntos // 10)
        nueva_app = crear_app(ruta_datos=self.ruta).test_client()  # "reiniciar"
        html = nueva_app.get("/clasificacion").get_data(as_text=True)
        self.assertEqual(html.count("<tr>"), 1 + 5)  # encabezado + 5 filas
        filas = [f for f in html.split("<tr>")[2:]]
        puntajes = [int(f.split("<td>")[4].split("</td>")[0]) for f in filas]
        self.assertEqual(puntajes, [100, 90, 90, 80, 50])
        self.assertLess(html.index("Jugador2"), html.index("Jugador3"))  # empate
        self.assertNotIn("Jugador4", html)  # los 20 puntos quedan fuera

    def test_P6_sin_historial_abre_y_guarda_la_primera_partida(self):
        self.assertFalse(self.ruta.exists())
        self.assertIn("Aún no hay partidas", self.pagina("/clasificacion"))
        self.assertIn("CafeQuiz", self.pagina("/"))
        self.jugar("Luna", 5)
        self.assertEqual(len(self.guardados()), 1)

    def test_P7_fallo_de_lectura_muestra_mensaje_sin_sobrescribir(self):
        self.ruta.write_text("{datos dañados", encoding="utf-8")
        html = self.jugar("Luna", 7)
        self.assertIn("La partida NO se guardó", html)
        self.assertNotIn("quedó guardada", html)
        self.assertEqual(self.ruta.read_text(encoding="utf-8"), "{datos dañados")
        self.assertIn("No se pudo leer", self.pagina("/clasificacion"))

    def test_P7_reintentar_guardado_funciona_al_corregir_el_archivo(self):
        self.ruta.write_text("{datos dañados", encoding="utf-8")
        self.jugar("Luna", 7)
        self.ruta.unlink()  # se corrige el problema
        html = self.enviar("/reintentar-guardado")
        self.assertIn("quedó guardada", html)
        self.assertEqual(len(self.guardados()), 1)


class PruebasAdicionales(BaseWeb):
    def test_partida_incompleta_no_se_registra(self):
        self.iniciar()
        for i in range(5):
            self.enviar("/responder", indice=i, opcion=BANCO[i].correcta)
            self.enviar("/siguiente", indice=i)
        self.assertFalse(self.ruta.exists())

    def test_se_muestra_si_acerto_o_fallo_y_se_bloquean_los_cambios(self):
        self.iniciar()
        html = self.enviar("/responder", indice=0, opcion=(BANCO[0].correcta + 1) % 4)
        self.assertIn("Incorrecto", html)
        self.assertIn(BANCO[0].opciones[BANCO[0].correcta], html)
        self.assertIn("<fieldset disabled>", html)

    def test_formulario_de_otra_pregunta_se_ignora(self):
        self.iniciar()
        self.enviar("/responder", indice=3, opcion=0)  # pestaña vieja
        self.assertIn("Confirmar respuesta", self.pagina("/pregunta"))

    def test_alias_con_html_se_escapa(self):
        html = self.iniciar("<b>hack</b>")
        self.assertNotIn("<b>hack</b>", html)

    def test_un_alias_puede_aparecer_varias_veces(self):
        self.jugar("Luna", 7)
        self.enviar("/nueva")
        self.jugar("Luna", 9)
        html = self.pagina("/clasificacion")
        self.assertEqual(html.count("Luna"), 2)


if __name__ == "__main__":
    unittest.main()
