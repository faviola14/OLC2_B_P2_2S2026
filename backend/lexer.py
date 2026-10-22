import ply.lex as lex
from tabla_tokens import TablaTokens

errores_actuales = None
#PALABRAS RESERVADAS
reservadas={
    'i32': 'TIPO',
    'f64': 'TIPO',
    'bool': 'TIPO',
    'String': 'TIPO',
    'char': 'TIPO',
    'true': 'TRUE',
    'false': 'FALSE',
    'fn': 'FUNCION',
    'let': 'LET',
    'mut': 'MUT',
    'if': 'IF',
    'else': 'ELSE',
    'match': 'MATCH',
    'loop': 'LOOP',
    'while': 'WHILE',
    'break': 'BREAK',
    'continue': 'CONTINUE',
    'return': 'RETURN',
    #'String::from': 'FROM',
    #'len': 'LEN',
    #'replace': 'REPLACE',
    #'split_whitespace': 'SPLITWHITE',
    #'collect': 'COLLECT',
    'struct': 'STRUCT',
    #'typeof': 'TYPEOF',
    #'random': 'RANDOM',
    #'contains': 'CONTAINS',
    #'split': 'SPLIT',
    #'to_uppercase': 'TOUPPERCASE',
    #'to_lowercase': 'TOLOWERCASE',
    #'reverse': 'REVERSE',
    'main': 'MAIN'

}

#TOKENS
tokens=[
    'IDENTIFICADOR',
    'ENTERO',
    'FLOAT',
    'STRING',
    'RAW_STRING',
    #'BOOL',
    'CHAR',
    'MAS',
    'MENOS',
    'ASTERISCO',
    'BARRA',
    'MOD',
    'IGUAL',
    'MASIGUAL',
    'MENOSIGUAL',
    'ASTERISCOIGUAL',
    'BARRAIGUAL',
    'MODIGUAL',
    'IGUALIGUAL',
    'DIFERENTEIGUAL',
    'MAYOR',
    'MENOR',
    'MAYORIGUAL',
    'MENORIGUAL',
    'DIFERENTE',
    'AND',
    'OR',
    'PARENTESISIZQ',
    'PARENTESISDER',
    'CORCHETEIZQ',
    'CORCHETEDER',
    'LLAVEIZQ',
    'LLAVEDER',
    'DOSPUNTOS',
    'COMA',
    'PUNTOYCOMA',
    'PUNTO',
    'IGRIEGA',
    'FLECHA',
    'FLECHADOBLE',
    #'COMILLASDOBLES',
    'PRINTLN',
    'GUIONBAJO',
    'COMILLA',
]+ list(set(reservadas.values()))

#SÍMBOLOS
t_MAS = r'\+'
t_MENOS = r'-'
t_ASTERISCO = r'\*'
t_BARRA = r'/'
t_MOD = r'%'
t_PARENTESISIZQ = r'\('
t_PARENTESISDER = r'\)'
t_CORCHETEIZQ = r'\['
t_CORCHETEDER = r'\]'
t_LLAVEIZQ = r'\{'
t_LLAVEDER = r'\}'
t_PUNTOYCOMA = r';'
t_PUNTO = r'\.'
t_DOSPUNTOS = r':'
t_COMA = r','
t_FLECHA = r'->'
t_FLECHADOBLE = r'=>'
#t_COMILLASDOBLES = r'"'

def t_CHAR(t):
    r"'([^'\\\n]|\\.)'"
    t.value = t.value[1:-1]
    return t

t_COMILLA = r'\''

#OPERADORES LÓGICOS
t_IGUALIGUAL = r'=='
t_DIFERENTEIGUAL = r'!='
t_MENORIGUAL = r'<='
t_MAYORIGUAL = r'>='
t_MENOR = r'<'
t_MAYOR = r'>'
t_MASIGUAL = r'\+='
t_MENOSIGUAL = r'-='
t_ASTERISCOIGUAL = r'\*='
t_BARRAIGUAL = r'/='
t_MODIGUAL = r'%='
t_IGUAL = r'='

t_DIFERENTE = r'!'
t_AND = r'&&'
t_OR= r'\|\|'
t_IGRIEGA = r'&'

t_ignore = ' \t'

