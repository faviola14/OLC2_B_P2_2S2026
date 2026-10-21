class Char(str):
    """Subclase marcadora de str, para distinguir 'char' de 'String'."""


VALORES_POR_DEFECTO = {
    'i32': 0,
    'f64': 0.0,
    'bool': False,
    'String': "",
    'char': Char('-'),
}
TIPOS_SUMA = {
    ('i32', 'i32'): 'i32', ('i32', 'f64'): 'f64',
    ('f64', 'i32'): 'f64', ('f64', 'f64'): 'f64',
    ('String', 'String'): 'String',
}
TIPOS_RESTA = {
    ('i32', 'i32'): 'i32', ('i32', 'f64'): 'f64',
    ('f64', 'i32'): 'f64', ('f64', 'f64'): 'f64',
}
TIPOS_MULTIPLICACION = {
    ('i32', 'i32'): 'i32', ('i32', 'f64'): 'f64',
    ('f64', 'i32'): 'f64', ('f64', 'f64'): 'f64',
    ('i32', 'String'): 'String', ('String', 'i32'): 'String',
}
TIPOS_DIVISION = {
    ('i32', 'i32'): 'i32', ('i32', 'f64'): 'f64',
    ('f64', 'i32'): 'f64', ('f64', 'f64'): 'f64',
}
TIPOS_MOD = dict(TIPOS_DIVISION)
TIPOS_RELACIONAL = {
    ('i32', 'i32'): 'bool', ('i32', 'f64'): 'bool',
    ('f64', 'i32'): 'bool', ('f64', 'f64'): 'bool',
    ('char', 'char'): 'bool', ('char', 'i32'): 'bool', ('i32', 'char'): 'bool',
    ('bool', 'bool'): 'bool',
    ('String', 'String'): 'bool',
}

ESCAPES_CHAR = {'\\n': 10, '\\t': 9, '\\r': 13, '\\\\': 92, "\\'": 39, '\\0': 0}


def codigo_de_char(valor):
    texto = str(valor)
    if texto in ESCAPES_CHAR:
        return ESCAPES_CHAR[texto]
    return ord(texto[0]) if texto else 0


def tipo_de_valor(valor):
    if isinstance(valor, bool):
        return 'bool'
    if isinstance(valor, int):
        return 'i32'
    if isinstance(valor, float):
        return 'f64'
    if isinstance(valor, Char):
        return 'char'
    if isinstance(valor, str):
        return 'String'
    return None


class VistaArreglo:
    def __init__(self, arreglo_original, inicio, fin):
        self.arreglo_original = arreglo_original
        self.inicio = inicio
        self.fin = fin

    def __len__(self):
        return self.fin - self.inicio

    def __getitem__(self, indice_local):
        if not (0 <= indice_local < len(self)):
            raise IndexError(indice_local)
        return self.arreglo_original[self.inicio + indice_local]

    def __setitem__(self, indice_local, valor):
        if not (0 <= indice_local < len(self)):
            raise IndexError(indice_local)
        self.arreglo_original[self.inicio + indice_local] = valor

    def __repr__(self):
        return '[' + ', '.join(str(self[i]) for i in range(len(self))) + ']'


TIPOS_INDEXABLES = (list, VistaArreglo)


class FuncionValor:
    def __init__(self, declaracion, entorno_definicion):
        self.declaracion = declaracion
        self.entorno_definicion = entorno_definicion

    @property
    def parametros(self):
        return self.declaracion.parametros

    @property
    def tipo_retorno(self):
        return self.declaracion.tipo_retorno

    @property
    def cuerpo(self):
        return self.declaracion.cuerpo

    def __repr__(self):
        return f'<funcion {self.declaracion.nombre}>'


def texto_de_tipo(tipo):
    if tipo is None:
        return '()'
    if isinstance(tipo, tuple):
        tipo_base = texto_de_tipo(tipo[0])
        tamano = tipo[1]
        return f'[{tipo_base}; {tamano}]'
    return str(tipo)


def describir_tipo(valor):
    simple = tipo_de_valor(valor)
    if simple is not None:
        return simple
    if isinstance(valor, list):
        if valor:
            return f'array[{len(valor)}] of {describir_tipo(valor[0])}'
        return 'array[0] of ?'
    if isinstance(valor, dict):
        return '<registro>'
    if isinstance(valor, VistaArreglo):
        return 'slice'
    if isinstance(valor, FuncionValor):
        return 'function'
    return '?'


def formatear(valor, dentro_de_lista=False):
    if isinstance(valor, bool):
        return 'true' if valor else 'false'
    if isinstance(valor, TIPOS_INDEXABLES):
        return '[' + ', '.join(formatear(valor[i], True) for i in range(len(valor))) + ']'
    if isinstance(valor, dict):
        campos = ', '.join(f'{k}: {formatear(v, True)}' for k, v in valor.items())
        return '{' + campos + '}'
    if isinstance(valor, str) and dentro_de_lista:
        return f'"{valor}"'
    return str(valor)