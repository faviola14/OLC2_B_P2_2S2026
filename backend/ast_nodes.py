from abc import ABC, abstractmethod

from entorno import Entorno
from senales import SenalBreak, SenalContinue, SenalReturn

class Nodo(ABC):
    def __init__(self, linea, columna):
        self.linea = linea
        self.columna = columna

    def __repr__(self):
        return f"{type(self).__name__}(línea {self.linea}, col {self.columna})"

class Instruccion(Nodo):

    @abstractmethod
    def ejecutar(self, entorno, errores, tabla, consola):
        ...

class Expresion(Nodo):
    @abstractmethod
    def evaluar(self, entorno, errores, tabla, consola):
        ...

class Literal(Expresion):
    def __init__(self, valor, linea, columna):
        super().__init__(linea, columna)
        self.valor = valor

    def evaluar(self, entorno, errores, tabla, consola):
        return self.valor

class ArregloLiteral(Expresion):
    def __init__(self, elementos, linea, columna):
        super().__init__(linea, columna)
        self.elementos = elementos 

    def evaluar(self, entorno, errores, tabla, consola):
        valores = []
        for elemento in self.elementos:
            valor = elemento.evaluar(entorno, errores, tabla, consola)
            if valor is None:
                return None
            valores.append(valor)
        return valores

class Variable(Expresion):
    def __init__(self, nombre, linea, columna):
        super().__init__(linea, columna)
        self.nombre = nombre

    def evaluar(self, entorno, errores, tabla, consola):
        if not entorno.existe(self.nombre):
            errores.agregar(
                'Semántico',
                f"La variable '{self.nombre}' no ha sido declarada.",
                self.linea, self.columna,
            )
            return None
        return entorno.buscar(self.nombre)

class NodoBloque(Nodo):
    def __init__(self, linea, columna):
        super().__init__(linea, columna)
        self.sentencias = []

    def agregar_sentencia(self, sentencia):
        self.sentencias.append(sentencia)

    def evaluar(self, entorno, errores, tabla, consola):
        for sentencia in self.sentencias:
            sentencia.evaluar(entorno, errores, tabla)

class Char(str):
    """Subclase marcadora de str, para distinguir 'char' de 'String' en runtime."""
    pass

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

TIPOS_SUMA = {
    ('i32', 'i32'): 'i32',
    ('i32', 'f64'):    'f64',
    ('f64',    'i32'): 'f64',
    ('f64',    'f64'):    'f64',
    ('String',  'String'):  'String',
}

TIPOS_RESTA = {
    ('i32', 'i32'): 'i32',
    ('i32', 'f64'):    'f64',
    ('f64',    'i32'): 'f64',
    ('f64',    'f64'):    'f64',
}

TIPOS_MULTIPLICACION = {
    ('i32', 'i32'):     'i32',
    ('i32', 'f64'):     'f64',
    ('f64', 'i32'):     'f64',
    ('f64', 'f64'):     'f64',
    ('i32', 'String'):  'String',
    ('String', 'i32'):  'String',
}

TIPOS_DIVISION = {
    ('i32', 'i32'): 'i32',
    ('i32', 'f64'):    'f64',
    ('f64',    'i32'): 'f64',
    ('f64',    'f64'):    'f64',
}

TIPOS_MOD= {
    ('i32', 'i32'): 'i32',
    ('i32', 'f64'):    'f64',
    ('f64',    'i32'): 'f64',
    ('f64',    'f64'):    'f64',
}


class Aritmetica(Expresion):
    def __init__(self, izquierdo, operador, derecho, linea, columna):
        super().__init__(linea, columna)
        self.izquierdo = izquierdo
        self.operador = operador
        self.derecho = derecho

    def evaluar(self, entorno, errores, tabla, consola):
        izq = self.izquierdo.evaluar(entorno, errores, tabla, consola)
        der = self.derecho.evaluar(entorno, errores, tabla, consola)

        if izq is None or der is None:
            return None

        if self.operador == '+':
            #print(tipo_de_valor(izq))
            #print(tipo_de_valor(der))
            tipo_resultado = TIPOS_SUMA.get((tipo_de_valor(izq), tipo_de_valor(der)))

            if tipo_resultado is None:
                errores.agregar(
                    'Semántico',
                    f"No es posible aplicar el operador '+' entre los "
                    f"tipos {tipo_de_valor(izq)} y {tipo_de_valor(der)}.",
                    self.linea, self.columna,
                )
                return None
            return izq + der

        if self.operador == '-':
            tipo_resultado = TIPOS_RESTA.get((tipo_de_valor(izq), tipo_de_valor(der)))
            if tipo_resultado is None:
                errores.agregar(
                    'Semántico',
                    f"No es posible aplicar el operador '-' entre los "
                    f"tipos {tipo_de_valor(izq)} y {tipo_de_valor(der)}.",
                    self.linea, self.columna,
                )
                return None
            return izq - der

        if self.operador == '*':
            tipo_resultado = TIPOS_MULTIPLICACION.get((tipo_de_valor(izq), tipo_de_valor(der)))
            if tipo_resultado is None:
                errores.agregar(
                    'Semántico',
                    f"No es posible aplicar el operador '*' entre los "
                    f"tipos {tipo_de_valor(izq)} y {tipo_de_valor(der)}.",
                    self.linea, self.columna,
                )
                return None
            return izq * der

        if self.operador == '/':
            tipo_resultado = TIPOS_DIVISION.get((tipo_de_valor(izq), tipo_de_valor(der)))
            if tipo_resultado is None:
                errores.agregar(
                    'Semántico',
                    f"No es posible aplicar el operador '/' entre los "
                    f"tipos {tipo_de_valor(izq)} y {tipo_de_valor(der)}.",
                    self.linea, self.columna,
                )
                return None
                
            resultado = izq / der
            if tipo_resultado == 'i32':
                resultado = int(resultado)
            return resultado

        if self.operador == '%':
            tipo_resultado = TIPOS_MOD.get((tipo_de_valor(izq), tipo_de_valor(der)))
            if tipo_resultado is None:
                errores.agregar(
                    'Semántico',
                    f"No es posible aplicar el operador '%' entre los "
                    f"tipos {tipo_de_valor(izq)} y {tipo_de_valor(der)}.",
                    self.linea, self.columna,
                )
                return None
            return izq % der

        raise ValueError(f"Operador desconocido: {self.operador}")


