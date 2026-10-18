import graphviz

from ast_nodes import Nodo
from valores import formatear


IGNORADOS = {'linea', 'columna'}


def generar_dot(raiz):
    lineas = [
        'digraph AST {',
        '  node [shape=box, fontname="Courier New"];',
    ]
    contador = [0]   

    def recorrer(nodo):
        mio = f'n{contador[0]}'
        contador[0] += 1

        etiquetas = []
        hijos = []

        for nombre, valor in vars(nodo).items():
            if nombre in IGNORADOS:
                continue
            if valor is None:
                continue
            if isinstance(valor, Nodo):
                hijos.append((nombre, valor))
            elif isinstance(valor, list):
                for elemento in valor:
                    if isinstance(elemento, Nodo):
                        hijos.append((nombre, elemento))
            else:
                etiquetas.append(formatear(valor))

        titulo = escapar(type(nodo).__name__)
        if etiquetas:
            titulo += '\\n' + escapar(' '.join(etiquetas))

        lineas.append(f'  {mio} [label="{titulo}"];')

        for nombre, hijo in hijos:
            suyo = recorrer(hijo)
            lineas.append(f'  {mio} -> {suyo} [label="{nombre}"];')

        return mio

    recorrer(raiz)
    lineas.append('}')
    return '\n'.join(lineas)


def escapar(texto):
    return texto.replace('\\', '\\\\').replace('"', '\\"')


def renderizar_png(texto_dot, ruta_salida='ast.png'):
    grafo = graphviz.Source(texto_dot)
    try:
        return grafo.render(outfile=ruta_salida, cleanup=True)
    except graphviz.ExecutableNotFound:
        return None


if __name__ == '__main__':
    from parser import parsear

    arbol = parsear("""program Demo;
begin
  writeln(2 + 3 * 4);
end.
""")
    texto = generar_dot(arbol)
    print(texto)

    ruta = renderizar_png(texto, 'ast.png')
    if ruta:
        print(f"\nPNG generado en: {ruta}")
    else:
        print("\nNo se encontró el programa 'dot' del sistema ")