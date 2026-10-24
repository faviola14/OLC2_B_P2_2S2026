# Manual Técnico
## Gramática formal de OxigenScript
```bnf
<programa> ::= <elementos>

<elementos> ::= <elementos> <elemento>
              | <error> LLAVEDER
              | <empty>

<elemento> ::= <funcion>
             | <struct>

<funcion> ::= FUNCION IDENTIFICADOR PARENTESISIZQ <parametros> PARENTESISDER <retorno> <bloque>
            | FUNCION MAIN PARENTESISIZQ <parametros> PARENTESISDER <retorno> <bloque>

<parametros> ::= <listaparametros>
               | <empty>

<listaparametros> ::= <parametro>
                    | <parametro> COMA <listaparametros>

<parametro> ::= IDENTIFICADOR DOSPUNTOS <tipot>

<retorno> ::= FLECHA <tipot>
            | <empty>

<llamadafuncion> ::= IDENTIFICADOR PARENTESISIZQ <argumentos> PARENTESISDER

<argumentos> ::= <expresion>
               | <expresion> COMA <argumentos>
               | <empty>

<bloque> ::= LLAVEIZQ <instrucciones> LLAVEDER
           | LLAVEIZQ LLAVEDER

<instrucciones> ::= <instruccion> <instrucciones>
                  | <instruccion>

<instruccion> ::= <variable> PUNTOYCOMA
                | <arreglo> PUNTOYCOMA
                | <if>
                | <match>
                | <asignacioncampo> PUNTOYCOMA
                | <asignacion> PUNTOYCOMA
                | <operadoresasignacion> PUNTOYCOMA
                | <llamadafuncion> PUNTOYCOMA
                | <expresion> PUNTOYCOMA
                | <slicecompleto> PUNTOYCOMA
                | <print> PUNTOYCOMA
                | <asignacionindexada> PUNTOYCOMA
                | <loop>
                | <while>
                | <dowhile>
                | <break> PUNTOYCOMA
                | <continue> PUNTOYCOMA
                | <return> PUNTOYCOMA
                | <bloque>
                | error PUNTOYCOMA

<instruccionesmatch> ::= <instruccionmatch> <instruccionesmatch>
                        | <instruccionmatch>

<instruccionmatch> ::= <variable>
                      | <arreglo>
                      | <if>
                      | <match>
                      | <asignacion>
                      | <operadoresasignacion>
                      | <llamadafuncion>
                      | <expresion>
                      | <asignacionindexada>
                      | <slicecompleto>
                      | <asignacioncampo>
                      | <print>
                      | <loop>
                      | <while>
                      | <dowhile>
                      | <break>
                      | <continue>
                      | <return>
                      | <bloque>

<variable> ::= LET MUT IDENTIFICADOR <inicializacion>
             | LET IDENTIFICADOR <inicializacion>
             | LET MUT IDENTIFICADOR
             | LET IDENTIFICADOR

<inicializacion> ::= DOSPUNTOS <tipot> IGUAL <expresion>
                   | IGUAL <expresion>
                   | DOSPUNTOS <tipot>
                   | IGUAL <estructura>

<tipot> ::= TIPO
          | <arreglotipo>
          | IDENTIFICADOR

<arreglo> ::= LET IDENTIFICADOR DOSPUNTOS <arreglotipo> IGUAL <arregloasignacion>
            | LET MUT IDENTIFICADOR DOSPUNTOS <arreglotipo> IGUAL <arregloasignacion>
            | LET MUT IDENTIFICADOR IGUAL <arregloasignacion>
            | LET IDENTIFICADOR IGUAL <arregloasignacion>
            | LET IDENTIFICADOR DOSPUNTOS <arreglotipo> IGUAL <llamadafuncion>
            | LET MUT IDENTIFICADOR DOSPUNTOS <arreglotipo> IGUAL <llamadafuncion>

<arreglotipo> ::= CORCHETEIZQ <tipot> PUNTOYCOMA <expresion> CORCHETEDER

<arregloasignacion> ::= CORCHETEIZQ <lista> CORCHETEDER
                      | CORCHETEIZQ <expresion> PUNTOYCOMA ENTERO CORCHETEDER

<indexado> ::= IDENTIFICADOR CORCHETEIZQ <expresion> CORCHETEDER
             | <indexado> CORCHETEIZQ <expresion> CORCHETEDER

<slicecompleto> ::= LET IDENTIFICADOR IGUAL <slice>

<slice> ::= IGRIEGA IDENTIFICADOR CORCHETEIZQ <expresion> PUNTO PUNTO <expresion> CORCHETEDER

<asignacion> ::= IDENTIFICADOR IGUAL <expresion>

<asignacionindexada> ::= <indexado> IGUAL <expresion>

<expresion> ::= <literal>
              | IDENTIFICADOR
              | <arregloasignacion>
              | <llamadafuncion>
              | <indexado>
              | PARENTESISIZQ <expresion> PARENTESISDER
              | <expresion> MAS <expresion>
              | <expresion> MENOS <expresion>
              | <expresion> ASTERISCO <expresion>
              | <expresion> BARRA <expresion>
              | <expresion> MOD <expresion>
              | <expresion> MAYOR <expresion>
              | <expresion> MENOR <expresion>
              | <expresion> MAYORIGUAL <expresion>
              | <expresion> MENORIGUAL <expresion>
              | <expresion> IGUALIGUAL <expresion>
              | <expresion> DIFERENTEIGUAL <expresion>
              | <expresion> AND <expresion>
              | <expresion> OR <expresion>
              | <expresion> PUNTO IDENTIFICADOR PARENTESISIZQ <argumentos> PARENTESISDER
              | <expresion> PUNTO IDENTIFICADOR
              | MENOS <expresion>
              | DIFERENTE <expresion>

<literal> ::= ENTERO
            | FLOAT
            | STRING
            | RAW_STRING
            | TRUE
            | CHAR
            | FALSE

<expresionlista> ::= <expresion>
                   | <expresion> COMA <expresionlista>

<print> ::= PRINTLN PARENTESISIZQ STRING COMA <argumentos> PARENTESISDER
          | PRINTLN PARENTESISIZQ STRING PARENTESISDER
          | <printvariable>

<printvariable> ::= PRINTLN PARENTESISIZQ <expresion> PARENTESISDER

<if> ::= IF <expresion> <bloque> <elses>

<elses> ::= ELSE IF <expresion> <bloque> <elses>
          | ELSE <bloque>
          | <empty>

<match> ::= MATCH <expresion> LLAVEIZQ <opcionesmatch> LLAVEDER

<opcionesmatch> ::= <opcionesmatch> <opcionmatch>
                  | <opcionmatch>

<opcionmatch> ::= ENTERO FLECHADOBLE <instruccionesmatch> COMA
                | GUIONBAJO FLECHADOBLE <instruccionesmatch> COMA

<loop> ::= <tag> DOSPUNTOS LOOP <bloque>
         | LOOP <bloque>

<tag> ::= COMILLA IDENTIFICADOR

<while> ::= WHILE <expresion> <bloque>

<dowhile> ::= LOOP <bloque> WHILE <expresion>

<break> ::= BREAK
          | BREAK <tag>

<continue> ::= CONTINUE
            | CONTINUE <tag>

<return> ::= RETURN
           | RETURN <expresion>

<lista> ::= <expresionlista>
          | <empty>

<estructura> ::= IDENTIFICADOR LLAVEIZQ <camposvarios> LLAVEDER

<struct> ::= STRUCT IDENTIFICADOR LLAVEIZQ <campos> LLAVEDER

<campos> ::= <campo> COMA <campos>
           | <campo> COMA
           | <campo>

<campo> ::= IDENTIFICADOR DOSPUNTOS <tipot>

<camposvarios> ::= <campovalor> COMA <camposvarios>
                 | <campovalor> COMA
                 | <campovalor>

<campovalor> ::= IDENTIFICADOR DOSPUNTOS <expresion>
               | IDENTIFICADOR DOSPUNTOS <estructura>

<operadoresasignacion> ::= IDENTIFICADOR MASIGUAL <expresion>
                         | IDENTIFICADOR MENOSIGUAL <expresion>
                         | IDENTIFICADOR ASTERISCOIGUAL <expresion>
                         | IDENTIFICADOR BARRAIGUAL <expresion>
                         | IDENTIFICADOR MODIGUAL <expresion>

<asignacioncampo> ::= <expresion> PUNTO IDENTIFICADOR IGUAL <expresion>

<empty> ::= ε
```

