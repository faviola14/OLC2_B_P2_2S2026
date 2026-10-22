import struct
import traceback
from collections import namedtuple

from visitante import Visitante
from ast_nodes import ArregloLiteral, Funcion, Literal, Llamada, Variable
from runtime_arm64 import rutina_rt, bss_rt
from valores import ( Char, TIPOS_SUMA, TIPOS_RESTA, TIPOS_MULTIPLICACION, TIPOS_DIVISION, TIPOS_MOD, 
                        TIPOS_RELACIONAL, )

EMPUJAR = 'str x0, [sp, #-16]!'
SACAR = 'ldr x0, [sp], #16'

TABLAS_ARITMETICAS = {
    '+': TIPOS_SUMA, '-': TIPOS_RESTA, '*': TIPOS_MULTIPLICACION,
    '/': TIPOS_DIVISION, '%': TIPOS_MOD,
}
INSTRUCCION_ARITMETICA = {'+': 'add', '-': 'sub', '*': 'mul'}
INSTRUCCION_F64 = {'+': 'fadd', '-': 'fsub', '*': 'fmul', '/': 'fdiv'}

COMPARADORES = {
    '==': 'eq', '!=': 'ne', '<': 'lt', '>': 'gt', '<=': 'le', '>=': 'ge',
}

COMPARADORES_F64 = {
    '==': 'eq', '!=': 'ne', '<': 'mi', '>': 'gt', '<=': 'ls', '>=': 'ge',
}

TIPOS_ESCALARES = ('i32', 'bool', 'char')
TIPOS_SOPORTADOS = ('i32', 'f64', 'bool', 'char', 'String')
FUNCIONES_EMBEBIDAS = (
    'len', 'replace', 'split', 'split_whitespace', 'collect', 'random',
    'typeof', 'contains', 'to_uppercase', 'to_lowercase', 'reverse',
    'String::from', 'String::new',
)
ESCAPES_CHAR = {'\\n': 10, '\\t': 9, '\\r': 13, '\\\\': 92, "\\'": 39, '\\0': 0}

Simbolo = namedtuple('Simbolo', 'offset tipo mutable longitud', defaults=(None,))

class ErrorGeneracion(Exception):
    """Un error ya registrado en `errores`; solo sirve para abortar la sentencia."""

class ErrorSilencioso(ErrorGeneracion):
    """Aborta la sentencia SIN registrar nada (uso de una variable 'None')."""

RUTINA_ALLOC = '''
// ----------------------------------------------------------
// alloc: reservar x0 bytes en el heap (mmap anónimo, en ceros)
//   entrada: x0 = bytes     salida: x0 = dirección del bloque
//   Pisa x0-x5 y x8. Es una rutina hoja: no toca x30.
// ----------------------------------------------------------
alloc:
    mov x1, x0                   // x1 = longitud
    mov x0, #0                   // dirección sugerida: ninguna
    mov x2, #3                   // PROT_READ | PROT_WRITE
    mov x3, #0x22                // MAP_PRIVATE | MAP_ANONYMOUS
    mov x4, #-1                  // fd = -1
    mov x5, #0                   // offset = 0
    mov x8, #222                 // 222 = mmap
    svc #0
    ret
'''


def escapar_asciz(texto):
    salida = []
    for c in texto:
        if c == '\\':
            salida.append('\\\\')
        elif c == '"':
            salida.append('\\"')
        elif c == '\n':
            salida.append('\\n')
        elif c == '\t':
            salida.append('\\t')
        elif c == '\r':
            salida.append('\\r')
        elif 32 <= ord(c) < 127:
            salida.append(c)
        else:
            for b in c.encode('utf-8'):
                salida.append(f'\\{b:03o}')
    return ''.join(salida)


def tipo_a_texto(tipo):
    if isinstance(tipo, tuple):
        return f'[{tipo[0]}]'
    return tipo if tipo is not None else '()'

def es_slice(tipo):
    return tipo.startswith('&[')

def es_coleccion(tipo):
    return tipo.startswith('[') or tipo.startswith('&[')

def tipo_elemento(tipo):
    return tipo[2:-1] if es_slice(tipo) else tipo[1:-1]

def rango(tipo):
    if es_slice(tipo):
        return 1
    n = 0
    while n < len(tipo) and tipo[n] == '[':
        n += 1
    return n

def tipo_base(tipo):
    return tipo.lstrip('&').strip('[]')

def bits_de_f64(valor):
    return struct.unpack('<Q', struct.pack('<d', valor))[0]


