class Consola:

    def __init__(self):
        self.consola = []

    def agregar(self, mensaje):
        self.consola.append(mensaje)

    def obtener(self):
        return "\n".join(self.consola)

    def imprimir(self):
        print(self.obtener())

if __name__ == '__main__':
    consola = Consola()

    resultado = "Hola mundo"
    consola.agregar(resultado)

    print(consola.obtener())
    consola.imprimir()