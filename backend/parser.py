import ply.yacc as yacc
import ply.lex as lex

from lexer import tokens, encontrar_columna
errores_actuales = None

from ast_nodes import ( Variable, Literal, Aritmetica, Comparacion, Print, Indexado, 
                        Negacion, Llamada, If, While, Programa, Bloque, Declaracion, 
                        DeclaracionArreglo, Asignacion, AsignacionIndexada, Break, 
                        Continue, Parametro, Return, Funcion, DeclaracionInferida, 
                        Slice, AsignacionCampo, TipoRegistro, AsignacionCompuesta, 
                        Logica,Loop, Match, OpcionMatch, Metodo, Diferente, Estructura, 
                        AccesoCampo, ArregloLiteral, Char, Dowhile
                        )

precedence = (
    ('left', 'OR'),
    ('left', 'AND'),

    ('nonassoc', 'IGUALIGUAL', 'DIFERENTEIGUAL'),
    ('nonassoc', 'MAYOR', 'MENOR', 'MAYORIGUAL', 'MENORIGUAL'),

    ('left', 'MAS', 'MENOS'),
    ('left', 'ASTERISCO', 'BARRA', 'MOD'),

    ('right', 'UMINUS'),
    ('right', 'DIFERENTE'),

    ('left', 'PUNTO'),
    ('left', 'CORCHETEIZQ'),
)
_lexer_actual = None
_estado = {'pos': -1, 'eof': 0}
INICIO_INSTRUCCION = {'PRINTLN', 'LET', 'IF', 'MATCH', 'LOOP', 'WHILE', 'BREAK', 'CONTINUE', 'RETURN', 
                        'LLAVEDER'}

class LexerConPushback:
    def __init__(self, lexer):
        self.lexer = lexer
        self.cola = []
        self.fin_ultimo = 0     
        self.fin_previo = 0     
    def input(self, datos):
        self.lexer.input(datos)
    def token(self):
        if self.cola:
            return self.cola.pop(0)
        tok = self.lexer.token()
        if tok is not None:
            self.fin_previo = self.fin_ultimo
            self.fin_ultimo = self.lexer.lexpos
        return tok
    def __getattr__(self, nombre):
        return getattr(self.lexer, nombre)

def _linea_col(datos, pos):
    return datos.count('\n', 0, pos) + 1, pos - datos.rfind('\n', 0, pos)

def _token_falso(tipo, valor, linea, pos):
    t = lex.LexToken()
    t.type, t.value, t.lineno, t.lexpos = tipo, valor, linea, pos
    t.lexer = _lexer_actual.lexer
    return t

def _reportar(mensaje, linea, columna):
    print(f"[Error Sintáctico] Línea: {linea}, Columna: {columna}\n  {mensaje}")
    if errores_actuales is not None:
        errores_actuales.agregar("Sintáctico", mensaje, linea, columna)

start = 'programa'

def posicion(p, indice):
    return p.lineno(indice), encontrar_columna(p.lexer.lexdata, p.lexpos(indice))

def p_empty(p):
    'empty :'
    pass

def p_programa(p):
    'programa : elementos'
    linea, columna = posicion(p, 1)
    p[0] = Programa("",p[1], linea, columna,)


def p_elementos(p):
    '''elementos    : elementos elemento
                    | empty'''
    p[0] = [] if len(p) == 2 else p[1] + [p[2]]

def p_elemento_error(p):
    '''elemento     : error LLAVEDER'''
    p[0] = None

def p_elemento(p):
    '''elemento     : funcion
                    | struct'''
    p[0]=p[1]

def p_funcion(p):
    '''funcion      : FUNCION IDENTIFICADOR PARENTESISIZQ parametros PARENTESISDER retorno bloque
                    | FUNCION MAIN PARENTESISIZQ parametros PARENTESISDER retorno bloque'''
    linea, columna = posicion(p, 1)
    p[0]=Funcion(p[2], p[4],p[6],p[7],linea, columna)

def p_parametros(p):
    '''parametros   : listaparametros
                    | empty'''
    if p[1] is None:
        p[0] = []
    else:
        p[0] = p[1]

def p_listaparametros(p):
    '''listaparametros  : parametro
                        | parametro COMA listaparametros'''
    if len(p) == 2:
        p[0] = [p[1]]
    else:
        p[0] = [p[1]] + p[3]