class GeneradorARM64(Visitante):
    etiqueta = 'generador'

    def __init__(self, errores=None, tabla=None):
        self.errores = errores          
        self.tabla = tabla               
        self.hubo_errores = False
        self.critico = False             
        self._vistos = set()             
        self.lineas = []                 

        self.ambitos = [{}]
        self.proximo_offset = 0

        self.contador_etiquetas = 0
        self.ciclos = []
        self.fines_match = []

        self.funciones = {}             
        self.funcion_actual = None
        self.etiqueta_retorno = None
        self.textos_de_funciones = []

        self.cadenas = {}               
        self.buffers_f64 = []            
        self.usa_heap = False
        self.usa_f64 = False
        self.usa_div_cero = False
        self.usa_fuera_rango = False
        self.rt = set()                 

    def registrar(self, nodo, mensaje):
        self.hubo_errores = True
        clave = (getattr(nodo, 'linea', 0), getattr(nodo, 'columna', 0), mensaje)
        if clave in self._vistos:
            return
        self._vistos.add(clave)
        if self.errores is not None:
            self.errores.agregar('Semántico', mensaje, clave[0], clave[1])

    def error(self, nodo, mensaje):
        self.registrar(nodo, mensaje)
        raise ErrorGeneracion(mensaje)

    def visitar_seguro(self, nodo):
        if nodo is None:
            return
        marca = len(self.lineas)
        try:
            self.visitar(nodo)
        except ErrorGeneracion:
            del self.lineas[marca:]
        except NotImplementedError as e:
            del self.lineas[marca:]
            self.registrar(nodo, str(e))
        except Exception as e:                      
            del self.lineas[marca:]
            traceback.print_exc()
            self.registrar(nodo, f"Error interno del generador ({type(e).__name__}): {e}")

    def nueva_etiqueta(self, prefijo):
        self.contador_etiquetas += 1
        return f'.L{prefijo}_{self.contador_etiquetas}'

    def poner_etiqueta(self, etiqueta):
        self.lineas.append(f'{etiqueta}:')

    def emitir(self, instruccion, comentario=None):
        if comentario:
            self.lineas.append(f'    {instruccion:<28} // {comentario}')
        else:
            self.lineas.append(f'    {instruccion}')

    def comentario(self, texto):
        self.lineas.append(f'    // {texto}')

    def cargar_constante(self, reg, valor, comentario=None):
        if -65536 <= valor < 65536:
            self.emitir(f'mov {reg}, #{valor}', comentario)
        else:
            self.emitir(f'ldr {reg}, ={valor}', comentario or 'no cabe en 16 bits')

    def cadena(self, texto):
        if texto not in self.cadenas:
            self.cadenas[texto] = f'cad_{len(self.cadenas)}'
        return self.cadenas[texto]

    def cargar_direccion(self, reg, etiqueta):
        self.emitir(f'adrp {reg}, {etiqueta}', 'página del dato')
        self.emitir(f'add {reg}, {reg}, :lo12:{etiqueta}', 'más el desplazamiento')

    def direccion_local(self, offset):
        if offset <= 256:
            return f'[x29, #-{offset}]'
        if offset <= 4095:
            self.emitir(f'sub x16, x29, #{offset}', 'dirección lejana')
        else:
            self.emitir(f'ldr x16, ={offset}')
            self.emitir('sub x16, x29, x16', 'dirección lejana')
        return '[x16]'

    def cargar_local(self, reg, offset, comentario=None):
        self.emitir(f'ldr {reg}, {self.direccion_local(offset)}', comentario)

    def guardar_local(self, reg, offset, comentario=None):
        self.emitir(f'str {reg}, {self.direccion_local(offset)}', comentario)

    def requiere(self, nombre):
        self.rt.add(nombre)

    def emitir_valor_por_defecto(self, tipo):
        if tipo == 'String':
            self.cargar_direccion('x0', self.cadena(''))
        elif tipo == 'char':
            self.emitir(f'mov x0, #{ord("-")}', "valor por defecto de char: '-'")
        else:
            self.emitir('mov x0, #0', 'valor por defecto (0, 0.0 o false)')

    def abrir_ambito(self):
        self.ambitos.append({})

    def cerrar_ambito(self):
        self.ambitos.pop()

    def reservar_celda(self):
        self.proximo_offset += 16
        return self.proximo_offset

    def declarar(self, nombre, offset, tipo, mutable, longitud=None):
        self.ambitos[-1][nombre] = Simbolo(offset, tipo, mutable, longitud)

    def declarar_fallida(self, nodo, offset, mutable=True):
        self.declarar(nodo.nombre, offset, 'None', mutable)
        self.registrar_simbolo(nodo.nombre, 'Variable', 'None', nodo)

    def buscar(self, nombre):
        for ambito in reversed(self.ambitos):
            if nombre in ambito:
                return ambito[nombre]
        return None

    def simbolo(self, nodo, nombre, que='variable'):
        info = self.buscar(nombre)
        if info is None:
            self.error(nodo, f"La {que} '{nombre}' no ha sido declarada.")
        if info.tipo == 'None':
            raise ErrorSilencioso()     
        return info

    def valor_literal(self, expr):
        if isinstance(expr, Llamada) and expr.nombre == 'String::from' and len(expr.argumentos) == 1:
            expr = expr.argumentos[0]
        if isinstance(expr, Literal):
            if isinstance(expr.valor, bool):
                return 'true' if expr.valor else 'false'
            if isinstance(expr.valor, str):
                return expr.valor.replace('\n', '\\n').replace('\t', '\\t')
            return expr.valor
        return '—'

    def registrar_simbolo(self, nombre, categoria, tipo, nodo, valor='—'):
        if self.tabla is None:
            return
        self.tabla.registrar(
            nombre=nombre, categoria=categoria, tipo=tipo,
            ambito=self.funcion_actual or 'Global',
            linea=nodo.linea, valor=valor,
        )

    def visitar_Literal(self, nodo):
        v = nodo.valor
        if isinstance(v, bool):
            self.emitir(f'mov x0, #{1 if v else 0}', f'x0 = {str(v).lower()}')
            return 'bool'
        if isinstance(v, Char):
            codigo = ESCAPES_CHAR.get(str(v), ord(str(v)[0]) if str(v) else 0)
            self.emitir(f'mov x0, #{codigo}', f"x0 = '{escapar_asciz(str(v))}'")
            return 'char'
        if isinstance(v, int):
            self.cargar_constante('x0', v, f'x0 = {v}')
            return 'i32'
        if isinstance(v, float):
            bits = bits_de_f64(v)
            if bits == 0:
                self.emitir('mov x0, #0', 'x0 = 0.0')
            else:
                self.emitir(f'ldr x0, =0x{bits:016x}', f'x0 = {v!r} (bits IEEE-754)')
            return 'f64'
        if isinstance(v, str):
            self.cargar_direccion('x0', self.cadena(v))
            return 'String'
        self.error(nodo, f"Literal no soportado: {v!r}.")

    def visitar_Variable(self, nodo):
        info = self.simbolo(nodo, nodo.nombre)
        self.cargar_local('x0', info.offset, f'x0 = {nodo.nombre}')
        return info.tipo

    def a_f64(self, reg_x, reg_d, tipo):
        if tipo == 'i32':
            self.emitir(f'scvtf {reg_d}, {reg_x}', f'{reg_d} = (double) {reg_x}')
        else:
            self.emitir(f'fmov {reg_d}, {reg_x}', f'{reg_d} = bits de {reg_x}')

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

    def operar_valores(self, nodo, op, ti, td):
        resultado = TABLAS_ARITMETICAS[op].get((ti, td))
        if resultado is None:
            self.error(nodo, f"No es posible aplicar el operador '{op}' entre "
                                f"los tipos {ti} y {td}.")
        if resultado == 'i32':
            self.emitir_aritmetica(op)
            return 'i32'
        if resultado == 'f64':
            self.a_f64('x0', 'd0', ti)
            self.a_f64('x1', 'd1', td)
            if op in ('/', '%'):
                self.usa_div_cero = True
                self.emitir('fcmp d1, #0.0', 'divisor == 0.0 ?')
                self.emitir('b.eq .Ldiv_cero', 'división entre cero: error en ejecución')
            if op == '%':
                self.emitir('bl fmod', 'd0 = fmod(d0, d1)  (libm)')
            else:
                self.emitir(f'{INSTRUCCION_F64[op]} d0, d0, d1', f'd0 = d0 {op} d1')
            self.emitir('fmov x0, d0', 'x0 = bits del resultado')
            return 'f64'
        if resultado == 'String':
            if op == '+':
                self.requiere('concat')
                self.emitir('bl rt_concat', 'x0 = izquierdo + derecho (String nuevo)')
            else:
                if ti == 'i32':
                    self.emitir('mov x2, x0')
                    self.emitir('mov x0, x1')
                    self.emitir('mov x1, x2', 'x0 = texto, x1 = repeticiones')
                self.requiere('repeat')
                self.emitir('bl rt_repeat', 'x0 = texto repetido (String nuevo)')
            return 'String'
        self.error(nodo, f"La operación '{op}' sobre {resultado} todavía no está "
                            f"soportada por el generador.")

    def visitar_Aritmetica(self, nodo):
        ti = self.visitar(nodo.izquierdo)
        self.emitir(EMPUJAR, 'guardar el operando izquierdo')
        td = self.visitar(nodo.derecho)
        self.emitir('mov x1, x0', 'x1 = operando derecho')
        self.emitir(SACAR, 'x0 = operando izquierdo')
        return self.operar_valores(nodo, nodo.operador, ti, td)

    def visitar_Negacion(self, nodo):
        t = self.visitar(nodo.expresion)
        if t == 'i32':
            self.emitir('neg x0, x0', 'x0 = -x0')
        elif t == 'f64':
            self.emitir('fmov d0, x0')
            self.emitir('fneg d0, d0', 'd0 = -d0')
            self.emitir('fmov x0, d0')
        else:
            self.error(nodo, f"No es posible negar un valor de tipo {t}.")
        return t

    def visitar_Comparacion(self, nodo):
        ti = self.visitar(nodo.izquierdo)
        self.emitir(EMPUJAR, 'guardar el operando izquierdo')
        td = self.visitar(nodo.derecho)

        if TIPOS_RELACIONAL.get((ti, td)) is None:
            self.error(nodo, f"No es posible comparar los tipos {ti} y {td} "
                                f"con '{nodo.operador}'.")
        if ti == 'String' and td == 'String':
            self.emitir('mov x1, x0', 'x1 = operando derecho')
            self.emitir(SACAR, 'x0 = operando izquierdo')
            self.emitir('bl strcmp', 'w0 < 0, 0 o > 0')
            self.emitir('sxtw x0, w0')
            self.emitir('cmp x0, #0')
            self.emitir(f'cset x0, {COMPARADORES[nodo.operador]}',
                        f'x0 = 1 si izq {nodo.operador} der, si no 0')
            return 'bool'

        self.emitir('mov x1, x0', 'x1 = operando derecho')
        self.emitir(SACAR, 'x0 = operando izquierdo')
        if 'f64' in (ti, td):
            self.a_f64('x0', 'd0', ti)
            self.a_f64('x1', 'd1', td)
            self.emitir('fcmp d0, d1', 'comparar doubles')
            self.emitir(f'cset x0, {COMPARADORES_F64[nodo.operador]}',
                        f'x0 = 1 si izq {nodo.operador} der, si no 0')
        else:
            self.emitir('cmp x0, x1', 'el resultado queda en las banderas')
            self.emitir(f'cset x0, {COMPARADORES[nodo.operador]}',
                        f'x0 = 1 si izq {nodo.operador} der, si no 0')
        return 'bool'

    def visitar_Logica(self, nodo):
        fin = self.nueva_etiqueta('logica_fin')
        ti = self.visitar(nodo.izquierda)
        if ti != 'bool':
            self.error(nodo, f"El operador '{nodo.operador}' requiere valores booleanos.")
        self.emitir('cmp x0, #0')
        if nodo.operador == '&&':
            self.emitir(f'b.eq {fin}', 'izquierda falsa: no evaluar la derecha (x0 ya es 0)')
        else:
            self.emitir(f'b.ne {fin}', 'izquierda verdadera: no evaluar la derecha (x0 ya es 1)')
        td = self.visitar(nodo.derecha)
        if td != 'bool':
            self.error(nodo, f"El operador '{nodo.operador}' requiere valores booleanos.")
        self.poner_etiqueta(fin)
        return 'bool'

    def visitar_Diferente(self, nodo):
        t = self.visitar(nodo.expresion)
        if t != 'bool':
            self.error(nodo, "El operador '!' requiere un valor booleano.")
        self.emitir('eor x0, x0, #1', 'x0 = !x0')
        return 'bool'

    def emitir_alloc(self, bytes_):
        self.usa_heap = True
        self.cargar_constante('x0', bytes_, f'{bytes_} bytes')
        self.emitir('bl alloc', 'x0 = dirección del bloque en el heap')

    def verificar_indices_constantes(self, nodo, info, indices):
        dims = info.longitud
        if not dims:
            return
        for m, indice in enumerate(indices):
            if (m < len(dims) and isinstance(indice, Literal)
                    and isinstance(indice.valor, int) and not isinstance(indice.valor, bool)
                    and not (0 <= indice.valor < dims[m])):
                self.error(nodo, "Índice fuera de los límites del arreglo.")

    def emitir_desplazamiento(self, nodo, info, indices):
        r = rango(info.tipo)
        if len(indices) != r:
            self.error(nodo, f"'{nodo.nombre}' tiene {r} dimensión(es); se usaron "
                                f"{len(indices)} índice(s). Usar menos índices que "
                                f"dimensiones todavía no está soportado.")
        for m, indice in enumerate(indices):
            ti = self.visitar(indice)
            if ti != 'i32':
                self.error(nodo, f"El índice debe ser i32, no {ti}.")
            self.cargar_local('x1', info.offset, f'x1 = {nodo.nombre} (puntero)')
            self.emitir(f'ldr x2, [x1, #{8 * m}]', f'x2 = tamaño de la dimensión {m}')
            self.emitir('cmp x0, x2')
            self.emitir('b.hs .Lfuera_rango', 'índice >= tamaño (o negativo): error')
            if m > 0:
                self.emitir('ldr x3, [sp], #16', 'x3 = desplazamiento acumulado')
                self.emitir('madd x0, x3, x2, x0', 'acumulado * tamaño + índice  (row-major)')
            if m < r - 1:
                self.emitir(EMPUJAR, 'guardar el desplazamiento acumulado')

    def emitir_base_datos(self, info, reg='x1'):
        self.cargar_local(reg, info.offset)
        if es_slice(info.tipo):
            self.emitir(f'ldr {reg}, [{reg}, #8]', 'primer elemento del slice')
        else:
            self.emitir(f'add {reg}, {reg}, #{8 * rango(info.tipo)}', 'saltar el encabezado de tamaños')

    def visitar_Indexado(self, nodo):
        info = self.simbolo(nodo, nodo.nombre)
        if not es_coleccion(info.tipo):
            self.error(nodo, f"'{nodo.nombre}' no es un arreglo, no se puede indexar.")
        indices = getattr(nodo, 'indices', None) or [nodo.indice]
        self.verificar_indices_constantes(nodo, info, indices)
        self.usa_fuera_rango = True
        self.emitir_desplazamiento(nodo, info, indices)
        self.emitir_base_datos(info, 'x1')
        self.emitir('ldr x0, [x1, x0, lsl #3]', f'x0 = {nodo.nombre}[...]')
        return tipo_base(info.tipo)

    def visitar_Slice(self, nodo):
        info = self.simbolo(nodo, nodo.nombre)
        if not es_coleccion(info.tipo):
            self.error(nodo, f"'{nodo.nombre}' no es un arreglo, no se puede tomar un slice.")
        if rango(info.tipo) > 1:
            self.error(nodo, "Los slices de arreglos multidimensionales todavía no están soportados.")
        ti = self.visitar(nodo.inicio)
        if ti != 'i32':
            self.error(nodo, f"El inicio de un slice debe ser i32, no {ti}.")
        self.emitir(EMPUJAR, 'guardar el inicio')
        tf = self.visitar(nodo.fin)
        if tf != 'i32':
            self.error(nodo, f"El fin de un slice debe ser i32, no {tf}.")
        self.usa_fuera_rango = True
        self.emitir('mov x2, x0', 'x2 = fin (no incluido)')
        self.emitir('ldr x1, [sp], #16', 'x1 = inicio')
        self.cargar_local('x3', info.offset, f'x3 = {nodo.nombre} (puntero)')
        self.emitir('ldr x4, [x3]', 'x4 = longitud de lo que se corta')
        self.emitir('cmp x2, x4')
        self.emitir('b.hi .Lfuera_rango', 'fin > longitud (o negativo): error')
        self.emitir('cmp x1, x2')
        self.emitir('b.hi .Lfuera_rango', 'inicio > fin (o negativo): error')
        if es_slice(info.tipo):
            self.emitir('ldr x5, [x3, #8]', 'x5 = primer elemento de la fuente')
        else:
            self.emitir('add x5, x3, #8', 'x5 = primer elemento del arreglo')
        self.emitir('add x5, x5, x1, lsl #3', 'x5 = dirección del elemento [inicio]')
        self.emitir('sub x2, x2, x1', 'x2 = longitud del slice')
        self.emitir('stp x2, x5, [sp, #-16]!', 'alloc pisa x0-x5: guardarlos')
        self.emitir_alloc(16)
        self.emitir('ldp x2, x5, [sp], #16')
        self.emitir('str x2, [x0]', 'celda 0 = longitud')
        self.emitir('str x5, [x0, #8]', 'celda 1 = dirección del primer elemento')
        return '&[' + tipo_elemento(info.tipo) + ']'


    def emitir_len(self, nodo, tipo):
        if es_coleccion(tipo):
            self.emitir('ldr x0, [x0]', 'x0 = longitud del arreglo o slice')
        elif tipo == 'String':
            self.emitir('bl strlen', 'x0 = longitud del String')
        else:
            self.error(nodo, f"len() no es válido para el tipo {tipo}.")
        return 'i32'

    def visitar_Metodo(self, nodo):
        n, args = nodo.nombre, nodo.argumentos
        t = self.visitar(nodo.objeto)                 

        if n == 'len' and not args:
            return self.emitir_len(nodo, t)

        if n in ('to_uppercase', 'to_lowercase') and not args:
            if t != 'String':
                self.error(nodo, f"El método '{n}' solo es válido para String, no {t}.")
            clave = 'upper' if n == 'to_uppercase' else 'lower'
            self.requiere(clave)
            self.emitir(f'bl rt_{clave}', 'x0 = copia del String convertida')
            return 'String'

        if n == 'reverse' and not args:
            if not t.startswith('[') or rango(t) > 1:
                self.error(nodo, f"El método 'reverse' solo es válido para arreglos de una dimensión, no {t}.")
            self.requiere('arr_reverse')
            self.emitir('bl rt_arr_reverse', 'invierte el arreglo en el lugar')
            return '()'

        if n == 'contains' and len(args) == 1:
            self.emitir(EMPUJAR, 'guardar el objeto')
            ta = self.visitar(args[0])
            self.emitir('mov x1, x0', 'x1 = valor buscado')
            self.emitir(SACAR, 'x0 = el objeto')
            if t == 'String':
                if ta != 'String':
                    self.error(nodo, f"contains sobre un String espera un String, no {ta}.")
                self.emitir('bl strstr', 'x0 = dirección de la coincidencia o 0')
                self.emitir('cmp x0, #0')
                self.emitir('cset x0, ne', 'x0 = 1 si lo contiene')
                return 'bool'
            if t.startswith('['):
                elem = t[1:-1]
                if elem not in ('i32', 'bool', 'char') or ta != elem:
                    self.error(nodo, f"contains sobre {t} espera un {elem} "
                                        f"(solo i32, bool y char), no {ta}.")
                self.requiere('arr_contains')
                self.emitir('bl rt_arr_contains', 'x0 = 1 si el arreglo lo contiene')
                return 'bool'
            self.error(nodo, f"contains no es válido para el tipo {t}.")

        if n == 'replace' and len(args) == 2:
            if t != 'String':
                self.error(nodo, f"El método 'replace' solo es válido para String, no {t}.")
            self.emitir(EMPUJAR, 'guardar el texto')
            t1 = self.visitar(args[0])
            self.emitir(EMPUJAR, 'guardar lo que se busca')
            t2 = self.visitar(args[1])
            if t1 != 'String' or t2 != 'String':
                self.error(nodo, "replace espera dos String.")
            self.emitir('mov x2, x0', 'x2 = reemplazo')
            self.emitir('ldr x1, [sp], #16', 'x1 = lo que se busca')
            self.emitir('ldr x0, [sp], #16', 'x0 = el texto')
            self.requiere('replace')
            self.emitir('bl rt_replace', 'x0 = String nuevo')
            return 'String'

        if n == 'split' and len(args) == 1:
            if t != 'String':
                self.error(nodo, f"El método 'split' solo es válido para String, no {t}.")
            self.emitir(EMPUJAR, 'guardar el texto')
            ta = self.visitar(args[0])
            if ta != 'String':
                self.error(nodo, "split espera un String como separador.")
            self.emitir('mov x1, x0', 'x1 = separador')
            self.emitir(SACAR, 'x0 = el texto')
            self.requiere('split')
            self.emitir('bl rt_split', 'x0 = arreglo de Strings')
            return '[String]'

        self.error(nodo, f"El método '{n}' todavía no está soportado por el generador.")

    def llamada_embebida(self, nodo):
        n, args = nodo.nombre, nodo.argumentos
        if n == 'String::new' and not args:
            self.cargar_direccion('x0', self.cadena(''))
            return 'String'
        if n == 'String::from' and len(args) == 1:
            t = self.visitar(args[0])
            if t != 'String':
                self.error(nodo, f"String::from espera un String, recibió {t}.")
            return 'String'
        if n == 'typeof' and len(args) == 1:
            t = self.visitar(args[0])
            self.cargar_direccion('x0', self.cadena('array' if es_coleccion(t) else t))
            return 'String'
        if n == 'len' and len(args) == 1:
            t = self.visitar(args[0])
            return self.emitir_len(nodo, t)
        if n == 'random' and len(args) == 2:
            t1 = self.visitar(args[0])
            self.emitir(EMPUJAR, 'guardar el mínimo')
            t2 = self.visitar(args[1])
            if t1 != 'i32' or t2 != 'i32':
                self.error(nodo, f"random espera dos i32, no {t1} y {t2}.")
            self.emitir('mov x1, x0', 'x1 = máximo')
            self.emitir(SACAR, 'x0 = mínimo')
            self.requiere('random')
            self.emitir('bl rt_random', 'x0 = entero aleatorio en [mínimo, máximo]')
            return 'i32'
        self.error(nodo, f"La función embebida '{n}' todavía no está soportada por el generador.")

    def visitar_Llamada(self, nodo):
        if nodo.nombre in FUNCIONES_EMBEBIDAS:
            return self.llamada_embebida(nodo)

        firma = self.funciones.get(nodo.nombre)
        if firma is None:
            self.error(nodo, f"La función '{nodo.nombre}' no ha sido declarada.")
        if len(nodo.argumentos) != len(firma['params']):
            self.error(nodo, f"La función '{nodo.nombre}' esperaba {len(firma['params'])} "
                                f"argumentos, pero recibió {len(nodo.argumentos)}.")

        self.comentario(f"llamada a {nodo.nombre}  — línea {nodo.linea}")
        for i, (arg, esperado) in enumerate(zip(nodo.argumentos, firma['params'])):
            t = self.visitar(arg)
            if t != esperado:
                self.error(arg, f"El argumento {i + 1} de '{nodo.nombre}' debe ser {esperado}, no {t}.")
            self.emitir(EMPUJAR, 'guardar el argumento en la pila')
        for i in reversed(range(len(nodo.argumentos))):
            self.emitir(f'ldr x{i}, [sp], #16', f'x{i} = argumento {i + 1}')
        etiqueta = 'main' if nodo.nombre == 'main' else f'fn_{nodo.nombre}'
        self.emitir(f'bl {etiqueta}', 'x0 = lo que devuelve la función')
        return firma['ret']

    def visitar_Declaracion(self, nodo):
        tipo = tipo_a_texto(nodo.tipo)
        self.lineas.append('')
        self.comentario(f"let {nodo.nombre}: {tipo}  — línea {nodo.linea}")
        offset = self.reservar_celda()

        if tipo not in TIPOS_SOPORTADOS:
            self.declarar_fallida(nodo, offset)
            self.error(nodo, f"El tipo '{tipo}' todavía no está soportado por el generador.")

        marca = len(self.lineas)
        if nodo.expresion_inicial is not None:
            try:
                t = self.visitar(nodo.expresion_inicial)
                if t != tipo:
                    self.error(nodo.expresion_inicial, f"No es posible asignar un valor de tipo {t} "
                                                        f"a una variable de tipo {tipo}.")
            except ErrorGeneracion:
                del self.lineas[marca:]
                self.emitir_valor_por_defecto(tipo)
        else:
            self.emitir_valor_por_defecto(tipo)

        self.declarar(nodo.nombre, offset, tipo, mutable=not nodo.constante)
        self.guardar_local('x0', offset, f'{nodo.nombre} = x0')
        self.registrar_simbolo(nodo.nombre, 'Constante' if nodo.constante else 'Variable',
                                tipo, nodo, self.valor_literal(nodo.expresion_inicial))

    def visitar_DeclaracionInferida(self, nodo):
        self.lineas.append('')
        self.comentario(f"let {nodo.nombre} = ...  — línea {nodo.linea}")
        offset = self.reservar_celda()
        marca = len(self.lineas)
        try:
            if nodo.expresion is None:
                self.error(nodo, f"No se puede inferir el tipo de '{nodo.nombre}' "
                                    f"sin un valor inicial.")
            tipo = self.visitar(nodo.expresion)
            if tipo == '()':
                self.error(nodo, f"No se puede asignar a '{nodo.nombre}' una función "
                                    f"que no devuelve valor.")
        except ErrorGeneracion:
            del self.lineas[marca:]
            self.declarar_fallida(nodo, offset, mutable=not nodo.constante)
            raise
        self.declarar(nodo.nombre, offset, tipo, mutable=not nodo.constante)
        self.guardar_local('x0', offset, f'{nodo.nombre} = x0')
        self.registrar_simbolo(nodo.nombre, 'Constante' if nodo.constante else 'Variable',
                                tipo, nodo, self.valor_literal(nodo.expresion))

    def visitar_DeclaracionArreglo(self, nodo):
        self.lineas.append('')
        self.comentario(f"let {nodo.nombre}: arreglo  — línea {nodo.linea}")
        offset = self.reservar_celda()
        marca = len(self.lineas)
        try:
            dims, tipo_texto = self.generar_arreglo(nodo, offset)
        except ErrorGeneracion:
            del self.lineas[marca:]
            self.declarar_fallida(nodo, offset)
            raise
        self.declarar(nodo.nombre, offset, tipo_texto, mutable=True, longitud=tuple(dims))
        texto = tipo_base(tipo_texto)
        for d in reversed(dims):
            texto = f'[{texto}; {d}]'
        self.registrar_simbolo(nodo.nombre, 'Arreglo', texto, nodo)

    def emitir_guardar_celda(self, reg, base, desplazamiento, comentario=None):
        if desplazamiento <= 32760:
            self.emitir(f'str {reg}, [{base}, #{desplazamiento}]', comentario)
        else:
            self.cargar_constante('x2', desplazamiento)
            self.emitir(f'str {reg}, [{base}, x2]', comentario)

    def forma_literal(self, nodo, elementos):
        dims = [len(elementos)]
        hijos = [e for e in elementos if isinstance(e, ArregloLiteral)]
        if hijos:
            if len(hijos) != len(elementos):
                self.error(nodo, "No se pueden mezclar elementos sueltos y filas en un arreglo.")
            formas = [self.forma_literal(nodo, h.elementos or []) for h in hijos]
            if any(f != formas[0] for f in formas):
                self.error(nodo, "Las filas del arreglo no tienen el mismo tamaño.")
            dims += formas[0]
        return dims

    def hojas(self, elementos):
        for e in elementos:
            if isinstance(e, ArregloLiteral):
                yield from self.hojas(e.elementos or [])
            else:
                yield e

    def generar_arreglo(self, nodo, offset):
        elementos = nodo.valores_iniciales
        if elementos is not None and not isinstance(elementos, (list, tuple)):
            elementos = [elementos]

        tam_decl = None                  
        if nodo.tamano is not None:
            valor = getattr(nodo.tamano, 'valor', nodo.tamano)
            if not isinstance(valor, int) or isinstance(valor, bool):
                self.error(nodo, "El tamaño de un arreglo debe ser una constante entera.")
            tam_decl = valor

        if elementos and any(isinstance(e, ArregloLiteral) for e in elementos):
            return self.generar_arreglo_nd(nodo, offset, elementos, tam_decl)

        if elementos:
            n = len(elementos)
            repetido = n > 1 and all(e is elementos[0] for e in elementos)
        else:
            n, repetido = None, False
        if n is None:
            n = tam_decl or 0
        elif tam_decl is not None and tam_decl != n:
            self.error(nodo, f"El arreglo se declaró con {tam_decl} elementos "
                                f"pero se inicializó con {n}.")

        self.emitir_alloc((n + 1) * 8)
        self.guardar_local('x0', offset, f'{nodo.nombre} = x0  (puntero al heap)')
        self.emitir(f'mov x1, #{n}')
        self.emitir('str x1, [x0]', 'celda 0 = longitud')

        tipo_elem = nodo.tipo_elemento
        if elementos:
            a_evaluar = elementos[:1] if repetido else elementos
            for i, expr in enumerate(a_evaluar):
                t = self.visitar(expr)
                if tipo_elem is None:
                    tipo_elem = t
                elif t != tipo_elem:
                    self.error(expr, f"Todos los elementos del arreglo deben ser {tipo_elem}, no {t}.")
                if t not in TIPOS_SOPORTADOS:
                    self.error(expr, f"Arreglos de {t} todavía no están soportados.")
                if repetido:
                    self.cargar_local('x1', offset)
                    self.emitir(f'mov x2, #{n}', 'repetir el valor N veces')
                    self.emitir('add x3, x1, #8')
                    etiqueta = self.nueva_etiqueta('rellenar')
                    self.poner_etiqueta(etiqueta)
                    self.emitir('str x0, [x3], #8')
                    self.emitir('subs x2, x2, #1')
                    self.emitir(f'b.ne {etiqueta}')
                else:
                    self.cargar_local('x1', offset)
                    self.emitir_guardar_celda('x0', 'x1', 8 + 8 * i, f'{nodo.nombre}[{i}] = x0')
        if tipo_elem not in TIPOS_SOPORTADOS:
            self.error(nodo, f"Arreglos de '{tipo_elem}' todavía no están soportados.")
        return [n], f'[{tipo_elem}]'

    def generar_arreglo_nd(self, nodo, offset, elementos, tam_decl):
        dims = self.forma_literal(nodo, elementos)
        hojas = list(self.hojas(elementos))
        r = len(dims)
        if tam_decl is not None and tam_decl != dims[0]:
            self.error(nodo, f"El arreglo se declaró con {tam_decl} elementos "
                                f"pero se inicializó con {dims[0]}.")
        base = None
        if nodo.tipo_elemento is not None:           
            declaradas = nodo.tipo_elemento.count('[') + 1
            if declaradas != r:
                self.error(nodo, f"El arreglo se declaró con {declaradas} dimensiones "
                                    f"pero se inicializó con {r}.")
            base = tipo_base(nodo.tipo_elemento)

        self.emitir_alloc((r + len(hojas)) * 8)
        self.guardar_local('x0', offset, f'{nodo.nombre} = x0  (puntero al heap)')
        for k, d in enumerate(dims):
            self.cargar_constante('x1', d, f'tamaño de la dimensión {k}')
            self.emitir_guardar_celda('x1', 'x0', 8 * k, f'celda {k} = tamaño de la dimensión {k}')

        for i, hoja in enumerate(hojas):
            t = self.visitar(hoja)
            if base is None:
                base = t
            elif t != base:
                self.error(hoja, f"Todos los elementos del arreglo deben ser {base}, no {t}.")
            if t not in TIPOS_SOPORTADOS:
                self.error(hoja, f"Arreglos de {t} todavía no están soportados.")
            self.cargar_local('x1', offset)
            self.emitir_guardar_celda('x0', 'x1', 8 * (r + i), f'dato {i} (row-major)')
        if base is None:
            self.error(nodo, "No se puede inferir el tipo de un arreglo vacío.")
        return dims, '[' * r + base + ']' * r

    def visitar_Asignacion(self, nodo):
        info = self.simbolo(nodo, nodo.nombre)
        if not info.mutable:
            self.error(nodo, f"No es posible modificar la variable '{nodo.nombre}' "
                                f"porque fue declarada como inmutable.")
        self.lineas.append('')
        self.comentario(f"{nodo.nombre} = ...  — línea {nodo.linea}")
        t = self.visitar(nodo.expresion)
        if t != info.tipo:
            self.error(nodo, f"No es posible asignar un valor de tipo {t} "
                                f"a una variable de tipo {info.tipo}.")
        self.guardar_local('x0', info.offset, f'{nodo.nombre} = x0')

    def visitar_AsignacionCompuesta(self, nodo):
        info = self.simbolo(nodo, nodo.nombre)
        if not info.mutable:
            self.error(nodo, f"No es posible modificar la variable '{nodo.nombre}' "
                                f"porque fue declarada como inmutable.")
        op = nodo.operador[0]
        self.lineas.append('')
        self.comentario(f"{nodo.nombre} {nodo.operador} ...  — línea {nodo.linea}")
        t = self.visitar(nodo.expresion)
        self.emitir('mov x1, x0', 'x1 = valor de la derecha')
        self.cargar_local('x0', info.offset, f'x0 = {nodo.nombre}')
        resultado = self.operar_valores(nodo, op, info.tipo, t)
        if resultado != info.tipo:
            self.error(nodo, f"No es posible asignar un valor de tipo {resultado} "
                                f"a una variable de tipo {info.tipo}.")
        self.guardar_local('x0', info.offset, f'{nodo.nombre} = x0')

    def visitar_AsignacionIndexada(self, nodo):
        info = self.simbolo(nodo, nodo.nombre)
        if not es_coleccion(info.tipo):
            self.error(nodo, f"'{nodo.nombre}' no es un arreglo, no se puede indexar.")
        indices = getattr(nodo, 'indices', None) or [nodo.indice]
        self.verificar_indices_constantes(nodo, info, indices)
        self.lineas.append('')
        self.comentario(f"{nodo.nombre}[...] = ...  — línea {nodo.linea}")

        t = self.visitar(nodo.expresion)
        if t != tipo_base(info.tipo):
            self.error(nodo, f"No es posible asignar un valor de tipo {t} "
                                f"a un elemento de tipo {tipo_base(info.tipo)}.")
        self.usa_fuera_rango = True
        self.emitir(EMPUJAR, 'guardar el valor mientras se calcula el desplazamiento')
        self.emitir_desplazamiento(nodo, info, indices)
        self.emitir('mov x3, x0', 'x3 = desplazamiento')
        self.emitir(SACAR, 'x0 = valor nuevo')
        self.emitir_base_datos(info, 'x2')
        self.emitir('str x0, [x2, x3, lsl #3]', f'{nodo.nombre}[...] = x0')

    def nuevo_buffer_f64(self):
        etiqueta = f'buf_f64_{len(self.buffers_f64)}'
        self.buffers_f64.append(etiqueta)
        self.usa_f64 = True
        return etiqueta

    def visitar_Print(self, nodo):
        import re
        self.lineas.append('')
        self.comentario(f'println!  — línea {nodo.linea}')

        partes = re.split(r'(\{:\?\}|\{\})', nodo.formato)
        cantidad = sum(1 for p in partes if p in ('{}', '{:?}'))
        if cantidad != len(nodo.argumentos):
            self.error(nodo, f"println! tiene {cantidad} marcador(es) y "
                                f"{len(nodo.argumentos)} argumento(s).")
        if len(nodo.argumentos) > 7:
            self.error(nodo, "println! con más de 7 argumentos todavía no está soportado.")

        tipos = []
        for arg in nodo.argumentos:
            info = self.buscar(arg.nombre) if isinstance(arg, Variable) else None
            if info is not None and info.tipo == 'None':
                self.cargar_direccion('x0', self.cadena('None'))
                t = 'String'
            else:
                t = self.visitar(arg)
            if t == 'bool':
                self.cargar_direccion('x1', self.cadena('true'))
                self.cargar_direccion('x2', self.cadena('false'))
                self.emitir('cmp x0, #0')
                self.emitir('csel x0, x1, x2, ne', 'x0 = "true" o "false"')
            elif t == 'f64':
                buffer = self.nuevo_buffer_f64()
                self.cargar_direccion('x1', buffer)
                self.emitir('bl f64_a_texto', 'x0 = texto del double (buffer propio)')
                t = 'String'
            elif es_coleccion(t):
                if rango(t) > 1:
                    tipo_elem = {'i32': 0, 'bool': 2, 'char': 3}.get(tipo_base(t))
                    if tipo_elem is None:
                        self.error(arg, f"No se puede imprimir un arreglo multidimensional "
                                        f"de {tipo_base(t)} todavía.")
                    self.requiere('arr_nd_texto')
                    self.emitir(f'mov x1, #{rango(t)}', 'rango: cantidad de dimensiones')
                    self.emitir(f'mov x2, #{tipo_elem}', 'tipo de elemento para imprimir')
                    self.emitir('bl rt_arr_nd_a_texto', 'x0 = texto del arreglo')
                else:
                    tipo_elem = {'i32': 0, 'String': 1, 'bool': 2, 'char': 3}.get(tipo_base(t))
                    if tipo_elem is None:
                        self.error(arg, f"No se puede imprimir un arreglo de {tipo_base(t)} todavía.")
                    self.requiere('arr_texto')
                    codigo = tipo_elem + (16 if es_slice(t) else 0)
                    self.emitir(f'mov x1, #{codigo}', 'tipo de elemento (+16 si es un slice)')
                    self.emitir('bl rt_arr_a_texto', 'x0 = texto del arreglo')
                t = 'String'
            elif t not in ('i32', 'char', 'String'):
                self.error(arg, f"No se puede imprimir un valor de tipo {t} todavía.")
            self.emitir(EMPUJAR, 'guardar el argumento en la pila')
            tipos.append(t)

        formato, i = '', 0
        for p in partes:
            if p in ('{}', '{:?}'):
                formato += {'i32': '%ld', 'char': '%c', 'bool': '%s', 'String': '%s'}[tipos[i]]
                i += 1
            else:
                formato += p.replace('%', '%%')
        formato += '\n'

        for i in reversed(range(1, len(tipos) + 1)):
            self.emitir(f'ldr x{i}, [sp], #16', f'x{i} = argumento {i}')
        self.cargar_direccion('x0', self.cadena(formato))
        self.emitir('bl printf', 'imprimir con la libc')

    def condicion(self, nodo, expresion, de_donde):
        t = self.visitar(expresion)
        if t != 'bool':
            self.error(nodo, f"La condición de {de_donde} debe ser de tipo bool, no {t}.")

    def visitar_Bloque(self, nodo):
        self.abrir_ambito()
        for instruccion in nodo.instrucciones:
            self.visitar_seguro(instruccion)    
        self.cerrar_ambito()

    def visitar_If(self, nodo):
        self.lineas.append('')
        self.comentario(f'if  — línea {nodo.linea}')
        fin = self.nueva_etiqueta('if_fin')
        self.condicion(nodo, nodo.condicion, "un 'if'")
        self.emitir('cmp x0, #0')
        if nodo.bloque_no is None:
            self.emitir(f'b.eq {fin}', 'falso: saltar el bloque')
            self.visitar(nodo.bloque_si)
        else:
            sino = self.nueva_etiqueta('sino')
            self.emitir(f'b.eq {sino}', 'falso: ir al else')
            self.visitar(nodo.bloque_si)
            self.emitir(f'b {fin}', 'saltarse el else')
            self.poner_etiqueta(sino)
            self.visitar(nodo.bloque_no)          
        self.poner_etiqueta(fin)

    def visitar_While(self, nodo):
        self.lineas.append('')
        self.comentario(f'while  — línea {nodo.linea}')
        inicio = self.nueva_etiqueta('while_inicio')
        fin = self.nueva_etiqueta('while_fin')
        self.ciclos.append({'nombre': nodo.etiqueta, 'continuar': inicio, 'salir': fin})
        try:
            self.poner_etiqueta(inicio)
            self.condicion(nodo, nodo.condicion, "un 'while'")
            self.emitir('cmp x0, #0')
            self.emitir(f'b.eq {fin}', 'falso: salir del ciclo')
            self.visitar(nodo.cuerpo)
            self.emitir(f'b {inicio}', 'volver a evaluar la condición')
            self.poner_etiqueta(fin)
        finally:
            self.ciclos.pop()

    def visitar_Loop(self, nodo):
        self.lineas.append('')
        self.comentario(f'loop  — línea {nodo.linea}')
        inicio = self.nueva_etiqueta('loop_inicio')
        fin = self.nueva_etiqueta('loop_fin')
        self.ciclos.append({'nombre': nodo.etiqueta, 'continuar': inicio, 'salir': fin})
        try:
            self.poner_etiqueta(inicio)
            self.visitar(nodo.cuerpo)
            self.emitir(f'b {inicio}', 'ciclo infinito: solo break lo detiene')
            self.poner_etiqueta(fin)
        finally:
            self.ciclos.pop()

    def visitar_Dowhile(self, nodo):
        self.lineas.append('')
        self.comentario(f'do-while  — línea {nodo.linea}')
        inicio = self.nueva_etiqueta('dowhile_inicio')
        cond = self.nueva_etiqueta('dowhile_cond')
        fin = self.nueva_etiqueta('dowhile_fin')
        self.ciclos.append({'nombre': None, 'continuar': cond, 'salir': fin})
        try:
            self.poner_etiqueta(inicio)
            self.visitar(nodo.cuerpo)
            self.poner_etiqueta(cond)
            self.condicion(nodo, nodo.condicion, "un 'do-while'")
            self.emitir('cmp x0, #0')
            self.emitir(f'b.ne {inicio}', 'verdadero: otra vuelta')
            self.poner_etiqueta(fin)
        finally:
            self.ciclos.pop()

    def destino_ciclo(self, nodo, palabra):
        if not self.ciclos:
            self.error(nodo, f"'{palabra}' usado fuera de un ciclo.")
        if nodo.etiqueta is None:
            return self.ciclos[-1]
        for ciclo in reversed(self.ciclos):
            if ciclo['nombre'] == nodo.etiqueta:
                return ciclo
        self.error(nodo, f"No existe un ciclo con la etiqueta '{nodo.etiqueta}'.")

    def visitar_Break(self, nodo):
        self.emitir(f"b {self.destino_ciclo(nodo, 'break')['salir']}", f'break  — línea {nodo.linea}')

    def visitar_Continue(self, nodo):
        self.emitir(f"b {self.destino_ciclo(nodo, 'continue')['continuar']}", f'continue  — línea {nodo.linea}')

    def visitar_Match(self, nodo):
        self.lineas.append('')
        self.comentario(f'match  — línea {nodo.linea}')
        t = self.visitar(nodo.expresion)
        if t not in TIPOS_ESCALARES:
            self.error(nodo, f"match sobre {t} todavía no está soportado.")
        fin = self.nueva_etiqueta('match_fin')
        self.fines_match.append(fin)
        try:
            for opcion in nodo.opciones:
                self.visitar(opcion)
        finally:
            self.fines_match.pop()
        self.poner_etiqueta(fin)

    def visitar_OpcionMatch(self, nodo):
        siguiente = self.nueva_etiqueta('match_sig')
        if nodo.patron != '_':
            self.cargar_constante('x1', nodo.patron, f'patrón {nodo.patron}')
            self.emitir('cmp x0, x1')
            self.emitir(f'b.ne {siguiente}', 'no coincide: probar la siguiente opción')
        self.abrir_ambito()
        for instruccion in nodo.instrucciones:
            self.visitar_seguro(instruccion)
        self.cerrar_ambito()
        self.emitir(f'b {self.fines_match[-1]}', 'terminó la opción')
        self.poner_etiqueta(siguiente)

    def firma(self, nodo):
        params = []
        for p in nodo.parametros:
            t = tipo_a_texto(p.tipo)
            if t not in TIPOS_SOPORTADOS and not t.startswith('['):
                self.error(p, f"El tipo '{t}' del parámetro '{p.nombre}' todavía no está soportado.")
            params.append(t)
        ret = tipo_a_texto(nodo.tipo_retorno)
        if ret not in TIPOS_SOPORTADOS and ret != '()' and not ret.startswith('['):
            self.error(nodo, f"El tipo de retorno '{ret}' todavía no está soportado.")
        if len(params) > 8:
            self.error(nodo, f"'{nodo.nombre}' tiene más de 8 parámetros.")
        return {'params': params, 'ret': ret}

    def visitar_Funcion(self, nodo):
        if self.funcion_actual is not None:
            self.error(nodo, "Una función dentro de otra función no está soportada.")
        firma = self.funciones[nodo.nombre]

        guardado = (self.lineas, self.ambitos, self.proximo_offset, self.ciclos)
        self.lineas, self.ambitos, self.proximo_offset, self.ciclos = [], [{}], 0, []
        self.funcion_actual = nodo.nombre
        self.etiqueta_retorno = self.nueva_etiqueta(f'ret_{nodo.nombre}')
        try:
            for p, tipo in zip(nodo.parametros, firma['params']):
                self.declarar(p.nombre, self.reservar_celda(), tipo, mutable=False)
                self.registrar_simbolo(p.nombre, 'Parámetro', tipo, p)
            self.visitar(nodo.cuerpo)
            cuerpo = '\n'.join(self.lineas)
            frame = self.proximo_offset
            offsets = [self.ambitos[0][p.nombre].offset for p in nodo.parametros]
        finally:
            self.lineas, self.ambitos, self.proximo_offset, self.ciclos = guardado
            etiqueta_ret = self.etiqueta_retorno
            self.funcion_actual = None
            self.etiqueta_retorno = None

        def fila(instruccion, comentario):
            return f'    {instruccion:<28} // {comentario}'

        etiqueta = 'main' if nodo.nombre == 'main' else f'fn_{nodo.nombre}'
        partes = [f'// ---- fn {nodo.nombre} (línea {nodo.linea}) ----']
        if nodo.nombre == 'main':
            partes.append('.global main')
        partes += [
            f'{etiqueta}:',
            fila('stp x29, x30, [sp, #-16]!', 'guardar fp y lr de quien llamó'),
            fila('mov x29, sp', 'fp de esta llamada'),
        ]
        if frame > 0:
            if frame <= 4095:
                partes.append(fila(f'sub sp, sp, #{frame}', f'frame: {frame // 16} celda(s)'))
            else:
                partes.append(fila(f'ldr x16, ={frame}', 'frame grande'))
                partes.append(fila('sub sp, sp, x16', f'frame: {frame // 16} celda(s)'))
        for i, off in enumerate(offsets):
            if off <= 256:
                partes.append(fila(f'str x{i}, [x29, #-{off}]', f'parámetro {nodo.parametros[i].nombre}'))
            else:
                partes.append(fila(f'sub x16, x29, #{off}', 'dirección lejana'))
                partes.append(fila(f'str x{i}, [x16]', f'parámetro {nodo.parametros[i].nombre}'))
        partes.append(cuerpo)
        partes.append(fila('mov x0, #0', 'terminó sin return: devolver 0'))
        partes.append(f'{etiqueta_ret}:')
        partes.append(fila('mov sp, x29', 'soltar el frame'))
        partes.append(fila('ldp x29, x30, [sp], #16', 'restaurar fp y lr'))
        partes.append(fila('ret', 'volver a quien llamó'))
        self.textos_de_funciones.append('\n'.join(partes) + '\n')

    def visitar_Return(self, nodo):
        if self.funcion_actual is None:
            self.error(nodo, "'return' usado fuera de una función.")
        esperado = self.funciones[self.funcion_actual]['ret']
        if nodo.expresion is None:
            if esperado != '()':
                self.error(nodo, f"'return' sin valor en una función que devuelve {esperado}.")
            self.emitir('mov x0, #0')
        else:
            t = self.visitar(nodo.expresion)
            if t != esperado:
                self.error(nodo, f"La función '{self.funcion_actual}' devuelve {esperado}, "
                                    f"pero el return entrega {t}.")
        self.emitir(f'b {self.etiqueta_retorno}', f'return  — línea {nodo.linea}')

    def visitar_Programa(self, nodo):
        for bloque in nodo.bloques:
            if isinstance(bloque, Funcion):
                if bloque.nombre in self.funciones:
                    self.registrar(bloque, f"La función '{bloque.nombre}' ya fue declarada.")
                    continue
                try:
                    self.funciones[bloque.nombre] = self.firma(bloque)
                except ErrorGeneracion:
                    continue
                f = self.funciones[bloque.nombre]
                firma = ', '.join(f'{p.nombre}: {t}' for p, t in zip(bloque.parametros, f['params']))
                self.registrar_simbolo(bloque.nombre, 'Función', f"({firma}) -> {f['ret']}", bloque)
        if 'main' not in self.funciones:
            self.registrar(nodo, "No se encontró la función 'main'.")
            self.critico = True

        for bloque in nodo.bloques:
            if isinstance(bloque, Funcion) and bloque.nombre not in self.funciones:
                continue
            self.visitar_seguro(bloque)     


    def generar(self, arbol):
        self.visitar_seguro(arbol)
        if self.critico:
            return None
        return self.ensamblar_archivo()

    def rutinas_de_error(self):
        texto = ''
        if self.usa_div_cero:
            etiqueta = self.cadena('Error: división entre cero.\n')
            texto += f'''
// Error en ejecución: división o módulo entre cero
.Ldiv_cero:
    adrp x0, {etiqueta}
    add x0, x0, :lo12:{etiqueta}
    bl printf
    mov w0, #1
    bl exit
'''
        if self.usa_fuera_rango:
            etiqueta = self.cadena('Error: índice fuera de los límites del arreglo.\n')
            texto += f'''
// Error en ejecución: índice fuera de rango
.Lfuera_rango:
    adrp x0, {etiqueta}
    add x0, x0, :lo12:{etiqueta}
    bl printf
    mov w0, #1
    bl exit
'''
        if 'random' in self.rt:
            etiqueta = self.cadena('Error: random(min, max) con max menor que min.\n')
            texto += f'''
// Error en ejecución: rango inválido en random
.Lrandom_rango:
    adrp x0, {etiqueta}
    add x0, x0, :lo12:{etiqueta}
    bl printf
    mov w0, #1
    bl exit
'''
        return texto

    def rutina_f64(self):
        formato = self.cadena('%.*f')
        return f'''
// ----------------------------------------------------------
// f64_a_texto: convierte un double a texto con la representación MÁS CORTA
// que vuelve al mismo valor (0.0, 3.14, 12.5...).
//   entrada: x0 = bits del double, x1 = dirección de un buffer de 64 bytes
//   salida:  x0 = dirección del buffer con el texto
// Prueba 1, 2, ... 17 decimales con snprintf hasta que strtod devuelva
// exactamente el mismo double.
// ----------------------------------------------------------
f64_a_texto:
    stp x29, x30, [sp, #-64]!
    mov x29, sp
    stp x19, x20, [sp, #16]
    stp x21, x22, [sp, #32]
    mov x19, x0                  // x19 = bits del double
    mov x21, x1                  // x21 = buffer
    mov x20, #1                  // x20 = decimales a probar
.Lf64_intento:
    mov x0, x21                  // snprintf(buffer, 64, "%.*f", decimales, valor)
    mov x1, #64
    adrp x2, {formato}
    add x2, x2, :lo12:{formato}
    mov w3, w20
    fmov d0, x19
    bl snprintf
    mov x0, x21                  // strtod(buffer, NULL)
    mov x1, #0
    bl strtod
    fmov x2, d0
    cmp x2, x19                  // ¿volvió al mismo valor?
    b.eq .Lf64_listo
    add x20, x20, #1
    cmp x20, #17
    b.le .Lf64_intento
.Lf64_listo:
    mov x0, x21
    ldp x21, x22, [sp, #32]
    ldp x19, x20, [sp, #16]
    ldp x29, x30, [sp], #64
    ret
'''

    def ensamblar_archivo(self):
        rutinas = (RUTINA_ALLOC if self.usa_heap else '')
        rutinas += self.rutina_f64() if self.usa_f64 else ''
        for nombre in sorted(self.rt):
            rutinas += rutina_rt(nombre, self.cadena)
        rutinas += self.rutinas_de_error()      

        datos = '\n'.join(
            f'{etiqueta}:\n    .asciz "{escapar_asciz(texto)}"'
            for texto, etiqueta in self.cadenas.items()
        )
        bss = ''
        variables = ''.join(f'{b}:\n    .skip 64\n' for b in self.buffers_f64) + bss_rt(self.rt)
        if variables:
            bss = '\n// --- Variables sin inicializar (.bss) ---\n.section .bss\n.balign 8\n' + variables
        funciones = '\n'.join(self.textos_de_funciones)

        return f'''// ==========================================================
// Generado automáticamente por el compilador OxigenNative
//
// Para ensamblar, enlazar y ejecutar:
//     aarch64-linux-gnu-gcc -static salida.s -o salida -lm
//     qemu-aarch64 ./salida
// ==========================================================

// --- Datos de solo lectura: textos y formatos de printf ---
.section .rodata
{datos}
{bss}
// --- Código ---
.section .text

{funciones}{rutinas}'''