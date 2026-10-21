from abc import ABC, abstractmethod
from valores import Char

class Nodo(ABC):
    def __init__(self, linea, columna):
        self.linea = linea
        self.columna = columna

    def aceptar(self, v):
        return v.visitar(self)
    def __repr__(self):
        return f"{type(self).__name__}(línea {self.linea}, col {self.columna})"


class Expresion(Nodo):
    pass

class Instruccion(Nodo):
    pass

# EXPRESIONES

class Literal(Expresion):
    def __init__(self, valor, linea, columna):
        super().__init__(linea, columna)
        self.valor = valor

class ArregloLiteral(Expresion):
    def __init__(self, elementos, linea, columna):
        super().__init__(linea, columna)
        self.elementos = elementos

class Variable(Expresion):
    def __init__(self, nombre, linea, columna):
        super().__init__(linea, columna)
        self.nombre = nombre

class Aritmetica(Expresion):
    def __init__(self, izquierdo, operador, derecho, linea, columna):
        super().__init__(linea, columna)
        self.izquierdo = izquierdo
        self.operador = operador
        self.derecho = derecho

class Comparacion(Expresion):
    def __init__(self, izquierdo, operador, derecho, linea, columna):
        super().__init__(linea, columna)
        self.izquierdo = izquierdo
        self.operador = operador
        self.derecho = derecho

class Logica(Expresion):
    def __init__(self, izquierda, operador, derecha, linea, columna):
        super().__init__(linea, columna)
        self.izquierda = izquierda
        self.operador = operador
        self.derecha = derecha

class Negacion(Expresion):
    def __init__(self, expresion, linea, columna):
        super().__init__(linea, columna)
        self.expresion = expresion

class Diferente(Expresion):
    def __init__(self, expresion, linea, columna):
        super().__init__(linea, columna)
        self.expresion = expresion


class Llamada(Expresion):
    def __init__(self, nombre, argumentos, linea, columna):
        super().__init__(linea, columna)
        self.nombre = nombre
        self.argumentos = argumentos

class Metodo(Expresion):
    def __init__(self, objeto, nombre, argumentos, linea, columna):
        super().__init__(linea, columna)
        self.objeto = objeto
        self.nombre = nombre
        self.argumentos = argumentos

class Indexado(Expresion):
    def __init__(self, nombre, indice, linea, columna):
        super().__init__(linea, columna)
        self.nombre = nombre
        if isinstance(nombre, Indexado):
            self.indices = nombre.indices + [indice]
            self.nombre = nombre.nombre
        else:
            self.indices = [indice]

class Slice(Expresion):
    def __init__(self, nombre, inicio, fin, linea, columna):
        super().__init__(linea, columna)
        self.nombre = nombre
        self.inicio = inicio
        self.fin = fin

class Estructura(Expresion):
    def __init__(self, nombre_tipo, campos, linea, columna):
        super().__init__(linea, columna)
        self.nombre_tipo = nombre_tipo
        self.campos = campos

class AccesoCampo(Expresion):
    def __init__(self, objeto, campo, linea, columna):
        super().__init__(linea, columna)
        self.objeto = objeto
        self.campo = campo

# INSTRUCCIONES

class Print(Instruccion):
    def __init__(self, formato, argumentos, linea, columna):
        super().__init__(linea, columna)
        self.formato = formato
        self.argumentos = argumentos

class Declaracion(Instruccion):
    def __init__(self, nombre, tipo, expresion_inicial, constante, linea, columna):
        super().__init__(linea, columna)
        self.nombre = nombre
        self.tipo = tipo
        self.expresion_inicial = expresion_inicial
        self.constante = constante

class DeclaracionInferida(Instruccion):
    def __init__(self, nombre, expresion, constante, linea, columna):
        super().__init__(linea, columna)
        self.nombre = nombre
        self.expresion = expresion
        self.constante = constante

class DeclaracionArreglo(Instruccion):
    def __init__(self, nombre, tamano, tipo_elemento, valores_iniciales, linea, columna):
        super().__init__(linea, columna)
        self.nombre = nombre
        self.tamano = tamano
        self.tipo_elemento = tipo_elemento
        self.valores_iniciales = valores_iniciales

