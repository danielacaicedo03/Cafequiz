"""Persistencia de resultados en un archivo JSON (RF5).

Reglas de seguridad de los datos:
- Si el archivo no existe, el historial empieza vacio.
- Si existe pero no se puede leer, se lanza ErrorAlmacenamiento y NO se
  escribe nada: asi nunca se reemplaza un historial real por uno vacio.
- La escritura se hace en un archivo temporal que luego reemplaza al
  original, para no dejar el historial a medias si algo falla.
"""

import json
import os
from pathlib import Path

from .modelos import Resultado


class ErrorAlmacenamiento(Exception):
    """No se pudo leer o escribir el historial."""


class Almacen:
    def __init__(self, ruta):
        self.ruta = Path(ruta)

    def cargar(self):
        """Devuelve la lista de Resultado guardados (vacia si no hay archivo)."""
        if not self.ruta.exists():
            return []
        try:
            datos = json.loads(self.ruta.read_text(encoding="utf-8"))
            if not isinstance(datos, list):
                raise ValueError("el contenido no es una lista")
            return [
                Resultado(
                    numero=int(d["numero"]),
                    alias=str(d["alias"]),
                    aciertos=int(d["aciertos"]),
                    puntaje=int(d["puntaje"]),
                )
                for d in datos
            ]
        except (OSError, ValueError, KeyError, TypeError) as error:
            raise ErrorAlmacenamiento(
                f"No se pudo leer el historial de partidas ({self.ruta.name}): {error}"
            ) from error

    def guardar_partida(self, partida):
        """Agrega UNA entrada por partida terminada y la devuelve (RF5)."""
        if not partida.terminada:
            raise ValueError("Una partida incompleta no se registra.")
        if partida.guardada:
            raise ValueError("Esta partida ya fue guardada.")
        # Calcula el siguiente consecutivo a partir del historial existente para resolver empates
        resultados = self.cargar()  # si falla, no se escribe nada
        numero = max((r.numero for r in resultados), default=0) + 1
        nuevo = Resultado(numero, partida.alias, partida.aciertos, partida.puntaje)

        contenido = json.dumps(
            [r.a_dict() for r in resultados + [nuevo]], ensure_ascii=False, indent=2
        )
        temporal = self.ruta.with_name(self.ruta.name + ".tmp")
        try:
            self.ruta.parent.mkdir(parents=True, exist_ok=True)
            temporal.write_text(contenido, encoding="utf-8")
            os.replace(temporal, self.ruta)
        except OSError as error:
            raise ErrorAlmacenamiento(
                f"No se pudo guardar la partida: {error}"
            ) from error

        partida.guardada = True
        partida.numero_guardado = numero
        return nuevo
