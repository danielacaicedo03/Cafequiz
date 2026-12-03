# CafeQuiz — Reto Quiz Proyecto final de Lenguajes de Programación

Trivia de **cultura cafetera**: diez preguntas, cuatro opciones cada una, 10 puntos por acierto,
historial guardado en disco y clasificación con las cinco mejores partidas.

- **Lenguaje:** Python 3.9 o superior
- **Interfaz:** aplicación web local con Flask (se abre en el navegador del computador)
- **Datos:** archivo JSON local
- **Repositorio:** https://github.com/danielacaicedo03/Cafequiz.git

## Integrantes y aportes

| Integrante | Aporte principal |
| --- | --- |
| `Daniela Caicedo Zúñiga` | `Control de versiones y pruebas manuales: creé y administré el repositorio en GitHub, y ejecuté las pruebas P1 a P7 en el navegador con capturas como evidencia.` |
| `Heidy Daniela Hoyos Castro` | ``Persistencia JSON y clasificación: revisión y documentación de almacenamiento.py y tests/test_almacenamiento.py (guardado de partidas terminadas, control de duplicados/incompletas, consecutivo para empates y manejo seguro de errores).` |
| `[Nombre 3]` | `[por ejemplo: interfaz web, estilos y prueba con compañero]` |

> Si programaron juntos en una sesión, anótenlo aquí con los nombres de quienes participaron.

## Instalación y ejecución

```bash
# 1) Descomprimir el ZIP y entrar a la carpeta del proyecto
cd cafequiz

# 2) (Opcional) entorno virtual
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate     # macOS / Linux

# 3) Instalar la única dependencia
pip install -r requirements.txt