def t_comentario_bloque(t):
    r'/\*(.|\n)*?\*/'
    t.lexer.lineno += t.value.count('\n')

def t_comentario_sin_cierre(t):
    r'/\*'
    columna = encontrar_columna(t.lexer.lexdata, t.lexpos)
    if errores_actuales is not None:
        errores_actuales.agregar("Léxico", "Comentario de bloque sin cerrar", t.lexer.lineno, columna)
    #t.lexer.lexpos = len(t.lexer.lexdata)

def t_comentario_linea(t):
    r'//[^\n]*'
    pass

def t_PRINTLN(t):
    r'println!'
    return t

def t_FLOAT(t):
    r'\d+\.\d+'
    t.value = float(t.value)
    return t

def t_ENTERO(t):
    r'\d+'
    t.value = int(t.value)
    return t

def t_RAW_STRING(t):
    r'r\#*"'
    inicio = t.lexer.lexpos - len(t.value)
    n = t.value.count('#')
    cierre = '"' + '#' * n
    fin = t.lexer.lexdata.find(cierre, t.lexer.lexpos)
    if fin == -1:
        t.lexer.skip(1)
        return
    contenido = t.lexer.lexdata[t.lexer.lexpos:fin]
    t.value = contenido
    t.lexer.lexpos = fin + len(cierre)
    return t

def t_STRING(t):
    r'"([^"\\\n]|\\.)*"'
    t.value = t.value[1:-1]
    t.value = t.value.replace(r'\"', '"')
    t.value = t.value.replace(r'\n', '\n')
    t.value = t.value.replace(r'\t', '\t')
    t.value = t.value.replace(r'\\', '\\')
    return t

'''def t_IDENTIFICADOR(t):
    r'[a-zA-Z_][a-zA-Z_0-9]*'
    t.type = reservadas.get(t.value, 'IDENTIFICADOR')
    return t'''

def t_IDENTIFICADOR(t):
    r'[a-zA-Z_][a-zA-Z_0-9]*(?:::[a-zA-Z_][a-zA-Z_0-9]*)*'
    if t.value == '_':
        t.type = 'GUIONBAJO'
    else:
        t.type = reservadas.get(t.value, 'IDENTIFICADOR')
    return t

def t_newline(t):
    r'\n+'
    t.lexer.lineno += len(t.value)

def t_error(t):
    columna = encontrar_columna(t.lexer.lexdata, t.lexpos)
    print(f"[Error Léxico] Línea {t.lexer.lineno}, Columna {columna}: "
        f"carácter no reconocido {t.value[0]!r}")
    if errores_actuales is not None:
        errores_actuales.agregar("Léxico", f"Carácter no reconocido {t.value[0]!r}", t.lexer.lineno, columna)
    t.lexer.skip(1)

def encontrar_columna(entrada, lexpos):
    inicio_de_linea = entrada.rfind('\n', 0, lexpos)
    return lexpos - inicio_de_linea

lexer = lex.lex()

def configurarerrores(errores):
    global errores_actuales
    errores_actuales = errores

def limpiarerrores():
    global errores_actuales
    errores_actuales = None

def analizartokens(codigo):
    tabla_tokens = TablaTokens()
    lexer.lineno = 1
    lexer.input(codigo)
    for tok in lexer:
        columna = encontrar_columna(codigo, tok.lexpos)
        tabla_tokens.registrar(tok.type, str(tok.value), tok.lineno, columna)
    tabla_tokens.generar_reporte_html()

def reporte(codigo, errores):
    configurarerrores(errores)
    analizartokens(codigo)
    limpiarerrores()

if __name__ == '__main__':
    tabla_tokens = TablaTokens()
    codigo = """
        """
    lexer.lineno = 1
    lexer.input(codigo)

    print(f"{'TOKEN':<15} {'VALOR':<12} {'LÍNEA':>6} {'COLUMNA':>8}")
    print("-" * 45)
    for tok in lexer:
        columna = encontrar_columna(codigo, tok.lexpos)
        tabla_tokens.registrar(tok.type, str(tok.value), tok.lineno, columna)
        print(f"{tok.type:<15} {str(tok.value):<12} {tok.lineno:>6} {columna:>8}")
    tabla_tokens.generar_reporte_html()