# <, >, >=, <=, ==, !=
TIPOS_RELACIONAL = {
    ('i32', 'i32'): 'bool',
    ('i32', 'f64'):    'bool',
    ('f64',    'i32'): 'bool',
    ('f64',    'f64'):    'bool',
    ('char',    'char'):    'bool',
    ('char',    'i32'):    'bool',
    ('i32',    'char'):    'bool',
    ('bool',    'bool'):    'bool',
    ('String',  'String'):  'bool',
}

class Comparacion(Expresion):
    def __init__(self, izquierdo, operador, derecho, linea, columna):
        super().__init__(linea, columna)
        self.izquierdo = izquierdo
        self.operador = operador
        self.derecho = derecho

    def evaluar(self, entorno, errores, tabla, consola):
        izq = self.izquierdo.evaluar(entorno, errores, tabla, consola)
        der = self.derecho.evaluar(entorno, errores, tabla, consola)

        if izq is None or der is None:
            return None

        if self.operador == '<':
            if TIPOS_RELACIONAL.get((tipo_de_valor(izq), tipo_de_valor(der))) is None:
                errores.agregar(
                    'Semántico',
                    f"No es posible comparar los tipos {tipo_de_valor(izq)} "
                    f"y {tipo_de_valor(der)} con '<'.",
                    self.linea, self.columna,
                )
                return None
            return izq < der

        if self.operador == '==':
            if TIPOS_RELACIONAL.get((tipo_de_valor(izq), tipo_de_valor(der))) is None:
                errores.agregar(
                    'Semántico',
                    f"No es posible comparar los tipos {tipo_de_valor(izq)} "
                    f"y {tipo_de_valor(der)} con '=='.",
                    self.linea, self.columna,
                )
                return None
            return izq == der

        if self.operador == '!=':
            if TIPOS_RELACIONAL.get((tipo_de_valor(izq), tipo_de_valor(der))) is None:
                errores.agregar(
                    'Semántico',
                    f"No es posible comparar los tipos {tipo_de_valor(izq)} "
                    f"y {tipo_de_valor(der)} con '!='.",
                    self.linea, self.columna,
                )
                return None
            return izq != der

        if self.operador == '>':
            if TIPOS_RELACIONAL.get((tipo_de_valor(izq), tipo_de_valor(der))) is None:
                errores.agregar(
                    'Semántico',
                    f"No es posible comparar los tipos {tipo_de_valor(izq)} "
                    f"y {tipo_de_valor(der)} con '>'.",
                    self.linea, self.columna,
                )
                return None
            return izq > der

        if self.operador == '<=':
            if TIPOS_RELACIONAL.get((tipo_de_valor(izq), tipo_de_valor(der))) is None:
                errores.agregar(
                    'Semántico',
                    f"No es posible comparar los tipos {tipo_de_valor(izq)} "
                    f"y {tipo_de_valor(der)} con '<='.",
                    self.linea, self.columna,
                )
                return None
            return izq <= der

        if self.operador == '>=':
            if TIPOS_RELACIONAL.get((tipo_de_valor(izq), tipo_de_valor(der))) is None:
                errores.agregar(
                    'Semántico',
                    f"No es posible comparar los tipos {tipo_de_valor(izq)} "
                    f"y {tipo_de_valor(der)} con '>='.",
                    self.linea, self.columna,
                )
                return None
            return izq >= der

        raise ValueError(f"Operador desconocido: {self.operador}")

class AsignacionCompuesta(Instruccion):
    def __init__(self, nombre, operador, expresion, linea, columna):
        super().__init__(linea, columna)
        self.nombre = nombre
        self.operador = operador
        self.expresion = expresion

    def ejecutar(self, entorno, errores, tabla,consola):

        if not entorno.existe(self.nombre):
            errores.agregar(
                'Semántico',
                f"La variable '{self.nombre}' no ha sido declarada.",
                self.linea,
                self.columna
            )
            return

        if entorno.es_constante(self.nombre):
            errores.agregar(
                'Semántico',
                f"La variable '{self.nombre}' es inmutable.",
                self.linea,
                self.columna
            )
            return

        actual = entorno.buscar(self.nombre)
        valor = self.expresion.evaluar(entorno, errores, tabla,consola)

        if valor is None:
            return

        if self.operador == '+=':
            resultado = actual + valor
        elif self.operador == '-=':
            resultado = actual - valor
        elif self.operador == '*=':
            resultado = actual * valor
        elif self.operador == '/=':
            resultado = actual / valor
            tipo_resultado = TIPOS_DIVISION.get((tipo_de_valor(actual), tipo_de_valor(valor)))
            if tipo_resultado == 'i32':
                resultado = int(resultado)
        elif self.operador == '%=':
            resultado = actual % valor
        else:
            return

        entorno.asignar(self.nombre, resultado)