def p_parametro(p):
    '''parametro    : IDENTIFICADOR DOSPUNTOS tipot'''
    linea, columna = posicion(p, 1)
    p[0]=Parametro(p[1], p[3],linea, columna)

def p_retorno(p):
    '''retorno      : FLECHA tipot
                    | empty'''
    if len(p) == 3:
        p[0] = p[2]
    else:
        p[0] = None

#def p_ejecutarfuncion(p):
#    '''ejecutarfuncion : IDENTIFICADOR PUNTO llamadafuncion'''
#    p[0]=p[1]
    

def p_llamadafuncion(p):
    '''llamadafuncion   : IDENTIFICADOR PARENTESISIZQ argumentos PARENTESISDER'''
    linea, columna = posicion(p, 1)
    p[0] = Llamada(p[1], p[3], linea, columna)

def p_argumentos(p):
    '''argumentos   : expresion 
                    | expresion COMA argumentos
                    | empty'''
    if len(p) == 2:
        if p[1] is None:
            p[0] = []
        else:
            p[0] = [p[1]]
    else:
        p[0] = [p[1]] + p[3]

def p_bloque(p):
    '''bloque       :  LLAVEIZQ instrucciones LLAVEDER
                    | LLAVEIZQ LLAVEDER'''
    linea, columna = posicion(p, 1)
    if len(p) == 4:
        p[0] = Bloque(p[2], linea, columna)
    else:
        p[0] = Bloque([], linea, columna)

def p_instrucciones(p):
    '''instrucciones    :  instruccion instrucciones
                        | instruccion'''
    if len(p) == 3:
        p[0] = [p[1]] + p[2]
    else:
        p[0] = [p[1]]

def p_instruccion(p):
    '''instruccion  : variable PUNTOYCOMA
                    | arreglo PUNTOYCOMA
                    | if
                    | match 
                    | asignacioncampo PUNTOYCOMA
                    | asignacion PUNTOYCOMA
                    | operadoresasignacion PUNTOYCOMA
                    | llamadafuncion PUNTOYCOMA
                    | expresion PUNTOYCOMA
                    | slicecompleto PUNTOYCOMA
                    | print PUNTOYCOMA
                    | asignacionindexada PUNTOYCOMA
                    | loop
                    | while
                    | dowhile
                    | break PUNTOYCOMA
                    | continue PUNTOYCOMA
                    | return PUNTOYCOMA
                    | bloque
                    | error PUNTOYCOMA'''
    if p.slice[1].type == 'error':
        p[0] = None
    else:
        p[0] = p[1]

def p_instruccionesmatch(p):
    '''instruccionesmatch    :  instruccionmatch instruccionesmatch
                        | instruccionmatch'''
    if len(p) == 3:
        p[0] = [p[1]] + p[2]
    else:
        p[0] = [p[1]]

def p_instruccionmatch(p):
    '''instruccionmatch  : variable 
                    | arreglo 
                    | if
                    | match 
                    | asignacion 
                    | operadoresasignacion 
                    | llamadafuncion
                    | expresion
                    | asignacionindexada
                    | slicecompleto
                    | asignacioncampo 
                    | print 
                    | loop
                    | while
                    | dowhile
                    | break 
                    | continue 
                    | return 
                    | bloque'''
    p[0]=p[1]

def p_variable(p):
    '''variable     : LET MUT IDENTIFICADOR inicializacion
                    | LET IDENTIFICADOR inicializacion
                    | LET MUT IDENTIFICADOR
                    | LET IDENTIFICADOR'''
    linea, columna = posicion(p, 1)
    if len(p) == 5:
        tipo = p[4][0]
        expresion = p[4][1]
        if(tipo==None):
            p[0] = DeclaracionInferida(p[3],expresion,False, linea, columna)
        else:
            p[0] = Declaracion(p[3], tipo, expresion, False, linea, columna)  
    elif len(p) ==4:
        if p[2]=='mut':
            p[0] = DeclaracionInferida(p[3], None, False, linea, columna)
        else:
            tipo = p[3][0]
            expresion = p[3][1]
            if(tipo==None):
                p[0] = DeclaracionInferida(p[2],expresion,True, linea, columna)
            else: 
                p[0] = Declaracion(p[2], tipo, expresion, True, linea, columna) 
    else:
        p[0] = DeclaracionInferida(p[2], None, True, linea, columna)

