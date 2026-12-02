"""Banco de preguntas del tema elegido: cultura cafetera.

Cada pregunta tiene cuatro opciones y una sola correcta (indice 0 a 3).
Se guarda en una lista porque las preguntas se presentan en orden fijo
y se recorren por posicion.
"""

from .modelos import Pregunta

BANCO = [
    Pregunta(
        id=1,
        enunciado="¿Qué reconocimiento de la UNESCO recibió en 2011 la región cafetera de Colombia?",
        opciones=(
            "Paisaje Cultural Cafetero, Patrimonio Mundial",
            "Reserva de la Biosfera del Café",
            "Capital Mundial del Café",
            "Ruta Internacional del Grano",
        ),
        correcta=0,
    ),
    Pregunta(
        id=2,
        enunciado="¿Cuál es la especie de café más cultivada en el mundo?",
        opciones=(
            "Robusta",
            "Arábica",
            "Liberica",
            "Excelsa",
        ),
        correcta=1,
    ),
    Pregunta(
        id=3,
        enunciado="¿Cómo se llama el personaje que representa al caficultor colombiano en la publicidad del café de Colombia?",
        opciones=(
            "Pedro Cosecha",
            "Don Cafetero",
            "Juan Valdez",
            "Tomás Grano",
        ),
        correcta=2,
    ),
    Pregunta(
        id=4,
        enunciado="¿Cómo se llama el proceso de retirar la pulpa del fruto del café recién cosechado?",
        opciones=(
            "Tostado",
            "Molienda",
            "Catación",
            "Despulpado",
        ),
        correcta=3,
    ),
    Pregunta(
        id=5,
        enunciado="¿Cómo se llama la persona que evalúa el aroma y el sabor del café de forma profesional?",
        opciones=(
            "Catador",
            "Barista",
            "Tostador",
            "Cosechero",
        ),
        correcta=0,
    ),
    Pregunta(
        id=6,
        enunciado="¿Qué bebida se prepara con un espresso y un toque de leche espumada encima?",
        opciones=(
            "Ristretto",
            "Macchiato",
            "Affogato",
            "Doppio",
        ),
        correcta=1,
    ),
    Pregunta(
        id=7,
        enunciado="Según la leyenda del pastor Kaldi, ¿en qué país se descubrieron las propiedades del café?",
        opciones=(
            "Brasil",
            "Colombia",
            "Etiopía",
            "Vietnam",
        ),
        correcta=2,
    ),
    Pregunta(
        id=8,
        enunciado="¿Qué país es el mayor productor de café del mundo?",
        opciones=(
            "Colombia",
            "Etiopía",
            "Vietnam",
            "Brasil",
        ),
        correcta=3,
    ),
    Pregunta(
        id=9,
        enunciado="En Colombia, ¿cómo se le llama popularmente al café negro servido en pocillo pequeño?",
        opciones=(
            "Tinto",
            "Perico",
            "Pintado",
            "Carajillo",
        ),
        correcta=0,
    ),
    Pregunta(
        id=10,
        enunciado="¿Qué tipo de molienda se recomienda para preparar espresso?",
        opciones=(
            "Muy gruesa",
            "Fina",
            "Gruesa",
            "Media",
        ),
        correcta=1,
    ),
]