class Negacion(Expresion):

    def __init__(self, expresion, linea, columna):
        super().__init__(linea, columna)
        self.expresion = expresion

    def evaluar(self, entorno, errores, tabla, consola):
        valor = self.expresion.evaluar(entorno, errores, tabla, consola)
        if valor is None:
            return None
        return -valor

class Logica(Expresion):
    def __init__(self, izquierda, operador, derecha, linea, columna):
        super().__init__(linea, columna)
        self.izquierda = izquierda
        self.operador = operador
        self.derecha = derecha

    def evaluar(self, entorno, errores, tabla, consola):
        izquierda = self.izquierda.evaluar(
            entorno, errores, tabla, consola
        )
        if izquierda is None:
            return None
        if not isinstance(izquierda, bool):
            errores.agregar( 'Semántico', f"El operador '{self.operador}' requiere " f"valores booleanos.", self.linea, self.columna)
            return None
        if self.operador == '&&':
            if not izquierda:
                return False
            derecha = self.derecha.evaluar(
                entorno, errores, tabla, consola
            )
            if not isinstance(derecha, bool):
                errores.agregar( 'Semántico', "El operador '&&' requiere valores booleanos.", self.linea, self.columna)
                return None
            return izquierda and derecha
        if self.operador == '||':
            if izquierda:
                return True
            derecha = self.derecha.evaluar(
                entorno, errores, tabla, consola
            )
            if not isinstance(derecha, bool):
                errores.agregar( 'Semántico', "El operador '||' requiere valores booleanos.", self.linea, self.columna)
                return None
            return izquierda or derecha
        errores.agregar( 'Semántico', f"Operador lógico desconocido: '{self.operador}'.", self.linea, self.columna)
        return None

class Diferente(Expresion):
    def __init__(self, expresion, linea, columna):
        super().__init__(linea, columna)
        self.expresion = expresion

    def evaluar(self, entorno, errores, tabla, consola):
        valor = self.expresion.evaluar(
            entorno, errores, tabla, consola
        )
        if valor is None:
            return None
        if not isinstance(valor, bool):
            errores.agregar('Semántico',"El operador '!' requiere un valor booleano.",self.linea,self.columna)
            return None

        return not valor

class Loop(Instruccion):
    def __init__(self, cuerpo, etiqueta, linea, columna):
        super().__init__(linea, columna)
        self.cuerpo = cuerpo
        self.etiqueta = etiqueta

    def ejecutar(self, entorno, errores, tabla, consola):
        while True:
            try:
                self.cuerpo.ejecutar(
                    entorno,
                    errores,
                    tabla,
                    consola
                )
            except SenalContinue as señal:
                if señal.etiqueta is None:
                    continue
                if señal.etiqueta == self.etiqueta:
                    continue
                raise
            except SenalBreak as señal:
                if señal.etiqueta is None:
                    break
                if señal.etiqueta == self.etiqueta:
                    break
                raise

class Dowhile(Instruccion):
    def __init__(self, cuerpo, condicion, linea, columna):
        super().__init__(linea, columna)
        self.cuerpo = cuerpo
        self.condicion = condicion

    def ejecutar(self, entorno, errores, tabla, consola):
        try:
            self.cuerpo.ejecutar(
                entorno,
                errores,
                tabla,
                consola
            )
        except SenalContinue:
            pass
        except SenalBreak:
            return
        while True:
            condicion = self.condicion.evaluar(
                entorno,
                errores,
                tabla,
                consola
            )
            if condicion is None:
                return
            if not isinstance(condicion, bool):
                errores.agregar(
                    'Semántico',
                    "La condición de un 'do-while' debe ser booleana.",
                    self.linea,
                    self.columna
                )
                return
            if not condicion:
                break
            try:
                self.cuerpo.ejecutar(
                    entorno,
                    errores,
                    tabla,
                    consola
                )
            except SenalContinue:
                continue
            except SenalBreak:
                break
        

class Match(Instruccion):
    def __init__(self, expresion, opciones, linea, columna):
        super().__init__(linea, columna)
        self.expresion = expresion
        self.opciones = opciones

    def ejecutar(self, entorno, errores, tabla, consola):
        valor = self.expresion.evaluar(
            entorno,
            errores,
            tabla,
            consola
        )
        if valor is None:
            return
        for opcion in self.opciones:
            if opcion.coincide(valor):
                try:
                    opcion.ejecutar(
                        entorno,
                        errores,
                        tabla,
                        consola
                    )
                except SenalBreak:
                    raise
                except SenalContinue:
                    raise
                return