## Métodos utilizados para generar código a bajo nivel.

### Definición de reglas léxicas en el lexer.
En este método se detallan las reglas para aceptar un conjunto de carácteres como un lexema.
```
def t_CHAR(t):
    r"'([^'\\\n]|\\.)'"
    t.value = t.value[1:-1]
    return t
```

### analizartokens()
En este método se recibe el código para analizarlo lexicamente y se registran los tokens obtenidos.
```
def analizartokens(codigo):
    tabla_tokens = TablaTokens()
    lexer.lineno = 1
    lexer.input(codigo)
    for tok in lexer:
        columna = encontrar_columna(codigo, tok.lexpos)
        tabla_tokens.registrar(tok.type, str(tok.value), tok.lineno, columna)
    tabla_tokens.generar_reporte_html()
```

### Definición de Gramática en el parser.
En este método se define la gramática y se llama a la calse del AST correspondiente y luego se agrega al AST.
```
def p_programa(p):
    'programa : elementos'
    linea, columna = posicion(p, 1)
    p[0] = Programa("",p[1], linea, columna,)
```

### parsear()
En este método se recibe el texto a analizar sintácticamente y devuelve un ast.
```
def parsear(texto, errores):
    configurarerrores(errores)
    from lexer import lexer
    lexer.lineno = 1
    resultado = parser.parse(texto, lexer=lexer)
    limpiarerrores()
    return resultado
```
### _init_()
Con este método se inicializan todas las clases que se utilizaran para ejecutar el código ingresado y también en este se inicializan todas las variables y elementos de la clase.
```
def __init__(self, elementos, linea, columna):
        super().__init__(linea, columna)
        self.elementos = elementos 
```


