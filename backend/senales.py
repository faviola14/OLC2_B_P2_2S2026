class SenalBreak(Exception):

    def __init__(self, etiqueta, linea, columna):
        self.etiqueta = etiqueta   
        self.linea = linea
        self.columna = columna


class SenalContinue(Exception):

    def __init__(self, etiqueta, linea, columna):
        self.etiqueta = etiqueta
        self.linea = linea
        self.columna = columna


class SenalReturn(Exception):

    def __init__(self, valor, linea, columna):
        self.valor = valor
        self.linea = linea
        self.columna = columna