# 4) Ejecutar
python ejecutar.py
```

Abrir <http://127.0.0.1:5000> en el navegador. Para detener el programa: `Ctrl + C` en la terminal.
Opcional: `python ejecutar.py --datos otra_ruta.json` usa otro archivo de resultados
(útil para probar con un historial vacío).

## Cómo ejecutar las pruebas

```bash
python -m unittest discover -s tests -v
```

No hace falta instalar nada más (usa `unittest`, incluido en Python). Las pruebas no abren ventanas ni
navegador. Resultado de la última ejecución: **38 pruebas, todas correctas (OK)**.

| Archivo | Contenido |
| --- | --- |
| `tests/test_logica.py` | **U1, U2 y U3** (clase `PruebasObligatorias`), validación de alias, puntajes 0/70/100, desempates de la clasificación. |
| `tests/test_almacenamiento.py` | Guardado único, consecutivo, recuperación al reabrir, partida incompleta, archivo dañado sin sobrescribir. |
| `tests/test_web.py` | Recorre la aplicación como un usuario y reproduce **P1 a P7**. |

## Dónde se guardan los datos

En `datos/resultados.json` (se crea al terminar la primera partida; si no existe, el historial empieza
vacío). Cada registro tiene: `numero` (consecutivo), `alias`, `aciertos` y `puntaje`. Para recuperar los
resultados basta con volver a abrir la aplicación: se leen del archivo. El archivo está en `.gitignore`
para no subir partidas de prueba al repositorio.

Si el archivo no se puede leer, la aplicación muestra el problema, **no anuncia un guardado exitoso y no
sobrescribe** el historial con uno vacío. La escritura usa un archivo temporal que reemplaza al original,
para no dejarlo a medias.

## Resultados de las pruebas P1 a P7

"Obtenido" se verificó con las pruebas automáticas de `tests/test_web.py` (una prueba por fila). La última
columna es para que el equipo repita la prueba a mano en el navegador antes de la sustentación.

| ID | Acción o entrada | Resultado esperado | Obtenido | Repetida a mano |
| --- | --- | --- | --- | --- |
| P1 | Iniciar con alias vacío o solo espacios | No inicia; pide un alias válido | Coincide | ☐ |
| P2 | Avanzar sin seleccionar; responder bien y pulsar Confirmar varias veces | No avanza sin selección; suma solo 10 puntos | Coincide | ☐ |
| P3 | Terminar con 7 correctas y 3 incorrectas | 7 aciertos, 3 errores, 70 puntos; un registro | Coincide | ☐ |
| P4 | Jugar de nuevo y fallar todo | Empieza de cero, 0 puntos; la anterior se conserva | Coincide | ☐ |
| P5 | Partidas de 50, 90, 90, 20, 80 y 100; reiniciar | Aparecen 100, 90, 90, 80, 50; en el empate va primero la registrada antes | Coincide | ☐ |
| P6 | Copia del proyecto sin historial | Abre sin error y guarda la primera partida | Coincide | ☐ |
| P7 | Provocar fallo de lectura o guardado | Mensaje comprensible; no anuncia éxito ni sobrescribe | Coincide | ☐ |

Para repetir **P5, P6 y P7** a mano: `python ejecutar.py --datos prueba.json` (archivo nuevo = historial
vacío); para P7, escribir texto cualquiera dentro de `prueba.json` y jugar una partida.

### Prueba con un compañero

- **Dificultad observada:** `[completar: qué le costó entender a la persona que jugó sin instrucciones]`
- **Mejora realizada:** `[completar: qué cambiaron en consecuencia]`
- **Teclado:** se puede jugar sin ratón: `Tab` entre controles, teclas `1` a `4` o flechas para elegir,
  `Enter` para confirmar. Hay un enlace "Saltar al contenido" y el foco siempre es visible.
- **Ventana estrecha:** el diseño se adapta (la tabla de clasificación se desplaza si no cabe).

## Organización del código

```
cafequiz/
├── ejecutar.py                # punto de entrada
├── cafequiz/
│   ├── modelos.py             # LÓGICA: Pregunta, Partida, Resultado, validar_alias, mejores
│   ├── preguntas.py           # BANCO: lista con las 10 preguntas
│   ├── almacenamiento.py      # DATOS: lectura y escritura del JSON
│   ├── web.py                 # INTERFAZ: rutas Flask (recibe acciones, muestra pantallas)
│   ├── templates/ y static/   # HTML y CSS
├── tests/                     # pruebas automáticas
└── datos/                     # resultados.json (se genera al jugar)
```

## Paradigma y estructuras de datos

**Paradigma.** Programación **orientada a objetos** para el dominio: `Pregunta` (datos y `es_correcta`),
`Partida` (estado y comportamiento: `responder`, `avanzar`, `aciertos`, `puntaje`) y `Resultado`
(registro guardado). Las operaciones sueltas (validar alias, ordenar la clasificación) son funciones
simples, al estilo **procedural**. La interfaz web es **orientada a eventos**: cada botón envía una
petición (`POST`) a una ruta que ejecuta la acción y redirige a la pantalla siguiente.

**Estructuras.**
- **Lista** de objetos `Pregunta` (`BANCO`): el orden es fijo y se recorre por posición.
- **Tupla** para las cuatro opciones: no debe cambiar después de crear la pregunta.
- **Diccionario** `respuestas` (`id de pregunta → opción elegida`): permite saber en O(1) si una pregunta ya
  fue respondida, que es lo que impide contar dos veces un doble clic (RF3). Aciertos, errores y puntaje se
  **calculan** desde ese diccionario, así nunca quedan desincronizados (RF4).
- **Lista de `Resultado`** para el historial y `sorted` con la clave `(-puntaje, numero)` para la
  clasificación: mayor puntaje primero y, en empate, el consecutivo menor (la registrada antes).

**Recorrido de una acción (para la sustentación).** El usuario pulsa *Confirmar* → el navegador envía
`POST /responder` → `web.py` reconstruye la `Partida` desde la sesión → llama a `partida.responder(opción)`
→ se guarda el estado → redirección a `GET /pregunta`, que muestra acierto o error. Al pulsar *Ver
resultado* sobre la última pregunta, `partida.avanzar()` la marca como terminada y `Almacen.guardar_partida`
agrega **un** registro al JSON y marca la partida como guardada.

## Control de versiones

Se usó Git desde el inicio, con commits por etapa (preguntas, lógica, pruebas, persistencia, interfaz,
pruebas de la interfaz, documentación). Ver el historial con `git log --oneline`.