class OpcionMatch(Nodo):
    def __init__(self, patron, instrucciones, linea, columna):
        super().__init__(linea, columna)
        self.patron = patron
        self.instrucciones = instrucciones

    def coincide(self, valor):
        if self.patron == "_":
            return True
        return self.patron == valor

    def ejecutar(self, entorno, errores, tabla, consola):
        for instruccion in self.instrucciones:
            instruccion.ejecutar(
                entorno,
                errores,
                tabla,
                consola
            )

def fnlen(valor):
    return len(valor)

def fnreplace(texto, viejo, nuevo):
    return texto.replace(viejo, nuevo)

def fnsplit(texto, separador):
    return texto.split(separador)

def fnsplitwhite(texto):
    return texto.split()

def fncollect(valor):
    return list(valor)

def fnrandom(inicio, fin):
    import random
    return random.randint(inicio, fin)

def fntypeof(valor):
    tipo = tipo_de_valor(valor)
    if tipo is not None:
        return tipo
    if isinstance(valor, list):
        return "array"
    return type(valor).__name__

def fncontains(texto, valor):
    return valor in texto

def fntouppercase(texto):
    return texto.upper()

def fntolowercase(texto):
    return texto.lower()

def fnreverse(valor):
    if isinstance(valor, str):
        return valor[::-1]
    if isinstance(valor, list):
        return valor[::-1]
    return valor

def fnfrom(valor):
    return str(valor)

def fnnew():
    return ""

FUNCIONES_EMBEBIDAS = {
    'len': fnlen,
    'replace': fnreplace,
    'split': fnsplit,
    'split_whitespace': fnsplitwhite,
    'collect': fncollect,
    'random': fnrandom,
    'typeof': fntypeof,
    'contains': fncontains,
    'to_uppercase': fntouppercase,
    'to_lowercase': fntolowercase,
    'reverse': fnreverse,
    'String::from': fnfrom,
    'String::new': fnnew,
}




class Llamada(Expresion):
    def __init__(self, nombre, argumentos, linea, columna):
        super().__init__(linea, columna)
        self.nombre = nombre
        self.argumentos = argumentos  

    def evaluar(self, entorno, errores, tabla,consola):
        valores = []
        for argumento in self.argumentos:
            valor = argumento.evaluar(entorno, errores, tabla, consola)
            if valor is None:
                return None
            valores.append(valor)

        if self.nombre in FUNCIONES_EMBEBIDAS:
            try:
                return FUNCIONES_EMBEBIDAS[self.nombre](*valores)
            except TypeError:
                if len(valores) != 1:
                    errores.agregar(
                        'Semántico',
                        f"'{self.nombre}' espera 1 argumento, recibió {len(valores)}.",
                        self.linea, self.columna,
                    )
                else:
                    errores.agregar(
                        'Semántico',
                        f"'{self.nombre}' no admite un argumento de tipo "
                        f"{tipo_de_valor(valores[0]) or 'desconocido'}.",
                        self.linea, self.columna,
                    )
                return None

        if not entorno.existe(self.nombre):
            errores.agregar(
                'Semántico',
                f"La función '{self.nombre}' no ha sido declarada.",
                self.linea, self.columna,
            )
            return None

        funcion = entorno.buscar(self.nombre)
        if not isinstance(funcion, Funcion):
            errores.agregar(
                'Semántico',
                f"'{self.nombre}' no es una función, no se puede llamar.",
                self.linea, self.columna,
            )
            return None

        if len(valores) != len(funcion.parametros):
            errores.agregar(
                'Semántico',
                f"'{self.nombre}' espera {len(funcion.parametros)} "
                f"argumento(s), recibió {len(valores)}.",
                self.linea, self.columna,
            )
            return None

        entorno_activacion = Entorno(padre=funcion.entorno_definicion, ambito=self.nombre)
        for parametro, valor in zip(funcion.parametros, valores):
            if isinstance(valor, list):
                valor = list(valor)
            entorno_activacion.declarar(parametro.nombre, valor, tipo=parametro.tipo)

        try:
            funcion.cuerpo.ejecutar(entorno_activacion, errores, tabla, consola)
        except SenalReturn as señal:
            return señal.valor
        except SenalBreak as señal:
            errores.agregar('Semántico', "'break' usado fuera de un ciclo.",
            señal.linea, señal.columna)
        except SenalContinue as señal:
            errores.agregar('Semántico', "'continue' usado fuera de un ciclo.",
            señal.linea, señal.columna)
        return VALORES_POR_DEFECTO.get(funcion.tipo_retorno)

    def ejecutar(self, entorno, errores, tabla, consola):
        return self.evaluar(entorno, errores, tabla, consola)


