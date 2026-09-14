class Entorno:
    def __init__(self, padre=None, ambito=None):
        self.variables = {}
        self.padre = padre
        if ambito is not None:
            self.ambito = ambito
        elif padre is not None:
            self.ambito = padre.ambito
        else:
            self.ambito = 'programa'

    def declarar(self, nombre, valor, tipo=None, constante=False):
        self.variables[nombre] = {
            'valor': valor,
            'tipo': tipo,
            'constante': constante,
        }

    def existe(self, nombre):
        if nombre in self.variables:
            return True
        if self.padre is not None:
            return self.padre.existe(nombre)
        return False

    def es_constante(self, nombre):
        if nombre in self.variables:
            return self.variables[nombre]['constante']
        return self.padre.es_constante(nombre)

    def tipo_de(self, nombre):
        if nombre in self.variables:
            return self.variables[nombre]['tipo']
        return self.padre.tipo_de(nombre)

    def asignar(self, nombre, valor):
        if nombre in self.variables:
            self.variables[nombre]['valor'] = valor
            return
        self.padre.asignar(nombre, valor)

    def buscar(self, nombre):
        if nombre in self.variables:
            return self.variables[nombre]['valor']
        return self.padre.buscar(nombre)


if __name__ == '__main__':
    global_ = Entorno()
    global_.declarar('total', 100, tipo='integer', constante=False)
    print(f"Entorno global: ambito={global_.ambito!r}")

    bloque_anidado = Entorno(padre=global_)
    print(f"Entorno de un bloque anidado en 'programa': ambito={bloque_anidado.ambito!r}")

    activacion = Entorno(padre=global_, ambito='miFuncion')
    print(f"Entorno de activación de 'miFuncion': ambito={activacion.ambito!r}, "
        f"padre es el entorno de definición: {activacion.padre is global_}")