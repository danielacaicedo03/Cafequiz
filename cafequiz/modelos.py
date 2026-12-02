"""Modelos del dominio y reglas del juego.

Este modulo no conoce ni la interfaz web ni el almacenamiento, por eso
se puede probar sin abrir el navegador.
"""

from dataclasses import dataclass

PUNTOS_POR_ACIERTO = 10
ALIAS_MIN = 2
ALIAS_MAX = 20
OPCIONES_POR_PREGUNTA = 4


class AliasInvalido(ValueError):
    """El alias no cumple las reglas (RF1)."""


class PartidaError(Exception):
    """Operacion no permitida en el estado actual de la partida."""


def validar_alias(alias):
    """Quita espacios al inicio y al final y valida la longitud (RF1).

    Devuelve el alias limpio o lanza AliasInvalido con un mensaje claro.
    """
    limpio = (alias or "").strip()
    if not limpio:
        raise AliasInvalido("Escribe un alias para empezar; no puede estar vacío.")
    if len(limpio) < ALIAS_MIN or len(limpio) > ALIAS_MAX:
        raise AliasInvalido(
            f"El alias debe tener entre {ALIAS_MIN} y {ALIAS_MAX} caracteres."
        )
    return limpio


@dataclass(frozen=True)
class Pregunta:
    """Una pregunta con cuatro opciones y una unica respuesta correcta."""

    id: int
    enunciado: str
    opciones: tuple
    correcta: int  # posicion (0 a 3) de la opcion correcta

    def __post_init__(self):
        if len(self.opciones) != OPCIONES_POR_PREGUNTA:
            raise ValueError("Cada pregunta debe tener exactamente cuatro opciones.")
        if not 0 <= self.correcta < OPCIONES_POR_PREGUNTA:
            raise ValueError("La opción correcta debe estar entre 0 y 3.")

    def es_correcta(self, opcion):
        return opcion == self.correcta


@dataclass(frozen=True)
class Resultado:
    """Registro de una partida terminada (lo que se guarda en disco)."""

    numero: int  # consecutivo; permite resolver empates
    alias: str
    aciertos: int
    puntaje: int

    def a_dict(self):
        return {
            "numero": self.numero,
            "alias": self.alias,
            "aciertos": self.aciertos,
            "puntaje": self.puntaje,
        }


class Partida:
    """Estado de una partida: preguntas, respuestas dadas y avance.

    Aciertos, errores y puntaje se calculan siempre a partir de las
    respuestas registradas (RF4), nunca se guardan como contadores
    independientes que puedan desincronizarse.
    """

    def __init__(self, alias, preguntas):
        self.alias = validar_alias(alias)
        self.preguntas = list(preguntas)
        self.indice = 0  # posicion de la pregunta actual
        self.respuestas = {}  # id de pregunta -> opcion elegida
        self.guardada = False  # evita guardar dos veces la misma partida
        self.numero_guardado = None

    # --- estado -----------------------------------------------------
    @property
    def total(self):
        return len(self.preguntas)

    @property
    def terminada(self):
        return self.indice >= self.total

    @property
    def pregunta_actual(self):
        return None if self.terminada else self.preguntas[self.indice]

    @property
    def respondida_actual(self):
        actual = self.pregunta_actual
        return actual is not None and actual.id in self.respuestas

    @property
    def aciertos(self):
        return sum(
            1
            for p in self.preguntas
            if p.id in self.respuestas and p.es_correcta(self.respuestas[p.id])
        )

    @property
    def errores(self):
        return len(self.respuestas) - self.aciertos

    @property
    def puntaje(self):
        return self.aciertos * PUNTOS_POR_ACIERTO

    # --- acciones ---------------------------------------------------
    def responder(self, opcion):
        """Registra la respuesta de la pregunta actual (RF3).

        Cada pregunta se evalua una sola vez: si ya fue respondida, no
        cambia nada y se devuelve el resultado de la primera respuesta
        (asi un doble clic en Confirmar no suma dos veces).
        Devuelve True si la respuesta registrada es correcta.
        """
        if self.terminada:
            raise PartidaError("La partida ya terminó.")
        if not isinstance(opcion, int) or not 0 <= opcion < OPCIONES_POR_PREGUNTA:
            raise ValueError("Opción inválida.")
        actual = self.pregunta_actual
        if actual.id not in self.respuestas:
            self.respuestas[actual.id] = opcion
        return actual.es_correcta(self.respuestas[actual.id])

    def avanzar(self):
        """Pasa a la siguiente pregunta; exige haber respondido la actual."""
        if self.terminada:
            raise PartidaError("La partida ya terminó.")
        if not self.respondida_actual:
            raise PartidaError("Primero confirma una respuesta.")
        self.indice += 1

    # --- serializacion (para guardar el estado en la sesion web) -----
    def a_dict(self):
        return {
            "alias": self.alias,
            "indice": self.indice,
            "respuestas": {str(k): v for k, v in self.respuestas.items()},
            "guardada": self.guardada,
            "numero_guardado": self.numero_guardado,
        }

    @classmethod
    def desde_dict(cls, datos, preguntas):
        partida = cls(datos["alias"], preguntas)
        partida.indice = int(datos["indice"])
        partida.respuestas = {int(k): int(v) for k, v in datos["respuestas"].items()}
        partida.guardada = bool(datos["guardada"])
        partida.numero_guardado = datos.get("numero_guardado")
        return partida


def mejores(resultados, cantidad=5):
    """Clasificacion (RF6): mayor puntaje primero; en empate, la registrada antes."""
    return sorted(resultados, key=lambda r: (-r.puntaje, r.numero))[:cantidad]