def p_inicializacion(p):
    '''inicializacion   : DOSPUNTOS TIPO IGUAL expresion
                        | IGUAL expresion
                        | DOSPUNTOS TIPO
                        | IGUAL estructura'''
    if len(p) == 5:
        p[0] = (p[2], p[4])
    elif len(p) == 3:
        if p[1] == '=':
            p[0] = (None, p[2])
        else:
            p[0] = (p[2], None)


def p_tipot(p):
    '''tipot         : TIPO 
                    | arreglotipo
                    | IDENTIFICADOR'''
    p[0]=p[1]

def p_arreglo(p):
    '''arreglo      : LET IDENTIFICADOR DOSPUNTOS arreglotipo IGUAL arregloasignacion
                    | LET MUT IDENTIFICADOR DOSPUNTOS arreglotipo IGUAL arregloasignacion
                    | LET MUT IDENTIFICADOR IGUAL arregloasignacion
                    | LET IDENTIFICADOR IGUAL arregloasignacion '''
    linea, columna = posicion(p, 1)
    if p[2] == 'mut':
        if len(p) == 8:
            nombre = p[3]
            tipo_elemento, tamano_expr = p[5]
            valores = p[7]
        else:
            nombre = p[3]
            tipo_elemento, tamano_expr = None, None
            valores = p[5]
    else:
        if len(p) == 7:
            nombre = p[2]
            tipo_elemento, tamano_expr = p[4]
            valores = p[6]
        else:
            nombre = p[2]
            tipo_elemento, tamano_expr = None, None
            valores = p[4]
    p[0] = DeclaracionArreglo(nombre, tamano_expr, tipo_elemento, valores, linea, columna)

def p_arreglotipo(p):
    '''arreglotipo   : CORCHETEIZQ tipot PUNTOYCOMA expresion CORCHETEDER'''
    interno = p[2]
    if isinstance(interno, tuple):
        interno = f'[{interno[0]}]'
    p[0] = (interno, p[4])


def p_arregloasignacion(p):
    '''arregloasignacion    : CORCHETEIZQ lista CORCHETEDER
                            | CORCHETEIZQ expresion PUNTOYCOMA ENTERO CORCHETEDER'''
    if len(p) == 4:
        p[0] = p[2]
    else:
        p[0] = [p[2]] * p[4]

def p_arreglo_llamada(p):
    '''arreglo  : LET IDENTIFICADOR DOSPUNTOS arreglotipo IGUAL llamadafuncion
                | LET MUT IDENTIFICADOR DOSPUNTOS arreglotipo IGUAL llamadafuncion'''
    linea, columna = posicion(p, 1)
    if p[2] == 'mut':
        p[0] = DeclaracionInferida(p[3], p[7], False, linea, columna)
    else:
        p[0] = DeclaracionInferida(p[2], p[6], True, linea, columna)

def p_indexado(p):
    '''indexado         : IDENTIFICADOR CORCHETEIZQ expresion CORCHETEDER
                        | indexado CORCHETEIZQ expresion CORCHETEDER'''
    if isinstance(p[1], Indexado):
        linea, columna = p[1].linea, p[1].columna
    else:
        linea, columna = posicion(p, 1)
    p[0] = Indexado(p[1], p[3], linea, columna)

def p_slicecompleto(p):
    '''slicecompleto    : LET IDENTIFICADOR IGUAL slice'''
    linea, columna = posicion(p, 1)
    p[0] = DeclaracionInferida(p[2], p[4], True, linea, columna)

def p_slice(p):
    '''slice            : IGRIEGA IDENTIFICADOR CORCHETEIZQ expresion PUNTO PUNTO expresion CORCHETEDER'''
    linea, columna = posicion(p, 1)
    p[0]=Slice(p[2],p[4],p[7],linea,columna)

def p_asignacion(p):
    '''asignacion   : IDENTIFICADOR IGUAL expresion '''
    linea, columna = posicion(p, 1)
    p[0] = Asignacion(p[1], p[3], linea, columna)

def p_asignacionindexada(p):
    '''asignacionindexada : indexado IGUAL expresion'''
    objetivo = p[1]
    p[0] = AsignacionIndexada(objetivo.nombre, objetivo.indices, p[3], objetivo.linea, objetivo.columna)