class Metodo(Expresion):
    def __init__(self, objeto, nombre, argumentos, linea, columna):
        super().__init__(linea, columna)
        self.objeto = objeto
        self.nombre = nombre
        self.argumentos = argumentos

    def evaluar(self, entorno, errores, tabla, consola):
        objeto = self.objeto.evaluar(
            entorno, errores, tabla, consola
        )
        if objeto is None:
            return None
        valores = []
        for argumento in self.argumentos:
            valor = argumento.evaluar(
                entorno, errores, tabla, consola
            )
            if valor is None:
                return None
            valores.append(valor)

        # len()
        if self.nombre == "len":
            try:
                return len(objeto)
            except TypeError:
                errores.agregar(
                    "Semántico", f"El método len no es válido para " f"'{type(objeto).__name__}'.", self.linea, self.columna)
                return None

        # contains()
        if self.nombre == "contains":
            if len(valores) != 1:
                errores.agregar( "Semántico", "contains espera 1 argumento.", self.linea, self.columna)
                return None
            return valores[0] in objeto

        # uppercase
        if self.nombre == "to_uppercase":
            return objeto.upper()

        # lowercase
        if self.nombre == "to_lowercase":
            return objeto.lower()

        #replace
        if self.nombre == "replace":
            if len(valores) != 2:
                errores.agregar("Semántico", "replace espera 2 argumentos.", self.linea, self.columna)
                return None
            return objeto.replace(valores[0], valores[1])

        #split
        if self.nombre == "split":
            if len(valores) != 1:
                errores.agregar("Semántico", "split espera 1 argumento.", self.linea, self.columna)
                return None
            return objeto.split(valores[0])

        #split_whitespace
        if self.nombre == "split_whitespace":
            return objeto.split()

        #reverse
        if self.nombre == "reverse":
            if isinstance(objeto, list):
                objeto.reverse()
                return None
            if isinstance(objeto, str):
                return objeto[::-1]
            errores.agregar("Semántico", "reverse no es válido para este tipo.", self.linea, self.columna)
            return None

        errores.agregar( "Semántico", f"El método '{self.nombre}' no existe.", self.linea, self.columna)
        return None
    
    def ejecutar(self, entorno, errores, tabla, consola):
        return self.evaluar(entorno, errores, tabla, consola)


class Print(Instruccion):
    def __init__(self, formato, argumentos, linea, columna):
        super().__init__(linea, columna)
        self.formato = formato
        self.argumentos = argumentos

    def ejecutar(self, entorno, errores, tabla,consola):
        #print(">>> ENTRÓ A PRINT")
        #print("FORMATO:", repr(self.formato))
        #print("ARGUMENTOS:", self.argumentos)
        formato = self.formato
        valores = []
        for argumento in self.argumentos:
            valor = argumento.evaluar(entorno, errores, tabla, consola)
            #print("VALOR:", repr(valor))
            if valor is None:
                return
            valores.append(valor)
        #formato = formato[1:-1]
        resultado = formato
        
        for valor in valores:
            
            if "{:?}" in resultado:
                resultado = resultado.replace("{:?}", formatear(valor), 1)
            else:
                resultado = resultado.replace("{}", formatear(valor), 1)
        consola.agregar(resultado)
        print(resultado)


class VistaArreglo:
    def __init__(self, arreglo_original, inicio, fin):
        self.arreglo_original = arreglo_original
        self.inicio = inicio
        self.fin = fin   # no incluido: [inicio, fin)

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


class Slice(Expresion):
    def __init__(self, nombre, inicio, fin, linea, columna):
        super().__init__(linea, columna)
        self.nombre = nombre
        self.inicio = inicio   # Expresion
        self.fin = fin         # Expresion

    def evaluar(self, entorno, errores, tabla, consola):
        if not entorno.existe(self.nombre):
            errores.agregar(
                'Semántico',
                f"El arreglo '{self.nombre}' no ha sido declarado.",
                self.linea, self.columna,
            )
            return None

        arreglo = entorno.buscar(self.nombre)
        if not isinstance(arreglo, TIPOS_INDEXABLES):
            errores.agregar(
                'Semántico',
                f"'{self.nombre}' no es un arreglo, no se puede tomar un slice.",
                self.linea, self.columna,
            )
            return None

        inicio = self.inicio.evaluar(entorno, errores, tabla, consola)
        fin = self.fin.evaluar(entorno, errores, tabla, consola)
        if inicio is None or fin is None:
            return None

        if not (0 <= inicio <= fin <= len(arreglo)):
            errores.agregar(
                'Semántico',
                f"Rango [{inicio}..{fin}) inválido para '{self.nombre}' "
                f"(tamaño {len(arreglo)}).",
                self.linea, self.columna,
            )
            return None

        if isinstance(arreglo, VistaArreglo):
            return VistaArreglo(arreglo.arreglo_original, arreglo.inicio + inicio, arreglo.inicio + fin)
        return VistaArreglo(arreglo, inicio, fin)


class Indexado(Expresion):
    def __init__(self, nombre, indice, linea, columna):
        super().__init__(linea, columna)
        self.nombre = nombre
        self.indice = indice

    def evaluar(self, entorno, errores, tabla, consola):
        if not entorno.existe(self.nombre):
            errores.agregar(
                'Semántico',
                f"El arreglo '{self.nombre}' no ha sido declarado.",
                self.linea, self.columna,
            )
            return None

        arreglo = entorno.buscar(self.nombre)
        if not isinstance(arreglo, TIPOS_INDEXABLES):
            errores.agregar(
                'Semántico',
                f"'{self.nombre}' no es un arreglo, no se puede indexar.",
                self.linea, self.columna,
            )
            return None

        indice = self.indice.evaluar(entorno, errores, tabla, consola)
        if indice is None:
            return None

        if not (0 <= indice < len(arreglo)):
            errores.agregar(
                'Semántico',
                f"Índice {indice} fuera de rango para '{self.nombre}' "
                f"(tamaño {len(arreglo)}).",
                self.linea, self.columna,
            )
            return None

        return arreglo[indice]