### formatear()
En este método se le da formato a todo lo que se imprimira en pantalla y el usuario podrá visualizar.
```
def formatear(valor, dentro_de_lista=False):
    if isinstance(valor, bool):
        return 'true' if valor else 'false'
    if isinstance(valor, list):
        return '[' + ', '.join(formatear(elemento, dentro_de_lista=True) for elemento in valor) + ']'
    if isinstance(valor, str) and dentro_de_lista:
        return f'"{valor}"'
    return str(valor)
```

### registrar()
Con este método se registran tokens, errores y símbolos del código ingresado.
```
    def registrar(self, nombre, categoria, tipo, ambito, linea, valor):
        self.filas.append({
            'nombre': nombre,
            'categoria': categoria,
            'tipo': tipo,
            'ambito': ambito,
            'linea': linea,
            'valor': valor,
        })
```

### declarar()
Con este método se declaran las variables, constantes y elementos de structs y arreglos.
```
    def declarar(self, nombre, valor, tipo=None, constante=False):
        self.variables[nombre] = {
            'valor': valor,
            'tipo': tipo,
            'constante': constante,
        }
```

### existe()
Con este método se verifica si existen las variables, constantes y elementos de structs y arreglos.
```
def existe(self, nombre):
        if nombre in self.variables:
            return True
        if self.padre is not None:
            return self.padre.existe(nombre)
        return False
```

### es_constante()
Con este método se verifica si las variables, constantes y elementos de structs y arreglos son constantes o no.
```
    def es_constante(self, nombre):
        if nombre in self.variables:
            return self.variables[nombre]['constante']
        return self.padre.es_constante(nombre)
```