def p_expresion(p):
    '''expresion    : literal
                    | IDENTIFICADOR
                    | arregloasignacion
                    | llamadafuncion
                    | indexado
                    | PARENTESISIZQ expresion PARENTESISDER
                    | expresion MAS expresion
                    | expresion MENOS expresion
                    | expresion ASTERISCO expresion
                    | expresion BARRA expresion
                    | expresion MOD expresion
                    | expresion MAYOR expresion
                    | expresion MENOR expresion
                    | expresion MAYORIGUAL expresion
                    | expresion MENORIGUAL expresion
                    | expresion IGUALIGUAL expresion
                    | expresion DIFERENTEIGUAL expresion
                    | expresion AND expresion
                    | expresion OR expresion
                    | expresion PUNTO IDENTIFICADOR PARENTESISIZQ argumentos PARENTESISDER
                    | expresion PUNTO IDENTIFICADOR
                    | MENOS expresion %prec UMINUS
                    | DIFERENTE expresion'''
    if len(p) == 2:
        if isinstance(p[1], str):
            linea, columna = posicion(p, 1)
            p[0] = Variable(p[1], linea, columna)
        elif isinstance(p[1], list):
            linea, columna = posicion(p, 1)
            p[0] = ArregloLiteral(p[1], linea, columna)
        else:
            p[0] = p[1]
    elif len(p) == 3:
        linea, columna = posicion(p, 1)
        if p[1] == '-':
            p[0] = Negacion(p[2], linea, columna)
        elif p[1] == '!':
            p[0] = Diferente(p[2], linea, columna)
    elif len(p) == 4:
        if p[1] == '(':
            p[0] = p[2]
        elif p[2] == '.':
            linea, columna = posicion(p, 2)
            p[0] = AccesoCampo(p[1], p[3], linea, columna)
        elif p[2] in ('+', '-', '*', '/', '%'):
            linea, columna = posicion(p, 2)
            p[0] = Aritmetica(p[1], p[2], p[3], linea, columna)
        elif p[2] in ('>', '<', '>=', '<=', '==', '!='):
            linea, columna = posicion(p, 2)
            p[0] = Comparacion(p[1], p[2], p[3], linea, columna)
        elif p[2] in ('&&', '||'):
            linea, columna = posicion(p, 2)
            p[0] = Logica(p[1], p[2], p[3], linea, columna)
    elif len(p) == 7:
        linea, columna = posicion(p, 2)
        p[0] = Metodo(p[1], p[3], p[5], linea, columna)


def p_literal(p):
    '''literal      : ENTERO
                    | FLOAT
                    | STRING
                    | RAW_STRING
                    | TRUE
                    | CHAR
                    | FALSE'''
    linea, columna = posicion(p, 1)
    if p.slice[1].type == 'TRUE':
        valor = True
    elif p.slice[1].type == 'FALSE':
        valor = False
    elif p.slice[1].type == 'CHAR':
        valor = Char(p[1])
    else:
        valor = p[1]
    p[0]=Literal(valor,linea,columna)


def p_expresionlista(p):
    '''expresionlista   : expresion
                        | expresion COMA expresionlista'''
    if len(p) == 2:
        p[0] = [p[1]]
    else:
        p[0] = [p[1]] + p[3]
    

def p_print(p):
    '''print        : PRINTLN PARENTESISIZQ STRING COMA argumentos PARENTESISDER
                    | PRINTLN PARENTESISIZQ STRING PARENTESISDER
                    | printvariable'''
    linea, columna = posicion(p, 1)
    if len(p) == 7:
        p[0] = Print( p[3], p[5], linea, columna)
    elif len(p) == 5:
        p[0] = Print( p[3], [], linea, columna)
    else:
        p[0] = p[1]

def p_printvariable(p):
    '''printvariable : PRINTLN PARENTESISIZQ expresion PARENTESISDER'''
    linea, columna = posicion(p, 1)
    p[0] = Print( "{}", [p[3]], linea, columna)

def p_if(p):
    '''if           : IF expresion bloque elses'''
    linea, columna = posicion(p, 1)
    p[0]=If(p[2],p[3],p[4],linea,columna)