class DeclaracionRegistro(Instruccion):
    def __init__(self, nombre, nombre_tipo, linea, columna):
        super().__init__(linea, columna)
        self.nombre = nombre
        self.nombre_tipo = nombre_tipo

class Asignacion(Instruccion):
    def __init__(self, nombre, expresion, linea, columna):
        super().__init__(linea, columna)
        self.nombre = nombre
        self.expresion = expresion

class AsignacionCompuesta(Instruccion):
    def __init__(self, nombre, operador, expresion, linea, columna):
        super().__init__(linea, columna)
        self.nombre = nombre
        self.operador = operador
        self.expresion = expresion

class AsignacionIndexada(Instruccion):
    def __init__(self, nombre, indices, expresion, linea, columna):
        super().__init__(linea, columna)
        self.nombre = nombre
        self.indices = indices if isinstance(indices, list) else [indices]
        self.expresion = expresion

class AsignacionCampo(Instruccion):
    def __init__(self, nombre_objeto, nombre_campo, expresion, linea, columna):
        super().__init__(linea, columna)
        self.nombre_objeto = nombre_objeto
        self.nombre_campo = nombre_campo
        self.expresion = expresion

class Bloque(Instruccion):
    def __init__(self, instrucciones, linea, columna):
        super().__init__(linea, columna)
        self.instrucciones = instrucciones

class If(Instruccion):
    def __init__(self, condicion, bloque_si, bloque_no, linea, columna):
        super().__init__(linea, columna)
        self.condicion = condicion
        self.bloque_si = bloque_si
        self.bloque_no = bloque_no

class While(Instruccion):
    def __init__(self, condicion, cuerpo, etiqueta, linea, columna):
        super().__init__(linea, columna)
        self.condicion = condicion
        self.cuerpo = cuerpo
        self.etiqueta = etiqueta

class Loop(Instruccion):
    def __init__(self, cuerpo, etiqueta, linea, columna):
        super().__init__(linea, columna)
        self.cuerpo = cuerpo
        self.etiqueta = etiqueta

class Dowhile(Instruccion):
    def __init__(self, cuerpo, condicion, linea, columna):
        super().__init__(linea, columna)
        self.cuerpo = cuerpo
        self.condicion = condicion

class Match(Instruccion):
    def __init__(self, expresion, opciones, linea, columna):
        super().__init__(linea, columna)
        self.expresion = expresion
        self.opciones = opciones

class OpcionMatch(Nodo):
    def __init__(self, patron, instrucciones, linea, columna):
        super().__init__(linea, columna)
        self.patron = patron
        self.instrucciones = instrucciones

class Break(Instruccion):
    def __init__(self, etiqueta, linea, columna):
        super().__init__(linea, columna)
        self.etiqueta = etiqueta

class Continue(Instruccion):
    def __init__(self, etiqueta, linea, columna):
        super().__init__(linea, columna)
        self.etiqueta = etiqueta

class Return(Instruccion):
    def __init__(self, expresion, linea, columna):
        super().__init__(linea, columna)
        self.expresion = expresion


class Parametro(Nodo):
    def __init__(self, nombre, tipo, linea, columna):
        super().__init__(linea, columna)
        self.nombre = nombre
        self.tipo = tipo

class Funcion(Instruccion):
    def __init__(self, nombre, parametros, tipo_retorno, cuerpo, linea, columna):
        super().__init__(linea, columna)
        self.nombre = nombre
        self.parametros = parametros
        self.tipo_retorno = tipo_retorno
        self.cuerpo = cuerpo

class TipoRegistro(Instruccion):
    def __init__(self, nombre, campos, linea, columna):
        super().__init__(linea, columna)
        self.nombre = nombre
        self.campos = campos

class Programa(Nodo):
    def __init__(self, nombre, bloques, linea, columna):
        super().__init__(linea, columna)
        self.nombre = nombre
        self.bloques = bloques