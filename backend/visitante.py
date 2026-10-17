class Visitante:
    etiqueta = 'visitante'
    def visitar(self, nodo):
        if nodo is None:
            return None
        metodo = getattr(self, f'visitar_{type(nodo).__name__}', None)
        if metodo is None:
            return self.no_implementado(nodo)
        return metodo(nodo)

    def visitar_lista(self, nodos):
        return [self.visitar(n) for n in nodos]

    def no_implementado(self, nodo):
        raise NotImplementedError(
            f"[{self.etiqueta}] Todavía no sé qué hacer con: "
            f"{type(nodo).__name__} (línea {getattr(nodo, 'linea', '?')})."
        )
    def visitar_Programa(self, nodo):
        return self.no_implementado(nodo)

    def visitar_Literal(self, nodo):
        return self.no_implementado(nodo)

    def visitar_ArregloLiteral(self, nodo):
        return self.no_implementado(nodo)

    def visitar_Variable(self, nodo):
        return self.no_implementado(nodo)

    def visitar_Aritmetica(self, nodo):
        return self.no_implementado(nodo)

    def visitar_Comparacion(self, nodo):
        return self.no_implementado(nodo)

    def visitar_Logica(self, nodo):
        return self.no_implementado(nodo)

    def visitar_Negacion(self, nodo):
        return self.no_implementado(nodo)

    def visitar_Diferente(self, nodo):
        return self.no_implementado(nodo)

    def visitar_Llamada(self, nodo):
        return self.no_implementado(nodo)

    def visitar_Metodo(self, nodo):
        return self.no_implementado(nodo)

    def visitar_Indexado(self, nodo):
        return self.no_implementado(nodo)

    def visitar_Slice(self, nodo):
        return self.no_implementado(nodo)

    def visitar_Estructura(self, nodo):
        return self.no_implementado(nodo)

    def visitar_AccesoCampo(self, nodo):
        return self.no_implementado(nodo)

    def visitar_Declaracion(self, nodo):
        return self.no_implementado(nodo)

    def visitar_DeclaracionInferida(self, nodo):
        return self.no_implementado(nodo)

    def visitar_DeclaracionArreglo(self, nodo):
        return self.no_implementado(nodo)

    def visitar_DeclaracionRegistro(self, nodo):
        return self.no_implementado(nodo)

    def visitar_Asignacion(self, nodo):
        return self.no_implementado(nodo)

    def visitar_AsignacionCompuesta(self, nodo):
        return self.no_implementado(nodo)

    def visitar_AsignacionIndexada(self, nodo):
        return self.no_implementado(nodo)

    def visitar_AsignacionCampo(self, nodo):
        return self.no_implementado(nodo)

    def visitar_Bloque(self, nodo):
        return self.no_implementado(nodo)

    def visitar_If(self, nodo):
        return self.no_implementado(nodo)

    def visitar_While(self, nodo):
        return self.no_implementado(nodo)

    def visitar_Loop(self, nodo):
        return self.no_implementado(nodo)

    def visitar_Dowhile(self, nodo):
        return self.no_implementado(nodo)

    def visitar_Match(self, nodo):
        return self.no_implementado(nodo)

    def visitar_OpcionMatch(self, nodo):
        return self.no_implementado(nodo)

    def visitar_Break(self, nodo):
        return self.no_implementado(nodo)

    def visitar_Continue(self, nodo):
        return self.no_implementado(nodo)

    def visitar_Return(self, nodo):
        return self.no_implementado(nodo)

    def visitar_Funcion(self, nodo):
        return self.no_implementado(nodo)

    def visitar_Parametro(self, nodo):
        return self.no_implementado(nodo)

    def visitar_TipoRegistro(self, nodo):
        return self.no_implementado(nodo)

    def visitar_Print(self, nodo):
        return self.no_implementado(nodo)

def nodos_concretos():
    import inspect
    import ast_nodes
    return sorted(
        nombre for nombre, clase in vars(ast_nodes).items()
        if inspect.isclass(clase)
        and issubclass(clase, ast_nodes.Nodo)
        and not inspect.isabstract(clase)
        and clase.__module__ == ast_nodes.__name__
        and nombre not in ('Nodo', 'Instruccion', 'Expresion', 'NodoBloque')
    )

def verificar_cobertura(visitante_cls=Visitante):
    return [n for n in nodos_concretos()
            if not hasattr(visitante_cls, f'visitar_{n}')]


if __name__ == '__main__':
    faltan = verificar_cobertura()
    if faltan:
        print('Nodos sin método visitar_X:', faltan)
    else:
        print(f'OK: {len(nodos_concretos())} nodos cubiertos.')