def describir_tipo(valor):
    tipo_simple = tipo_de_valor(valor)
    if tipo_simple is not None:
        return tipo_simple
    if isinstance(valor, list):
        if valor:
            return f'array[{len(valor)}] of {describir_tipo(valor[0])}'
        return 'array[0] of ?'
    if isinstance(valor, dict):
        return '<registro>'
    return 'slice'  

class DeclaracionInferida(Instruccion):
    def __init__(self, nombre, expresion, constante, linea, columna):
        super().__init__(linea, columna)
        self.nombre = nombre
        self.expresion = expresion
        self.constante = constante

    def ejecutar(self, entorno, errores, tabla, consola):
        valor = self.expresion.evaluar(entorno, errores, tabla, consola)
        if valor is None:
            tipo = 'desconocido'
        else:
            tipo = describir_tipo(valor)   

        tipo = describir_tipo(valor)
        entorno.declarar(self.nombre, valor, tipo=tipo, constante=self.constante)

        tabla.registrar(
            nombre=self.nombre,
            categoria='Constante' if self.constante else 'Variable',
            tipo=tipo,
            ambito=entorno.ambito,
            linea=self.linea,
            valor=list(valor) if isinstance(valor, VistaArreglo) else valor,
        )

class DeclaracionArreglo(Instruccion):
    def __init__(self, nombre, tamano, tipo_elemento, valores_iniciales, linea, columna):
        super().__init__(linea, columna)
        self.nombre = nombre
        self.tamano = tamano
        self.tipo_elemento = tipo_elemento
        self.valores_iniciales = valores_iniciales

    def ejecutar(self, entorno, errores, tabla, consola):
        if self.valores_iniciales is not None:
            elementos = self.valores_iniciales
            if not isinstance(elementos, (list, tuple)):
                elementos = [elementos]
            valores = [
                elemento.evaluar(entorno, errores, tabla, consola)
                for elemento in elementos
            ]
            if any(v is None for v in valores):
                return
            tipo_elemento = self.tipo_elemento or tipo_de_valor(valores[0])
            tamano = len(valores)
        else:
            tamano = self.tamano
            tipo_elemento = self.tipo_elemento
            valor_por_defecto = VALORES_POR_DEFECTO.get(tipo_elemento)
            valores = [valor_por_defecto] * tamano
        tipo_declarado = f'array[{tamano}] of {tipo_elemento}'

        entorno.declarar(self.nombre, valores, tipo=tipo_declarado, constante=False)

        tabla.registrar(
            nombre=self.nombre,
            categoria='Arreglo',
            tipo=tipo_declarado,
            ambito=entorno.ambito,
            linea=self.linea,
            valor=list(valores),
        )

class AsignacionIndexada(Instruccion):
    def __init__(self, nombre, indice, expresion, linea, columna):
        super().__init__(linea, columna)
        self.nombre = nombre
        self.indice = indice
        self.expresion = expresion

    def ejecutar(self, entorno, errores, tabla, consola):
        if not entorno.existe(self.nombre):
            errores.agregar(
                'Semántico',
                f"El arreglo '{self.nombre}' no ha sido declarado.",
                self.linea, self.columna,
            )
            return

        arreglo = entorno.buscar(self.nombre)
        if not isinstance(arreglo, TIPOS_INDEXABLES):
            errores.agregar(
                'Semántico',
                f"'{self.nombre}' no es un arreglo, no se puede indexar.",
                self.linea, self.columna,
            )
            return

        indice = self.indice.evaluar(entorno, errores, tabla, consola)
        valor = self.expresion.evaluar(entorno, errores, tabla, consola)
        if indice is None or valor is None:
            return

        if not (0 <= indice < len(arreglo)):
            errores.agregar(
                'Semántico',
                f"Índice {indice} fuera de rango para '{self.nombre}' "
                f"(tamaño {len(arreglo)}).",
                self.linea, self.columna,
            )
            return
        
        arreglo[indice] = valor


VALORES_POR_DEFECTO = {
    'i32': 0,
    'f64': 0.0,
    'bool': False,
    'String': "",
    'char': Char('-'),
}

class Declaracion(Instruccion):
    def __init__(self, nombre, tipo, expresion_inicial, constante, linea, columna):
        super().__init__(linea, columna)
        self.nombre = nombre
        self.tipo = tipo
        self.expresion_inicial = expresion_inicial   
        self.constante = constante

    def ejecutar(self, entorno, errores, tabla,consola):
        if self.expresion_inicial is not None:
            valor = self.expresion_inicial.evaluar(entorno, errores, tabla,consola)
            if valor is None:
                valor = VALORES_POR_DEFECTO.get(self.tipo)
            else:
                tipo_valor = tipo_de_valor(valor)
                if tipo_valor is not None and self.tipo in VALORES_POR_DEFECTO and tipo_valor != self.tipo:
                    errores.agregar(
                        'Semántico',
                        f"No es posible asignar un valor de tipo {tipo_valor} "
                        f"a una variable de tipo {self.tipo}.",
                        self.linea, self.columna,
                    )
                    valor = VALORES_POR_DEFECTO.get(self.tipo)
        else:
            valor = VALORES_POR_DEFECTO.get(self.tipo)

        entorno.declarar(self.nombre, valor, tipo=self.tipo, constante=self.constante)

        tabla.registrar(
            nombre=self.nombre,
            categoria='Constante' if self.constante else 'Variable',
            tipo=self.tipo,
            ambito=entorno.ambito,
            linea=self.linea,
            valor=valor,
        )


