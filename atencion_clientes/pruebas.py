"""
Pruebas del asistente: corre 5 mensajes de ejemplo y muestra la categoría y la respuesta.

Autor: Cesar X. Diaz

Uso:
    python pruebas.py
"""

import sys

import asistente

# (mensaje, contrato con el que se prueba)
CASOS = [
    ("¿Cuándo me instalan?", "SOL-1003"),
    ("Mi inversor marca error", "SOL-1005"),
    ("¿Por qué mi recibo sigue alto?", "SOL-1004"),
    ("Quiero cancelar, pésimo servicio", "SOL-1007"),
    ("¿Venden calentadores solares?", ""),
]


def main():
    print(f"Modelo: {asistente.MODELO}\n")
    total = {"entrada": 0, "salida": 0}

    for numero, (mensaje, contrato) in enumerate(CASOS, start=1):
        print("=" * 70)
        print(f"Prueba {numero}: {mensaje}   (contrato: {contrato or 'sin contrato'})")
        print("-" * 70)
        try:
            resultado = asistente.responder(mensaje, contrato)
        except asistente.ErrorAsistente as error:
            print(f"[!] {error}")
            sys.exit(1)

        print(f"Categoría: {resultado['categoria']}")
        print(f"Escalado a asesor humano: {'sí' if resultado['escalado'] else 'no'}")
        print(f"Respuesta: {resultado['respuesta']}")
        print(f"Tokens: {resultado['tokens']['entrada']} de entrada + {resultado['tokens']['salida']} de salida")
        total = asistente.sumar_tokens(total, resultado["tokens"])

    print("=" * 70)
    print(f"Total de tokens: {total['entrada']} de entrada + {total['salida']} de salida")
    costo = asistente.costo_estimado_usd(total)
    if costo is not None:
        print(f"Costo aproximado de las 5 pruebas: ${costo:.5f} USD (${costo / len(CASOS):.5f} USD por conversación)")
    else:
        print("Costo: no hay precio registrado para este modelo (ver PRECIOS_USD_POR_MILLON en asistente.py)")


if __name__ == "__main__":
    main()
