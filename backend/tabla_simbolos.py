import os
class TablaSimbolos:

    def __init__(self):
        self.filas = []

    def registrar(self, nombre, categoria, tipo, ambito, linea, valor):
        self.filas.append({
            'nombre': nombre,
            'categoria': categoria,
            'tipo': tipo,
            'ambito': ambito,
            'linea': linea,
            'valor': valor,
        })

    def imprimir(self):
        if not self.filas:
            print("(tabla de símbolos vacía)")
            return

        encabezado = f"{'#':>3} {'Identificador':<15} {'Categoría':<10} {'Tipo':<10} {'Ámbito':<10} {'Línea':>6} {'Valor'}"
        print(encabezado)
        print('-' * len(encabezado))
        for numero, fila in enumerate(self.filas, start=1):
            print(f"{numero:>3} {fila['nombre']:<15} {fila['categoria']:<10} "
                f"{fila['tipo']:<10} {fila['ambito']:<10} {fila['linea']:>6} "
                f"{fila['valor']}")

    def generar_reporte_html(self): 
            html = ""
            html += "<html>"
            html += "<head>"
            html += "<title>Tabla de Símbolos</title>"
            html += "</head>"
            html += "<body>"
            html += "<h1>Tabla de Símbolos</h1>"
            html += """
            <table border='1'>
                <tr>
                    <th>No.</th>
                    <th>Identificador</th>
                    <th>Categoría</th>
                    <th>Tipo</th>
                    <th>Ámbito</th>
                    <th>Línea</th>
                    <th>Valor</th>
                </tr>
            """
    
            contador = 1
    
            for token in self.filas:
                html += "<tr>"
                html += f"<td>{contador}</td>"
                html += f"<td>{token['nombre']}</td>"
                html += f"<td>{token['categoria']}</td>"
                html += f"<td>{token['tipo']}</td>"
                html += f"<td>{token['ambito']}</td>"
                html += f"<td>{token['linea']}</td>"
                html += f"<td>{token['valor']}</td>"
                html += "</tr>"
                contador += 1
    
            html += "</table>"
            html += "</body>"
            html += "</html>"
            os.makedirs("reportes", exist_ok=True)
            with open("reportes/tabla_simbolos.html", "w", encoding="utf-8") as archivo:
                archivo.write(html)
    
    def guardar_archivo_html(self, contenido, nombre_archivo):
            try:
                with open(
                    nombre_archivo,
                    "w",
                    encoding="utf-8"
                ) as archivo:
                    archivo.write(contenido)
            except Exception as e:
                print(f"Error al guardar el archivo HTML: {e}")
if __name__ == '__main__':
    tabla = TablaSimbolos()
    tabla.registrar('contador', 'Variable', 'integer', 'programa', 1, 10)
    tabla.registrar('PI', 'Constante', 'real', 'programa', 2, 3.14)
    tabla.imprimir()
    tabla.generar_reporte_html()