class Asignacion(Instruccion):
    def __init__(self, nombre, expresion, linea, columna):
        super().__init__(linea, columna)
        self.nombre = nombre
        self.expresion = expresion

    def ejecutar(self, entorno, errores, tabla,consola):
        valor = self.expresion.evaluar(entorno, errores, tabla,consola)
        if valor is None:
            return

        if not entorno.existe(self.nombre):
            errores.agregar(
                'Semántico',
                f"La variable '{self.nombre}' no ha sido declarada.",
                self.linea, self.columna,
            )
            return

        if entorno.es_constante(self.nombre):
            errores.agregar(
                'Semántico',
                f"No es posible modificar la variable '{self.nombre}' "
                f"porque fue declarada como inmutable.",
                self.linea, self.columna,
            )
            return

        entorno.asignar(self.nombre, valor)





class Bloque(Instruccion):
    def __init__(self, instrucciones, linea, columna):
        super().__init__(linea, columna)
        self.instrucciones = instrucciones

    def ejecutar(self, entorno, errores, tabla, consola):
        entorno_local = Entorno(padre=entorno)
        for instruccion in self.instrucciones:
            if instruccion is None:
                continue
            #print(f"[DEBUG] ejecutando {type(instruccion).__name__} línea {getattr(instruccion, 'linea', '?')}")
            instruccion.ejecutar(entorno_local, errores, tabla, consola)


def verificar_condicion_booleana(valor, errores, linea, columna, de_donde):
    if valor is None:
        return False

    if tipo_de_valor(valor) != 'bool':
        errores.agregar(
            'Semántico',
            f"La condición de {de_donde} debe ser de tipo bool, "
            f"no {tipo_de_valor(valor)}.",
            linea, columna,
        )
        return False

    return True


class If(Instruccion):
    def __init__(self, condicion, bloque_si, bloque_no, linea, columna):
        super().__init__(linea, columna)
        self.condicion = condicion
        self.bloque_si = bloque_si
        self.bloque_no = bloque_no

    def ejecutar(self, entorno, errores, tabla,consola):
        valor = self.condicion.evaluar(entorno, errores, tabla, consola)
        if not verificar_condicion_booleana(valor, errores, self.linea, self.columna, "un 'if'"):
            return
        if valor:
            self.bloque_si.ejecutar(entorno, errores, tabla, consola)
        elif self.bloque_no is not None:
            self.bloque_no.ejecutar(entorno, errores, tabla, consola)


class While(Instruccion):
    def __init__(self, condicion, cuerpo, etiqueta, linea, columna):
        super().__init__(linea, columna)
        self.condicion = condicion
        self.cuerpo = cuerpo
        self.etiqueta = etiqueta

    def ejecutar(self, entorno, errores, tabla, consola):
        while True:
            valor = self.condicion.evaluar(entorno, errores, tabla, consola)
            if not verificar_condicion_booleana(valor, errores, self.linea, self.columna, "un 'while'"):
                return
            if not valor:
                break

            try:
                self.cuerpo.ejecutar(entorno, errores, tabla, consola)
            except SenalContinue as señal:
                if señal.etiqueta not in (None, self.etiqueta):
                    raise
                continue
            except SenalBreak as señal:
                if señal.etiqueta not in (None, self.etiqueta):
                    raise
                break

class Break(Instruccion):

    def __init__(self, etiqueta, linea, columna):
        super().__init__(linea, columna)
        self.etiqueta = etiqueta

    def ejecutar(self, entorno, errores, tabla, consola):
        raise SenalBreak(self.etiqueta, self.linea, self.columna)


class Continue(Instruccion):

    def __init__(self, etiqueta, linea, columna):
        super().__init__(linea, columna)
        self.etiqueta = etiqueta

    def ejecutar(self, entorno, errores, tabla, consola):
        raise SenalContinue(self.etiqueta, self.linea, self.columna)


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
        self.entorno_definicion = None   

    def ejecutar(self, entorno, errores, tabla, consola):
        self.entorno_definicion = entorno
        entorno.declarar(self.nombre, self, tipo='function', constante=True)

        firma = ', '.join(f'{p.nombre}: {p.tipo}' for p in self.parametros)
        tabla.registrar(
            nombre=self.nombre,
            categoria='Función',
            tipo=f'({firma}) -> {self.tipo_retorno}',
            ambito=entorno.ambito,
            linea=self.linea,
            valor='<función>',
        )


class Return(Instruccion):
    def __init__(self, expresion, linea, columna):
        super().__init__(linea, columna)
        self.expresion = expresion

    def ejecutar(self, entorno, errores, tabla, consola):
        valor = self.expresion.evaluar(entorno, errores, tabla, consola)
        raise SenalReturn(valor, self.linea, self.columna)


