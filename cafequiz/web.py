"""Interfaz web local (Flask). Solo recibe acciones y muestra pantallas;
las reglas del juego viven en modelos.py y los datos en almacenamiento.py.

El estado de la partida en curso se guarda en la sesion del navegador
(una persona a la vez). Cada accion es un formulario POST seguido de una
redireccion, de modo que recargar la pagina no repite la accion.
"""

import os
from pathlib import Path

from flask import Flask, flash, redirect, render_template, request, session, url_for

from .almacenamiento import Almacen, ErrorAlmacenamiento
from .modelos import (
    ALIAS_MAX,
    ALIAS_MIN,
    PUNTOS_POR_ACIERTO,
    AliasInvalido,
    Partida,
    PartidaError,
    mejores,
    validar_alias,
)
from .preguntas import BANCO

RUTA_POR_DEFECTO = Path(__file__).resolve().parent.parent / "datos" / "resultados.json"


def crear_app(ruta_datos=None, preguntas=None):
    app = Flask(__name__)
    app.secret_key = os.environ.get("CAFEQUIZ_SECRET", "cafequiz-clave-local")
    ruta = ruta_datos or os.environ.get("CAFEQUIZ_DATOS") or RUTA_POR_DEFECTO
    almacen = Almacen(ruta)
    banco = list(preguntas or BANCO)

    # --- ayudas -----------------------------------------------------
    def partida_en_curso():
        datos = session.get("partida")
        return Partida.desde_dict(datos, banco) if datos else None

    def guardar_en_sesion(partida):
        session["partida"] = partida.a_dict()

    def formulario_desactualizado(partida):
        """True si el formulario enviado es de otra pregunta (boton Atras,
        pestaña vieja o doble clic): en ese caso se ignora la accion."""
        try:
            return int(request.form.get("indice", "")) != partida.indice
        except ValueError:
            return True

    def intentar_guardar(partida):
        """Guarda la partida terminada una sola vez; anota el error si falla."""
        if not partida.terminada or partida.guardada:
            return
        try:
            almacen.guardar_partida(partida)
            session.pop("error_guardado", None)
        except ErrorAlmacenamiento as error:
            session["error_guardado"] = str(error)

    # --- pantallas --------------------------------------------------
    @app.get("/")
    def inicio():
        partida = partida_en_curso()
        en_curso = partida is not None and not partida.terminada
        return render_template(
            "inicio.html",
            alias=session.get("ultimo_alias", ""),
            alias_min=ALIAS_MIN,
            alias_max=ALIAS_MAX,
            en_curso=en_curso,
            total=len(banco),
        )

    @app.post("/iniciar")
    def iniciar():
        texto = request.form.get("alias", "")
        try:
            alias = validar_alias(texto)
        except AliasInvalido as error:
            flash(str(error))
            session["ultimo_alias"] = texto
            return redirect(url_for("inicio"))
        session["ultimo_alias"] = alias
        session.pop("error_guardado", None)
        guardar_en_sesion(Partida(alias, banco))
        return redirect(url_for("pregunta"))

    @app.get("/pregunta")
    def pregunta():
        partida = partida_en_curso()
        if partida is None:
            return redirect(url_for("inicio"))
        if partida.terminada:
            return redirect(url_for("resultado"))
        actual = partida.pregunta_actual
        elegida = partida.respuestas.get(actual.id)
        return render_template(
            "pregunta.html",
            partida=partida,
            pregunta=actual,
            numero=partida.indice + 1,
            respondida=elegida is not None,
            elegida=elegida,
            acerto=elegida is not None and actual.es_correcta(elegida),
            es_ultima=partida.indice == partida.total - 1,
        )

    @app.post("/responder")
    def responder():
        partida = partida_en_curso()
        if partida is None or partida.terminada:
            return redirect(url_for("inicio"))
        if formulario_desactualizado(partida):
            return redirect(url_for("pregunta"))
        texto = request.form.get("opcion")
        if texto is None:
            flash("Selecciona una opción antes de confirmar.")
            return redirect(url_for("pregunta"))
        try:
            partida.responder(int(texto))
        except (ValueError, PartidaError):
            flash("Opción inválida. Elige una de las cuatro respuestas.")
            return redirect(url_for("pregunta"))
        guardar_en_sesion(partida)
        return redirect(url_for("pregunta"))

    @app.post("/siguiente")
    def siguiente():
        partida = partida_en_curso()
        if partida is None:
            return redirect(url_for("inicio"))
        if partida.terminada or formulario_desactualizado(partida):
            return redirect(url_for("pregunta"))
        try:
            partida.avanzar()
        except PartidaError as error:
            flash(str(error))
            return redirect(url_for("pregunta"))
        intentar_guardar(partida)  # solo guarda si acaba de terminar
        guardar_en_sesion(partida)
        return redirect(url_for("pregunta"))

    @app.get("/resultado")
    def resultado():
        partida = partida_en_curso()
        if partida is None:
            return redirect(url_for("inicio"))
        if not partida.terminada:
            return redirect(url_for("pregunta"))
        return render_template(
            "resultado.html",
            partida=partida,
            maximo=partida.total * PUNTOS_POR_ACIERTO,
            error_guardado=session.get("error_guardado"),
        )

    @app.post("/reintentar-guardado")
    def reintentar_guardado():
        partida = partida_en_curso()
        if partida is None or not partida.terminada:
            return redirect(url_for("inicio"))
        intentar_guardar(partida)
        guardar_en_sesion(partida)
        return redirect(url_for("resultado"))

    @app.get("/clasificacion")
    def clasificacion():
        try:
            filas = mejores(almacen.cargar())
            error = None
        except ErrorAlmacenamiento as problema:
            filas, error = [], str(problema)
        return render_template("clasificacion.html", filas=filas, error=error)

    @app.post("/nueva")
    def nueva():
        session.pop("partida", None)
        session.pop("error_guardado", None)
        return redirect(url_for("inicio"))

    return app