### tipo_de()
Con este método se verifica el tipo de las variables, constantes y elementos de structs y arreglos.
```
    def tipo_de(self, nombre):
        if nombre in self.variables:
            return self.variables[nombre]['tipo']
        return self.padre.tipo_de(nombre)
```

### asignar()
Con este método se asignan los valores de las variables, constantes y elementos de structs y arreglos.
```
    def asignar(self, nombre, valor):
        if nombre in self.variables:
            self.variables[nombre]['valor'] = valor
            return
        self.padre.asignar(nombre, valor)
```

### buscar()
Con este método se buscan los valores de las variables, constantes y elementos de structs y arreglos.
```
    def buscar(self, nombre):
        if nombre in self.variables:
            return self.variables[nombre]['valor']
        return self.padre.buscar(nombre)
```

### generar_dot()
Con este método se genera el diagrama AST.
```
def generar_dot(raiz):
    lineas = [
        'digraph AST {',
        '  node [shape=box, fontname="Courier New"];',
    ]
    contador = [0]   
```

### EJECUTAR()
Este es el código con el que se envía la información del frontend al backend y con el que se recibe la respuesta del backend.
```
const ejecutar = async () => {
    try {
      const res = await fetch("http://localhost:3000/analizar", {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({
          codigo: contenidoEditor
        })
      });
      const data = await res.json();
      setTiempo(data.tiempo || 0);
      if (data.ok) {
        let salida = data.consola;
        if (data.errores.length > 0) {
          salida += "\n\nErrores:\n";
          data.errores.forEach(err => {
            salida += `[${err.tipo}] ${err.descripcion}\n`;
          });
        }
        setOutputARM(data.codigoARM || ""); 
        setOutput(salida || "");
        setReporteHTML(data.htmlErrores);
      } else {
        let salida = data.consola + "\n\nErrores:\n";
        data.errores.forEach(err => {
          salida += `[Error ${err.tipo}] Línea: ${err.linea}, Columna: ${err.columna} \n  ${err.descripcion} \n`;
        });
        setOutput(salida);
        setOutputARM(data.codigoARM);
        setReporteHTML(data.htmlErrores);
      }
    } catch (error) {
      setOutput("Error de conexión con el servidor");
      setOutputARM("");
      setTiempo(0);
    }
  };
```

### ANALIZAR()
Este es el código con el que se reciba la información del frontend al backend y con el que se envía la respuesta del backend.
```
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
                print("(no se generó código: falta la función 'main')")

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

            if COMPARAR_CON_INTERPRETE:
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
```


### visitar()
En este método se hacen las validaciones, declaraciones, asignaciones y todo el funcionamiento de las clases del tipo Instrucción y Expresión.
```
    def visitar_Estructura(self, nodo):
        valores = {}
        for nombre, expresion in nodo.campos:
            valor = self.visitar(expresion)
            if valor is None:
                return None
            valores[nombre] = valor
        return valores
```


### emitir()
En este método se genra el código ARM64 de las validaciones, declaraciones, asignaciones y todo el funcionamiento de las clases del tipo Instrucción y Expresión.
```
    def emitir_aritmetica(self, op):
        if op in ('/', '%'):
            self.usa_div_cero = True
            self.emitir('cbz x1, .Ldiv_cero', 'división entre cero: error en ejecución')
        if op in INSTRUCCION_ARITMETICA:
            self.emitir(f'{INSTRUCCION_ARITMETICA[op]} x0, x0, x1', f'x0 = x0 {op} x1')
        elif op == '/':
            self.emitir('sdiv x0, x0, x1', 'división entera con signo (trunca hacia 0)')
        elif op == '%':
            self.emitir('sdiv x2, x0, x1', 'x2 = x0 / x1')
            self.emitir('msub x0, x2, x1, x0', 'x0 = x0 - x2 * x1  (módulo)')
```


