import math
import operator
import random
import re

from ast_nodes import Llamada
from entorno import Entorno
from senales import SenalBreak, SenalContinue, SenalReturn
from valores import (
    Char, FuncionValor, VALORES_POR_DEFECTO, TIPOS_INDEXABLES, VistaArreglo,
    TIPOS_SUMA, TIPOS_RESTA, TIPOS_MULTIPLICACION, TIPOS_DIVISION, TIPOS_MOD,
    TIPOS_RELACIONAL, codigo_de_char, describir_tipo, formatear,
    texto_de_tipo, tipo_de_valor,
)
from visitante import Visitante

TABLAS_ARITMETICAS = {
    '+': TIPOS_SUMA, '-': TIPOS_RESTA, '*': TIPOS_MULTIPLICACION,
    '/': TIPOS_DIVISION, '%': TIPOS_MOD,
}
COMPARADORES = {
    '<': operator.lt, '>': operator.gt, '<=': operator.le,
    '>=': operator.ge, '==': operator.eq, '!=': operator.ne,
}


def _typeof(valor):
    tipo = tipo_de_valor(valor)
    if tipo is not None:
        return tipo
    if isinstance(valor, TIPOS_INDEXABLES):
        return 'array'
    return type(valor).__name__


FUNCIONES_EMBEBIDAS = {
    'len': len,
    'replace': lambda texto, viejo, nuevo: texto.replace(viejo, nuevo),
    'split': lambda texto, sep: texto.split(sep),
    'split_whitespace': lambda texto: texto.split(),
    'collect': list,
    'random': random.randint,
    'typeof': _typeof,
    'contains': lambda texto, valor: valor in texto,
    'to_uppercase': lambda texto: texto.upper(),
    'to_lowercase': lambda texto: texto.lower(),
    'reverse': lambda valor: valor[::-1],
    'String::from': str,
    'String::new': lambda: "",
}


