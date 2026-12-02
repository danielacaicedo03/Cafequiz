"""Punto de entrada: python ejecutar.py  ->  http://127.0.0.1:5000"""

import argparse

from cafequiz.web import crear_app

if __name__ == "__main__":
    analizador = argparse.ArgumentParser(description="CafeQuiz, trivia de cultura cafetera")
    analizador.add_argument("--datos", help="ruta del archivo JSON de resultados (opcional)")
    analizador.add_argument("--puerto", type=int, default=5000)
    args = analizador.parse_args()
    crear_app(ruta_datos=args.datos).run(host="127.0.0.1", port=args.puerto, debug=False)

