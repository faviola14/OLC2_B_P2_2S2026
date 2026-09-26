import sys
import os

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

from parser import parsear
from dot import generar_dot, renderizar_png
from entorno import Entorno
from errores import ListaErrores
from tabla_simbolos import TablaSimbolos
from consola import Consola
from lexer import reporte

    
app = Flask(__name__) 
CORS(app)

REPORTES_DIR = os.path.join(os.path.dirname(__file__), "reportes")


@app.route("/reportes/<path:nombre_archivo>")
def servir_reporte(nombre_archivo):
    return send_from_directory(REPORTES_DIR, nombre_archivo)

@app.route("/", methods=["GET"]) 
def inicio(): return jsonify({  "ok": True, 
                                "mensaje": "Backend Python funcionando" })

@app.route("/analizar", methods=["POST"]) 
def analizar(): 
        try: 
            datos = request.get_json() 
            if not datos or "codigo" not in datos: 
                return jsonify({ "ok": False, "consola": "", "errores": [ { "tipo": "Entrada", "descripcion": "No se recibió código." } ], "htmlErrores": "" }), 400 
            codigo = datos["codigo"]
            print("=== ANÁLISIS ===")
            entorno = Entorno() 
            errores = ListaErrores() 
            tabla = TablaSimbolos()
            consola = Consola()
            arbol = parsear(codigo,errores) 
            if arbol is None: 
                print("No se pudo construir el AST. Se detiene aquí.")
                return jsonify({ "ok": False, "consola": "", "errores": [], "htmlErrores": "" })
            print("AST construido.")
            
            print("\n=== SALIDA DEL PROGRAMA ===")
            arbol.ejecutar( entorno, errores, tabla, consola )
            reporte(codigo,errores)
            lista_errores = [] 

            if hasattr(errores, "errores"): 
                for error in errores.errores: 
                    lista_errores.append({ "tipo": error["tipo"], "descripcion": error["descripcion"], "linea": error["linea"], "columna": error["columna"] })
            print("\n=== ERRORES SEMÁNTICOS ===")
            errores.imprimir()

            print("\n=== TABLA DE SÍMBOLOS ===")
            tabla.imprimir()

            texto_dot = generar_dot(arbol)
            
            salida_dot = "reportes/ast.dot"
            with open(salida_dot, 'w', encoding='utf-8') as archivo:
                archivo.write(texto_dot)
            
            print("\n=== AST ===")
            print(f"Texto DOT escrito en: {os.path.abspath(salida_dot)}")
            
            salida_png = renderizar_png(texto_dot, "reportes/ast.png")
            if salida_png:
                print(f"PNG renderizado en:  {os.path.abspath(salida_png)}")
            else:
                print("No se encontró el programa 'dot' del sistema ")
                print("Mientras tanto, peguen el contenido de ast.dot en ")
            
            errores.generar_reporte_html()
            tabla.generar_reporte_html()
            #tabla_tokens.generar_reporte_html()

            return jsonify({ "ok": True, "consola": consola.obtener(), "errores": lista_errores, "htmlErrores": "", "codigoARM": '''CODIGO ARM''' }) 
        except Exception as e: 
            print(f"\n[El intérprete se detuvo] {type(e).__name__}: {e}")
            print("ERROR DEL BACKEND:") 
            print(e) 
            return jsonify({ "ok": False, "consola": "", "errores": [ { "tipo": "Interno", "descripcion": str(e) } ], "htmlErrores": "" }), 500
        
    

if __name__ == "__main__": 
    app.run( host="0.0.0.0", port=3000, debug=True )