class Interprete(Visitante):
    etiqueta = 'intérprete'

    def __init__(self, entorno=None, errores=None, tabla=None, consola=None):
        self.entorno = entorno if entorno is not None else Entorno()
        self.errores = errores
        self.tabla = tabla
        self.consola = consola

    def ejecutar(self, arbol):
        return self.visitar(arbol)

    def error(self, nodo, mensaje):
        if self.errores is not None:
            self.errores.agregar('Semántico', mensaje, nodo.linea, nodo.columna)

    def registrar(self, **datos):
        if self.tabla is not None:
            self.tabla.registrar(**datos)

    def en_entorno(self, nuevo_entorno, accion):
        anterior = self.entorno
        self.entorno = nuevo_entorno
        try:
            return accion()
        finally:
            self.entorno = anterior

    def condicion_booleana(self, valor, nodo, de_donde):
        if valor is None:
            return False
        if tipo_de_valor(valor) != 'bool':
            self.error(nodo, f"La condición de {de_donde} debe ser de tipo " 
                            f"bool, no {tipo_de_valor(valor)}.")
            return False
        return True

    def arreglo_de(self, nodo, nombre, verbo):
        if not self.entorno.existe(nombre):
            self.error(nodo, f"El arreglo '{nombre}' no ha sido declarado.")
            return None
        arreglo = self.entorno.buscar(nombre)
        if not isinstance(arreglo, TIPOS_INDEXABLES):
            self.error(nodo, f"'{nombre}' no es un arreglo, no se puede {verbo}.")
            return None
        return arreglo

    def operar(self, nodo, operador, izq, der):
        ti, td = tipo_de_valor(izq), tipo_de_valor(der)
        resultado = TABLAS_ARITMETICAS[operador].get((ti, td))
        if resultado is None:
            self.error(nodo, f"No es posible aplicar el operador '{operador}' "
                                f"entre los tipos {ti or describir_tipo(izq)} y "
                                f"{td or describir_tipo(der)}.")
            return None
        if operador == '+':
            return izq + der
        if operador == '-':
            return izq - der
        if operador == '*':
            return izq * der
        # '/' y '%'
        if der == 0:
            self.error(nodo, "División entre cero.")
            return None
        if resultado == 'i32':
            cociente = abs(izq) // abs(der)
            if (izq < 0) != (der < 0):
                cociente = -cociente              
            return cociente if operador == '/' else izq - cociente * der
        return izq / der if operador == '/' else math.fmod(izq, der)

    def visitar_Literal(self, nodo):
        return nodo.valor

    def visitar_ArregloLiteral(self, nodo):
        valores = []
        for elemento in nodo.elementos:
            valor = self.visitar(elemento)
            if valor is None:
                return None
            valores.append(valor)
        return valores

    def visitar_Variable(self, nodo):
        if not self.entorno.existe(nodo.nombre):
            self.error(nodo, f"La variable '{nodo.nombre}' no ha sido declarada.")
            return None
        return self.entorno.buscar(nodo.nombre)

    def visitar_Aritmetica(self, nodo):
        izq = self.visitar(nodo.izquierdo)
        der = self.visitar(nodo.derecho)
        if izq is None or der is None:
            return None
        return self.operar(nodo, nodo.operador, izq, der)

    def visitar_Negacion(self, nodo):
        valor = self.visitar(nodo.expresion)
        if valor is None:
            return None
        if tipo_de_valor(valor) not in ('i32', 'f64'):
            self.error(nodo, f"No es posible negar un valor de tipo {describir_tipo(valor)}.")
            return None
        return -valor

    def visitar_Comparacion(self, nodo):
        izq = self.visitar(nodo.izquierdo)
        der = self.visitar(nodo.derecho)
        if izq is None or der is None:
            return None
        ti, td = tipo_de_valor(izq), tipo_de_valor(der)
        if TIPOS_RELACIONAL.get((ti, td)) is None:
            self.error(nodo, f"No es posible comparar los tipos {ti} y {td} "
                                f"con '{nodo.operador}'.")
            return None
        if 'char' in (ti, td):
            izq = codigo_de_char(izq) if isinstance(izq, Char) else izq
            der = codigo_de_char(der) if isinstance(der, Char) else der
        return COMPARADORES[nodo.operador](izq, der)

    def visitar_Logica(self, nodo):
        izq = self.visitar(nodo.izquierda)
        if izq is None:
            return None
        if not isinstance(izq, bool):
            self.error(nodo, f"El operador '{nodo.operador}' requiere valores booleanos.")
            return None
        if nodo.operador == '&&' and not izq:
            return False
        if nodo.operador == '||' and izq:
            return True
        der = self.visitar(nodo.derecha)
        if der is None:
            return None
        if not isinstance(der, bool):
            self.error(nodo, f"El operador '{nodo.operador}' requiere valores booleanos.")
            return None
        return der

    def visitar_Diferente(self, nodo):
        valor = self.visitar(nodo.expresion)
        if valor is None:
            return None
        if not isinstance(valor, bool):
            self.error(nodo, "El operador '!' requiere un valor booleano.")
            return None
        return not valor

    def visitar_Llamada(self, nodo):
        valores = []
        for argumento in nodo.argumentos:
            valor = self.visitar(argumento)
            if valor is None:
                return None
            valores.append(valor)

        if nodo.nombre in FUNCIONES_EMBEBIDAS:
            try:
                return FUNCIONES_EMBEBIDAS[nodo.nombre](*valores)
            except (TypeError, AttributeError, ValueError):
                tipos = ', '.join(describir_tipo(v) for v in valores) or 'ninguno'
                self.error(nodo, f"'{nodo.nombre}' no admite los argumentos "
                                    f"recibidos ({tipos}).")
                return None

        if not self.entorno.existe(nodo.nombre):
            self.error(nodo, f"La función '{nodo.nombre}' no ha sido declarada.")
            return None
        funcion = self.entorno.buscar(nodo.nombre)
        if not isinstance(funcion, FuncionValor):
            self.error(nodo, f"'{nodo.nombre}' no es una función, no se puede llamar.")
            return None
        if len(valores) != len(funcion.parametros):
            self.error(nodo, f"La función '{nodo.nombre}' esperaba "
                                f"{len(funcion.parametros)} argumentos, pero recibió "
                                f"{len(valores)}.")
            return None

        activacion = Entorno(padre=funcion.entorno_definicion, ambito=nodo.nombre)
        for parametro, valor in zip(funcion.parametros, valores):
            if isinstance(valor, list):
                valor = list(valor)
            elif isinstance(valor, dict):
                valor = dict(valor)
            activacion.declarar(parametro.nombre, valor, tipo=parametro.tipo)

        def correr_cuerpo():
            try:
                self.visitar(funcion.cuerpo)
            except SenalReturn as señal:
                return señal.valor
            except SenalBreak as señal:
                self.errores.agregar('Semántico', "'break' usado fuera de un ciclo.", señal.linea, señal.columna)
            except SenalContinue as señal:
                self.errores.agregar('Semántico', "'continue' usado fuera de un ciclo.", señal.linea, señal.columna)
            return VALORES_POR_DEFECTO.get(funcion.tipo_retorno)

        return self.en_entorno(activacion, correr_cuerpo)

    def visitar_Metodo(self, nodo):
        objeto = self.visitar(nodo.objeto)
        if objeto is None:
            return None
        valores = []
        for argumento in nodo.argumentos:
            valor = self.visitar(argumento)
            if valor is None:
                return None
            valores.append(valor)

        n = nodo.nombre
        es_texto = isinstance(objeto, str)

        if n == 'len' and not valores:
            try:
                return len(objeto)
            except TypeError:
                self.error(nodo, f"El método len no es válido para {describir_tipo(objeto)}.")
                return None
        if n == 'contains' and len(valores) == 1:
            try:
                return valores[0] in objeto
            except TypeError:
                self.error(nodo, "contains: tipos incompatibles.")
                return None
        if n == 'to_uppercase' and es_texto and not valores:
            return objeto.upper()
        if n == 'to_lowercase' and es_texto and not valores:
            return objeto.lower()
        if n == 'replace' and es_texto and len(valores) == 2:
            return objeto.replace(valores[0], valores[1])
        if n == 'split' and es_texto and len(valores) == 1:
            return objeto.split(valores[0])
        if n == 'split_whitespace' and es_texto and not valores:
            return objeto.split()
        if n == 'collect' and not valores:
            return list(objeto)
        if n == 'reverse' and not valores:
            if isinstance(objeto, list):
                objeto.reverse()
                return None
            if es_texto:
                return objeto[::-1]
        self.error(nodo, f"El método '{n}' no existe o no es válido para "
                            f"{describir_tipo(objeto)} con {len(valores)} argumento(s).")
        return None

    def visitar_Slice(self, nodo):
        arreglo = self.arreglo_de(nodo, nodo.nombre, 'tomar un slice')
        if arreglo is None:
            return None
        inicio = self.visitar(nodo.inicio)
        fin = self.visitar(nodo.fin)
        if inicio is None or fin is None:
            return None
        if not (0 <= inicio <= fin <= len(arreglo)):
            self.error(nodo, f"Rango [{inicio}..{fin}) inválido para "
                                f"'{nodo.nombre}' (tamaño {len(arreglo)}).")
            return None
        if isinstance(arreglo, VistaArreglo):
            return VistaArreglo(arreglo.arreglo_original,
                                arreglo.inicio + inicio, arreglo.inicio + fin)
        return VistaArreglo(arreglo, inicio, fin)

    def visitar_Indexado(self, nodo):
        arreglo = self.arreglo_de(nodo, nodo.nombre, 'indexar')
        if arreglo is None:
            return None
        indice = self.visitar(nodo.indices[0])
        if indice is None:
            return None
        if not (0 <= indice < len(arreglo)):
            self.error(nodo, f"Índice {indice} fuera de rango para "
                                f"'{nodo.nombre}' (tamaño {len(arreglo)}).")
            return None
        return arreglo[indice]

    def visitar_Estructura(self, nodo):
        valores = {}
        for nombre, expresion in nodo.campos:
            valor = self.visitar(expresion)
            if valor is None:
                return None
            valores[nombre] = valor
        return valores

    def visitar_AccesoCampo(self, nodo):
        base = self.visitar(nodo.objeto)
        if base is None:
            return None
        if not isinstance(base, dict):
            self.error(nodo, f"No se puede acceder al campo '{nodo.campo}' "
                                f"porque el valor no es un registro.")
            return None
        if nodo.campo not in base:
            self.error(nodo, f"El registro no tiene un campo llamado '{nodo.campo}'.")
            return None
        return base[nodo.campo]


    def visitar_Print(self, nodo):
        valores = []
        for argumento in nodo.argumentos:
            valor = self.visitar(argumento)
            if valor is None:
                return
            valores.append(valor)

        marcadores = re.findall(r'\{:\?\}|\{\}', nodo.formato)
        if len(marcadores) != len(valores):
            self.error(nodo, f"println! tiene {len(marcadores)} marcador(es) y "
                                f"{len(valores)} argumento(s).")
            return
        textos = iter(formatear(v) for v in valores)
        resultado = re.sub(r'\{:\?\}|\{\}', lambda _: next(textos), nodo.formato)

        if self.consola is not None:
            self.consola.agregar(resultado)
        else:
            print(resultado)

    def visitar_Declaracion(self, nodo):
        tipo = nodo.tipo
        if nodo.expresion_inicial is not None:
            valor = self.visitar(nodo.expresion_inicial)
            if valor is None:
                valor = VALORES_POR_DEFECTO.get(tipo)
            else:
                tipo_valor = tipo_de_valor(valor)
                if tipo_valor is not None and tipo in VALORES_POR_DEFECTO and tipo_valor != tipo:
                    self.error(nodo, f"No es posible asignar un valor de tipo "
                                        f"{tipo_valor} a una variable de tipo {tipo}.")
                    valor = VALORES_POR_DEFECTO.get(tipo)
        else:
            valor = VALORES_POR_DEFECTO.get(tipo)

        self.entorno.declarar(nodo.nombre, valor, tipo=tipo, constante=nodo.constante)
        self.registrar(
            nombre=nodo.nombre,
            categoria='Constante' if nodo.constante else 'Variable',
            tipo=texto_de_tipo(tipo), ambito=self.entorno.ambito,
            linea=nodo.linea, valor=valor,
        )

    def visitar_DeclaracionInferida(self, nodo):
        if nodo.expresion is None:
            self.error(nodo, f"No se puede inferir el tipo de '{nodo.nombre}' "
                                f"sin un valor inicial.")
            valor, tipo = None, 'desconocido'
        else:
            valor = self.visitar(nodo.expresion)
            tipo = describir_tipo(valor) if valor is not None else 'desconocido'

        self.entorno.declarar(nodo.nombre, valor, tipo=tipo, constante=nodo.constante)
        self.registrar(
            nombre=nodo.nombre,
            categoria='Constante' if nodo.constante else 'Variable',
            tipo=tipo, ambito=self.entorno.ambito, linea=nodo.linea,
            valor=list(valor) if isinstance(valor, VistaArreglo) else valor,
        )

    def visitar_DeclaracionArreglo(self, nodo):
        elementos = nodo.valores_iniciales
        if elementos is not None and not isinstance(elementos, (list, tuple)):
            elementos = [elementos]

        tamano = nodo.tamano
        if tamano is not None and not isinstance(tamano, int):
            tamano = self.visitar(tamano)
            if tamano is None:
                return

        tipo_elem = nodo.tipo_elemento
        if elementos is not None:
            valores = []
            for elemento in elementos:
                valor = self.visitar(elemento)
                if valor is None:
                    return
                valores.append(valor)
            if tamano is not None and tamano != len(valores):
                self.error(nodo, f"El arreglo se declaró con {tamano} elementos "
                                    f"pero se inicializó con {len(valores)}.")
                return
            if tipo_elem is None and valores:
                tipo_elem = describir_tipo(valores[0])
            if tipo_elem in VALORES_POR_DEFECTO:
                for valor in valores:
                    if tipo_de_valor(valor) != tipo_elem:
                        self.error(nodo, f"Todos los elementos del arreglo deben "
                                            f"ser {tipo_elem}, no {describir_tipo(valor)}.")
                        return
        else:
            valores = [VALORES_POR_DEFECTO.get(tipo_elem)] * (tamano or 0)

        tipo_declarado = f'array[{len(valores)}] of {tipo_elem or "?"}'
        self.entorno.declarar(nodo.nombre, valores, tipo=tipo_declarado, constante=False)
        self.registrar(
            nombre=nodo.nombre, categoria='Arreglo', tipo=tipo_declarado,
            ambito=self.entorno.ambito, linea=nodo.linea, valor=list(valores),
        )

    def visitar_DeclaracionRegistro(self, nodo):
        if not self.entorno.existe(nodo.nombre_tipo):
            self.error(nodo, f"El tipo '{nodo.nombre_tipo}' no ha sido declarado.")
            return
        definicion = self.entorno.buscar(nodo.nombre_tipo)
        if not hasattr(definicion, 'campos'):
            self.error(nodo, f"'{nodo.nombre_tipo}' no es un tipo struct.")
            return
        valores = {c.nombre: VALORES_POR_DEFECTO.get(c.tipo) for c in definicion.campos}
        self.entorno.declarar(nodo.nombre, valores, tipo=nodo.nombre_tipo, constante=False)
        self.registrar(
            nombre=nodo.nombre, categoria='Registro', tipo=nodo.nombre_tipo,
            ambito=self.entorno.ambito, linea=nodo.linea, valor=dict(valores),
        )

    def visitar_Asignacion(self, nodo):
        valor = self.visitar(nodo.expresion)
        if valor is None:
            return
        if not self.entorno.existe(nodo.nombre):
            self.error(nodo, f"La variable '{nodo.nombre}' no ha sido declarada.")
            return
        if self.entorno.es_constante(nodo.nombre):
            self.error(nodo, f"No es posible modificar la variable "
                                f"'{nodo.nombre}' porque fue declarada como inmutable.")
            return
        tipo = self.entorno.tipo_de(nodo.nombre)
        tipo_valor = tipo_de_valor(valor)
        if tipo in VALORES_POR_DEFECTO and tipo_valor is not None and tipo_valor != tipo:
            self.error(nodo, f"No es posible asignar un valor de tipo "
                                f"{tipo_valor} a una variable de tipo {tipo}.")
            return
        self.entorno.asignar(nodo.nombre, valor)

    def visitar_AsignacionCompuesta(self, nodo):
        if not self.entorno.existe(nodo.nombre):
            self.error(nodo, f"La variable '{nodo.nombre}' no ha sido declarada.")
            return
        if self.entorno.es_constante(nodo.nombre):
            self.error(nodo, f"No es posible modificar la variable "
                                f"'{nodo.nombre}' porque fue declarada como inmutable.")
            return
        valor = self.visitar(nodo.expresion)
        if valor is None:
            return
        actual = self.entorno.buscar(nodo.nombre)
        if actual is None:
            return
        resultado = self.operar(nodo, nodo.operador[0], actual, valor)
        if resultado is not None:
            self.entorno.asignar(nodo.nombre, resultado)

    def visitar_AsignacionIndexada(self, nodo):
        arreglo = self.arreglo_de(nodo, nodo.nombre, 'indexar')
        if arreglo is None:
            return
        indice = self.visitar(nodo.indices)
        valor = self.visitar(nodo.expresion)
        if indice is None or valor is None:
            return
        if not (0 <= indice < len(arreglo)):
            self.error(nodo, f"Índice {indice} fuera de rango para "
                                f"'{nodo.nombre}' (tamaño {len(arreglo)}).")
            return
        if arreglo and tipo_de_valor(arreglo[0]) != tipo_de_valor(valor):
            self.error(nodo, f"No es posible asignar un valor de tipo "
                                f"{describir_tipo(valor)} a un elemento de tipo "
                                f"{describir_tipo(arreglo[0])}.")
            return
        arreglo[indice] = valor

    def visitar_AsignacionCampo(self, nodo):
        if not self.entorno.existe(nodo.nombre_objeto):
            self.error(nodo, f"'{nodo.nombre_objeto}' no ha sido declarado.")
            return
        objeto = self.entorno.buscar(nodo.nombre_objeto)
        if not isinstance(objeto, dict):
            self.error(nodo, f"'{nodo.nombre_objeto}' no es un registro, no tiene campos.")
            return
        if nodo.nombre_campo not in objeto:
            self.error(nodo, f"'{nodo.nombre_objeto}' no tiene un campo llamado "
                                f"'{nodo.nombre_campo}'.")
            return
        valor = self.visitar(nodo.expresion)
        if valor is None:
            return
        objeto[nodo.nombre_campo] = valor

    def visitar_Bloque(self, nodo):
        def correr():
            for instruccion in nodo.instrucciones:
                self.visitar(instruccion)

        self.en_entorno(Entorno(padre=self.entorno), correr)

    def visitar_If(self, nodo):
        valor = self.visitar(nodo.condicion)
        if not self.condicion_booleana(valor, nodo, "un 'if'"):
            return
        if valor:
            self.visitar(nodo.bloque_si)
        elif nodo.bloque_no is not None:
            self.visitar(nodo.bloque_no)

    def visitar_While(self, nodo):
        while True:
            valor = self.visitar(nodo.condicion)
            if not self.condicion_booleana(valor, nodo, "un 'while'"):
                return
            if not valor:
                break
            try:
                self.visitar(nodo.cuerpo)
            except SenalContinue as señal:
                if señal.etiqueta not in (None, nodo.etiqueta):
                    raise
                continue
            except SenalBreak as señal:
                if señal.etiqueta not in (None, nodo.etiqueta):
                    raise
                break

    def visitar_Loop(self, nodo):
        while True:
            try:
                self.visitar(nodo.cuerpo)
            except SenalContinue as señal:
                if señal.etiqueta not in (None, nodo.etiqueta):
                    raise
                continue
            except SenalBreak as señal:
                if señal.etiqueta not in (None, nodo.etiqueta):
                    raise
                break

    def visitar_Dowhile(self, nodo):
        while True:
            try:
                self.visitar(nodo.cuerpo)
            except SenalContinue as señal:
                if señal.etiqueta is not None:
                    raise
            except SenalBreak as señal:
                if señal.etiqueta is not None:
                    raise
                break
            valor = self.visitar(nodo.condicion)
            if not self.condicion_booleana(valor, nodo, "un 'do-while'"):
                return
            if not valor:
                break

    def visitar_Match(self, nodo):
        valor = self.visitar(nodo.expresion)
        if valor is None:
            return
        for opcion in nodo.opciones:
            if opcion.patron == '_' or opcion.patron == valor:
                self.visitar(opcion)
                return

    def visitar_OpcionMatch(self, nodo):
        def correr():
            for instruccion in nodo.instrucciones:
                self.visitar(instruccion)

        self.en_entorno(Entorno(padre=self.entorno), correr)

    def visitar_Break(self, nodo):
        raise SenalBreak(nodo.etiqueta, nodo.linea, nodo.columna)

    def visitar_Continue(self, nodo):
        raise SenalContinue(nodo.etiqueta, nodo.linea, nodo.columna)

    def visitar_Return(self, nodo):
        valor = self.visitar(nodo.expresion) if nodo.expresion is not None else None
        raise SenalReturn(valor, nodo.linea, nodo.columna)

    def visitar_Parametro(self, nodo):
        return nodo       

    def visitar_Funcion(self, nodo):
        self.entorno.declarar(nodo.nombre, FuncionValor(nodo, self.entorno),
                                tipo='function', constante=True)
        firma = ', '.join(f'{p.nombre}: {texto_de_tipo(p.tipo)}' for p in nodo.parametros)
        self.registrar(
            nombre=nodo.nombre, categoria='Función',
            tipo=f'({firma}) -> {texto_de_tipo(nodo.tipo_retorno)}',
            ambito=self.entorno.ambito, linea=nodo.linea, valor='<función>',
        )

    def visitar_TipoRegistro(self, nodo):
        self.entorno.declarar(nodo.nombre, nodo, tipo='record-type', constante=True)
        firma = ', '.join(f'{c.nombre}: {texto_de_tipo(c.tipo)}' for c in nodo.campos)
        self.registrar(
            nombre=nodo.nombre, categoria='Struct', tipo=f'struct {{ {firma} }}',
            ambito=self.entorno.ambito, linea=nodo.linea, valor='<tipo>',
        )


    def visitar_Programa(self, nodo):
        try:
            for bloque in nodo.bloques:
                self.visitar(bloque)
            if self.entorno.existe('main'):
                self.visitar(Llamada('main', [], nodo.linea, nodo.columna))
            else:
                self.error(nodo, "No se encontró la función 'main'.")
        except SenalBreak as señal:
            self.errores.agregar('Semántico', "'break' usado fuera de un ciclo.",
                                    señal.linea, señal.columna)
        except SenalContinue as señal:
            self.errores.agregar('Semántico', "'continue' usado fuera de un ciclo.",
                                    señal.linea, señal.columna)
        except SenalReturn as señal:
            self.errores.agregar('Semántico', "'return' usado fuera de una función.",
                                    señal.linea, señal.columna)