### compilar_texto_asm()
En este método se compila el codigo ARM64 y genera un archivo llamado "salida.s" y se llama al metodo encargado de ensamblar y ejecutar el código.
```
    def compilar_texto_asm(texto_asm, tiempo_limite=TIEMPO_LIMITE):
    with tempfile.TemporaryDirectory() as carpeta:
        ruta = os.path.join(carpeta, 'salida.s')
        with open(ruta, 'w', encoding='utf-8') as f:
            f.write(texto_asm)
        return ensamblar_y_ejecutar(ruta, tiempo_limite=tiempo_limite)
```


### ensamblar_y_ejecutar()
En este método se ensambla y se ejecuta el código generado por la clase generadorARM64 y retorna un texto tipo json listo para enviar directamente al frontend con la salida generada por el código.
```
    def ensamblar_y_ejecutar(ruta_asm, ruta_ejecutable=None, tiempo_limite=TIEMPO_LIMITE):
    faltantes = herramientas_faltantes()
    if faltantes:
        return {'ok': False, 'etapa': 'toolchain', 'codigo': 1,
                'salida': FALTA_TOOLCHAIN.format(faltantes=', '.join(faltantes))}
    if ruta_ejecutable is None:
        ruta_ejecutable = os.path.splitext(ruta_asm)[0]
    compilacion = subprocess.run(
        [COMPILADOR, '-static', ruta_asm, '-o', ruta_ejecutable, '-lm'],  
        capture_output=True, text=True,
    )
    if compilacion.returncode != 0:
        return {'ok': False, 'etapa': 'ensamblado', 'codigo': compilacion.returncode,
                'salida': f"El ensamblador rechazó el código generado:\n\n{compilacion.stderr}"}
    try:
        ejecucion = subprocess.run(
            [EMULADOR, ruta_ejecutable],
            capture_output=True, text=True, timeout=tiempo_limite,
        )
    except subprocess.TimeoutExpired as e:
        parcial = _a_texto(e.stdout) + _a_texto(e.stderr)
        return {'ok': False, 'etapa': 'timeout', 'codigo': -1,
                'salida': parcial + f"\n[El programa superó {tiempo_limite} s y fue detenido]"}
    return {'ok': ejecucion.returncode == 0, 'etapa': 'ejecucion',
            'codigo': ejecucion.returncode,
            'salida': ejecucion.stdout + ejecucion.stderr}
```


## Diagrama de clases

![Diagrama de Clases](DiagramaClases.png)


## Decisiones de diseño y desafíos enfrentados

* El principal desafio que se enfrento fueron los conflictos generados en la grmática por los difernetes caminos que el analizador podía tomar y llevar a conclusiones diferentes de las esperadas por lo que se tuvo que hacer ajustes a la gramática para reducir estas posibilidades.

* También se tuvieron desafíos al enfrentar ambiguedad entre algunas lineas de código al interpretar si dichas líneas correspondian a instrucciones, expresiones o asignaciones.

* Otro desafío fue el reconocimiento y la posterior ejecución de diferentes instrucciones de control de flujo o condicionales, tambien se presentaron porblemas para reconocer arreglos, slice y structs.

* Uno se los desafíos que fue más dificil de solucionar fue la costrucción del AST, ya que se presentaron algunos errores al enviar los datos requeridos por las clases del AST que luego generaban una cadena de errores dificiles de úbicar y así mismo solucionar.

* Los nuevos desafíos de este proyecto fueron generar el código ARM64 a partir de lo que ya se había implementado, para esto se decidió crear métodos visitantes que comunican los métodos anteriormente creados con los métodos nuevos que generan código ARM64.

* El último desafio enfrentado fue el de decidir entre implementar los arreglos multidimensionales con Row Major o Column Major. Ante este dilema se eligió utilizar Row Major, ya que era mucho más fácil de implementar ya que el calculo de las posiciones es mucho más sencillo.lo que hace más fácil recorrer los arreglos.

![Diagrama de Clases](row-major-order.jpg)