def p_elses(p):
    '''elses  : ELSE IF expresion bloque elses
                    | ELSE bloque
                    | empty'''
    if len(p) == 6:
        linea, columna = posicion(p, 2)
        p[0] = If(p[3], p[4], p[5], linea, columna)
    elif len(p) == 3:
        p[0] = p[2]
    else:
        p[0] = None

def p_match(p):
    '''match        : MATCH expresion LLAVEIZQ opcionesmatch  LLAVEDER'''
    linea, columna = posicion(p, 1) 
    p[0]=Match(p[2],p[4],linea,columna)

def p_opcionesmatch(p):
    '''opcionesmatch    : opcionesmatch opcionmatch
                        | opcionmatch'''
    if len(p) == 3:
        p[0] = p[1]+ [p[2]]
    else:
        p[0]= [p[1]]

def p_opcionmatch(p):
    '''opcionmatch  : ENTERO FLECHADOBLE instruccionesmatch COMA
                    | GUIONBAJO FLECHADOBLE instruccionesmatch COMA'''
    linea, columna = posicion(p, 1)
    if p.slice[1].type == 'GUIONBAJO':
        patron = "_"
    else:
        patron = p[1]
    p[0] = OpcionMatch(patron,p[3],linea,columna)

def p_loop(p):
    '''loop         : tag DOSPUNTOS LOOP bloque
                    | LOOP bloque'''
    linea, columna = posicion(p, 3 if len(p) == 5 else 1) 
    if len(p) == 5:
        etiqueta = p[1]
        cuerpo = p[4]
    else:
        etiqueta = None
        cuerpo = p[2]
    p[0] = Loop( cuerpo, etiqueta, linea, columna)

def p_tag(p):
    '''tag          : COMILLA IDENTIFICADOR '''
    p[0]=p[2]

def p_dowhile(p):
    '''dowhile      : LOOP bloque WHILE expresion'''
    linea, columna = posicion(p, 1)
    p[0]=Dowhile(p[2],p[4],linea,columna) 



def p_while(p):
    '''while        : WHILE expresion bloque'''
    linea, columna = posicion(p, 1)
    p[0]=While(p[2],p[3], None,linea,columna)

def p_break(p):
    '''break        : BREAK 
                    | BREAK tag '''
    linea, columna = posicion(p, 1)
    if len(p) == 3:
        p[0]=Break(p[2],linea,columna)
    else:
        p[0]=Break(None,linea,columna)
    

def p_continue(p):
    '''continue     : CONTINUE 
                    | CONTINUE tag '''
    linea, columna = posicion(p, 1)
    if len(p) == 3:
        p[0]=Continue(p[2],linea,columna)
    else:
        p[0]=Continue(None,linea,columna)

def p_return(p):
    '''return       : RETURN 
                    | RETURN expresion'''
    linea, columna = posicion(p, 1)
    if len(p) == 3:
        p[0]=Return(p[2],linea,columna)
    else:
        p[0]=Return(None,linea,columna)


def p_lista(p):
    '''lista        : expresionlista
                    | empty'''
    if len(p) == 2:
        p[0] = p[1]
    else:
        p[0]= None

def p_estructura(p):
    '''estructura   : IDENTIFICADOR LLAVEIZQ camposvarios LLAVEDER'''
    linea, columna = posicion(p, 1)
    p[0]=Estructura(p[1],p[3],linea,columna)

def p_struct(p):
    '''struct       : STRUCT IDENTIFICADOR LLAVEIZQ campos LLAVEDER'''
    linea, columna = posicion(p, 1)
    campos = [
        Parametro(nombre, tipo, linea, columna)
        for nombre, tipo in p[4]
    ]
    p[0]=TipoRegistro(p[2],campos,linea,columna)

def p_campos(p):
    '''campos       : campo COMA campos
                    | campo COMA
                    | campo'''
    if len(p) == 4:
        p[0] = [p[1]] + list(p[3])
    else:
        p[0]= [p[1]]

def p_campo(p):
    '''campo        : IDENTIFICADOR DOSPUNTOS tipot'''
    p[0] = (p[1], p[3])

def p_camposvarios(p):
    '''camposvarios : campovalor COMA camposvarios
                    | campovalor COMA
                    | campovalor'''
    if len(p) == 4:
        p[0] = [p[1]]+ p[3]
    else:
        p[0]= [p[1]]