class Programa(Nodo):
    def __init__(self, nombre, bloques, linea, columna):
        super().__init__(linea, columna)
        self.nombre = nombre
        self.bloques = bloques

    def ejecutar(self, entorno, errores, tabla,consola):
        try:
            for bloque in self.bloques:
                bloque.ejecutar(entorno, errores, tabla, consola)
            if entorno.existe("main"):
                llamada_main = Llamada("main", [], self.linea, self.columna)
                llamada_main.evaluar( entorno, errores, tabla, consola)
        except SenalBreak as señal:
            errores.agregar('Semántico', "'break' usado fuera de un ciclo.",
                            señal.linea, señal.columna)
        except SenalContinue as señal:
            errores.agregar('Semántico', "'continue' usado fuera de un ciclo.",
                            señal.linea, señal.columna)
        except SenalReturn as señal:
            errores.agregar('Semántico', "'return' usado fuera de una función.",
                            señal.linea, señal.columna)

class TipoRegistro(Instruccion):
    def __init__(self, nombre, campos, linea, columna):
        super().__init__(linea, columna)
        self.nombre = nombre
        self.campos = campos   # lista de Parametro (mismo par nombre+tipo)

    def ejecutar(self, entorno, errores, tabla, consola):
        entorno.declarar(self.nombre, self, tipo='record-type', constante=True)

        firma = ', '.join(f'{c.nombre}: {c.tipo}' for c in self.campos)
        tabla.registrar(
            nombre=self.nombre,
            categoria='Tipo',
            tipo=f'record {{ {firma} }}',
            ambito=entorno.ambito,
            linea=self.linea,
            valor='<tipo>',
        )


class DeclaracionRegistro(Instruccion):
    def __init__(self, nombre, nombre_tipo, linea, columna):
        super().__init__(linea, columna)
        self.nombre = nombre
        self.nombre_tipo = nombre_tipo

    def ejecutar(self, entorno, errores, tabla, consola):
        if not entorno.existe(self.nombre_tipo):
            errores.agregar(
                'Semántico',
                f"El tipo '{self.nombre_tipo}' no ha sido declarado.",
                self.linea, self.columna,
            )
            return

        definicion = entorno.buscar(self.nombre_tipo)
        if not isinstance(definicion, TipoRegistro):
            errores.agregar(
                'Semántico',
                f"'{self.nombre_tipo}' no es un tipo record.",
                self.linea, self.columna,
            )
            return

        valores = {campo.nombre: VALORES_POR_DEFECTO.get(campo.tipo) for campo in definicion.campos}
        entorno.declarar(self.nombre, valores, tipo=self.nombre_tipo, constante=False)

        tabla.registrar(
            nombre=self.nombre,
            categoria='Registro',
            tipo=self.nombre_tipo,
            ambito=entorno.ambito,
            linea=self.linea,
            valor=dict(valores),
        )

class AsignacionCampo(Instruccion):
    """objeto.campo := expresion;"""

    def __init__(self, nombre_objeto, nombre_campo, expresion, linea, columna):
        super().__init__(linea, columna)
        self.nombre_objeto = nombre_objeto
        self.nombre_campo = nombre_campo
        self.expresion = expresion

    def ejecutar(self, entorno, errores, tabla, consola):
        if not entorno.existe(self.nombre_objeto):
            errores.agregar(
                'Semántico',
                f"'{self.nombre_objeto}' no ha sido declarado.",
                self.linea, self.columna,
            )
            return

        objeto = entorno.buscar(self.nombre_objeto)
        if not isinstance(objeto, dict):
            errores.agregar(
                'Semántico',
                f"'{self.nombre_objeto}' no es un registro, no tiene campos.",
                self.linea, self.columna,
            )
            return

        if self.nombre_campo not in objeto:
            errores.agregar(
                'Semántico',
                f"'{self.nombre_objeto}' no tiene un campo llamado '{self.nombre_campo}'.",
                self.linea, self.columna,
            )
            return

        valor = self.expresion.evaluar(entorno, errores, tabla, consola)
        if valor is None:
            return

        objeto[self.nombre_campo] = valor

class Estructura(Expresion):
    def __init__(self, nombre_tipo, campos, linea, columna):
        super().__init__(linea, columna)
        self.nombre_tipo = nombre_tipo
        self.campos = campos 

    def evaluar(self, entorno, errores, tabla, consola):
        valores = {}
        for nombre, expresion in self.campos:
            valor = expresion.evaluar(entorno, errores, tabla, consola)
            if valor is None:
                return None
            valores[nombre] = valor
        return valores


class AccesoCampo(Expresion):
    def __init__(self, objeto, campo, linea, columna):
        super().__init__(linea, columna)
        self.objeto = objeto
        self.campo = campo

    def evaluar(self, entorno, errores, tabla, consola):
        base = self.objeto.evaluar(entorno, errores, tabla, consola)
        if base is None:
            return None
        if not isinstance(base, dict):
            errores.agregar('Semántico', f"No se puede acceder al campo '{self.campo}' porque el valor no es un registro.", self.linea, self.columna)
            return None
        if self.campo not in base:
            errores.agregar('Semántico', f"El registro no tiene un campo llamado '{self.campo}'.", self.linea, self.columna)
            return None
        return base[self.campo]



def formatear(valor, dentro_de_lista=False):
    if isinstance(valor, bool):
        return 'true' if valor else 'false'
    if isinstance(valor, list):
        return '[' + ', '.join(formatear(elemento, dentro_de_lista=True) for elemento in valor) + ']'
    if isinstance(valor, str) and dentro_de_lista:
        return f'"{valor}"'
    return str(valor)