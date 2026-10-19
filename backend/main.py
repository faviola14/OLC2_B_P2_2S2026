import os
import time
import traceback

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

from parser import parsear
from dot import generar_dot, renderizar_png
from entorno import Entorno
from errores import ListaErrores
from tabla_simbolos import TablaSimbolos
from consola import Consola
from lexer import reporte

from generadorARM import GeneradorARM64
from ensamblar import compilar_texto_asm
from interprete import Interprete

app = Flask(__name__)
CORS(app)

REPORTES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "reportes")
os.makedirs(REPORTES_DIR, exist_ok=True)

COMPARAR_CON_INTERPRETE = os.environ.get("COMPARAR", "0") == "1"

def titulo(texto):
    print(f"\n=== {texto} ===")

def lista_de(errores):
    return [{"tipo": e["tipo"], "descripcion": e["descripcion"], "linea": e["linea"], "columna": e["columna"]}
            for e in getattr(errores, "errores", [])]


@app.route("/reportes/<path:nombre_archivo>")
def servir_reporte(nombre_archivo):
    return send_from_directory(REPORTES_DIR, nombre_archivo)

@app.route("/", methods=["GET"])
def inicio():
    return jsonify({"ok": True, "mensaje": "Backend Python funcionando"})

@app.route("/analizar", methods=["POST"])
def analizar():
    try:
        datos = request.get_json(silent=True)
        if not datos or "codigo" not in datos:
            return jsonify({"ok": False, "consola": "", "codigoARM": "", "errores": [{"tipo": "Entrada", "descripcion": "No se recibió código.", "linea": 0, "columna": 0}], "htmlErrores": ""}), 400
        codigo = datos["codigo"]

        titulo("CÓDIGO RECIBIDO")
        print(codigo)

        errores = ListaErrores()
        tabla = TablaSimbolos()

        titulo("ANÁLISIS")
        reporte(codigo, errores) 
        arbol = parsear(codigo, errores)
        errores_previos = lista_de(errores)

        if arbol is None:
            print("No se pudo construir el AST. Se detiene aquí.")
            titulo("ERRORES")
            errores.imprimir()
            errores.generar_reporte_html()
            return jsonify({"ok": False, "consola": "", "codigoARM": "", "errores": lista_de(errores), "htmlErrores": ""})
        print("AST construido.")

        asm, salida_qemu, tiempo, resultado = "", "", 0.0, None
        if not errores_previos:
            gen = GeneradorARM64(errores, tabla)
            asm = gen.generar(arbol) or ""
            if asm:
                ruta_asm = os.path.join(REPORTES_DIR, "salida.s")
                with open(ruta_asm, "w", encoding="utf-8") as f:
                    f.write(asm)
                inicio = time.time()
                resultado = compilar_texto_asm(asm)
                tiempo = round(time.time() - inicio, 4)
                salida_qemu = resultado["salida"]

        titulo("CÓDIGO ARM64 GENERADO")
        if asm:
            print(asm)
            print(f"Escrito en: {os.path.join(REPORTES_DIR, 'salida.s')}")
        else:
            print("(no se generó código: hay errores léxicos/sintácticos o falta 'main')")

        titulo("ENSAMBLADO, ENLACE Y EJECUCIÓN (QEMU)")
        if resultado is not None:
            print(f"etapa: {resultado['etapa']} | código de retorno: "
                    f"{resultado['codigo']} | tiempo: {tiempo} s")
        else:
            print("(no se ejecutó)")

        titulo("SALIDA DEL PROGRAMA")
        print(salida_qemu, end="" if salida_qemu.endswith("\n") or not salida_qemu else "\n")

        titulo("ERRORES SEMÁNTICOS")
        errores.imprimir()

        titulo("TABLA DE SÍMBOLOS")
        tabla.imprimir()

        errores.generar_reporte_html()
        tabla.generar_reporte_html()
        titulo("REPORTE HTML")
        print(f"Escritos en: {REPORTES_DIR}")
        for nombre in sorted(os.listdir(REPORTES_DIR)):
            if nombre.endswith(".html"):
                print(f"  - {nombre}")

        texto_dot = generar_dot(arbol)
        salida_dot = os.path.join(REPORTES_DIR, "ast.dot")
        with open(salida_dot, "w", encoding="utf-8") as f:
            f.write(texto_dot)

        titulo("AST")
        print(f"Texto DOT escrito en: {salida_dot}")
        salida_png = renderizar_png(texto_dot, os.path.join(REPORTES_DIR, "ast.png"))
        if salida_png:
            print(f"PNG renderizado en:  {os.path.abspath(salida_png)}")
        else:
            print("No se encontró el programa 'dot' del sistema " 
                    "(instálenlo con: sudo apt install graphviz).")
            print("Mientras tanto, peguen el contenido de ast.dot en "
                    "https://dreampuf.github.io/GraphvizOnline/")

        if COMPARAR_CON_INTERPRETE and not errores_previos:
            titulo("SALIDA DEL INTÉRPRETE (referencia)")
            try:
                consola_ref = Consola()
                Interprete(Entorno(), ListaErrores(), TablaSimbolos(), consola_ref).visitar(arbol)
                print(str(consola_ref.obtener()))
            except Exception as e:
                print(f"[El intérprete se detuvo] {type(e).__name__}: {e}")

        lista_errores = lista_de(errores)
        return jsonify({ "ok": not lista_errores, "consola": salida_qemu, "errores": lista_errores, "htmlErrores": "", "codigoARM": asm, "tiempo": tiempo,
        })
    except Exception as e:
        traceback.print_exc()
        return jsonify({"ok": False, "consola": "", "codigoARM": "", "errores": [{"tipo": "Interno", "descripcion": str(e), "linea": 0, "columna": 0}], "htmlErrores": ""}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=3000, debug=True)