def p_campovalor(p):
    '''campovalor   : IDENTIFICADOR DOSPUNTOS expresion
                    | IDENTIFICADOR DOSPUNTOS estructura'''
    p[0] = (p[1], p[3])

def p_operadoresasignacion(p):
    '''operadoresasignacion : IDENTIFICADOR MASIGUAL expresion
                            | IDENTIFICADOR MENOSIGUAL expresion
                            | IDENTIFICADOR ASTERISCOIGUAL expresion
                            | IDENTIFICADOR BARRAIGUAL expresion
                            | IDENTIFICADOR MODIGUAL expresion'''
    linea, columna = posicion(p, 1)
    p[0]=AsignacionCompuesta( p[1], p[2], p[3], linea, columna)

def p_asignacioncampo(p):
    '''asignacioncampo : expresion PUNTO IDENTIFICADOR IGUAL expresion'''
    linea, columna = posicion(p, 2)
    if isinstance(p[1], Variable):
        nombre_objeto = p[1].nombre
    else:
        nombre_objeto = p[1]
    p[0] = AsignacionCampo(nombre_objeto, p[3], p[5], linea, columna)

def p_error(p):
    lx = _lexer_actual
    datos = lx.lexer.lexdata
    if p is None:                                   
        if _estado['eof'] < 5:
            _estado['eof'] += 1
            linea, col = _linea_col(datos, lx.fin_ultimo)
            _reportar("Se esperaba '}'.", linea, col)
            parser.errok()
            return _token_falso('LLAVEDER', '}', linea, lx.fin_ultimo)
        _reportar("La entrada terminó antes de tiempo", 0, 0)
        return
    if p.type in INICIO_INSTRUCCION and _estado['pos'] != p.lexpos:
        _estado['pos'] = p.lexpos                   
        linea, col = _linea_col(datos, lx.fin_previo)
        _reportar("Se esperaba ';'.", linea, col)
        lx.cola.insert(0, p)                        
        parser.errok()
        return _token_falso('PUNTOYCOMA', ';', linea, lx.fin_previo)
    if p:
        columna = encontrar_columna(p.lexer.lexdata, p.lexpos)
        tokens_siguiente_instruccion = {
            'PRINTLN',
            'LET',
            'IF',
            'MATCH',
            'LOOP',
            'WHILE',
            'BREAK',
            'CONTINUE',
            'RETURN',
            'LLAVEIZQ',
            'LLAVEDER',
            'FUNCION',
            'STRUCT'
        }
        if p.type in tokens_siguiente_instruccion:
            mensaje = f"Se esperaba ';' en lugar de: {p.value!r}"
        else:
            mensaje = f"No se esperaba {p.value!r}"
        print(f"[Error Sintáctico] Línea: {p.lineno}, Columna: {columna}" )
        print(f"  {mensaje}")
        if errores_actuales is not None:
            errores_actuales.agregar("Sintáctico", mensaje, p.lineno, columna )
        while True:
            tok = p.lexer.token()
            if not tok:
                break
            if tok.type == 'PUNTOYCOMA':
                break
    else:
        print("[Error Sintáctico] La entrada terminó antes de tiempo")
        if errores_actuales is not None:
            errores_actuales.agregar( "Sintáctico", "La entrada terminó antes de tiempo", 0, 0 )


parser = yacc.yacc()

def configurarerrores(errores):
    global errores_actuales
    errores_actuales = errores

def limpiarerrores():
    global errores_actuales
    errores_actuales = None

def parsear(texto, errores):
    global _lexer_actual
    configurarerrores(errores)
    from lexer import lexer
    lexer.lineno = 1
    _estado['pos'], _estado['eof'] = -1, 0
    _lexer_actual = LexerConPushback(lexer)
    resultado = parser.parse(texto, lexer=_lexer_actual)
    limpiarerrores()
    return resultado

if __name__ == '__main__':
    from entorno import Entorno
    from errores import ListaErrores
    from tabla_simbolos import TablaSimbolos

    codigo = """ fn main() {
                let edad = 20;
                println!("{}", edad);
            } """
    arbol = parsear(codigo)
    print(f"AST construido: {arbol}")
    print("Ejecutando:")
    arbol.ejecutar(Entorno(), ListaErrores(), TablaSimbolos())