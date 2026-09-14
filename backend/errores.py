class ListaErrores:
    def __init__(self):
        self.errores = []

    def agregar(self, tipo, descripcion, linea, columna):
        self.errores.append({
            'tipo': tipo,
            'descripcion': descripcion,
            'linea': linea,
            'columna': columna,
        })

    def hay_errores(self):
        return len(self.errores) > 0

    def imprimir(self):
        if not self.hay_errores():
            print("Sin errores semánticos.")
            return

        for error in sorted(self.errores, key=lambda e: (e['linea'], e['columna'])):
            print(f"[Error {error['tipo']}] Línea {error['linea']}, "
                f"Columna {error['columna']}")
            print(f"  {error['descripcion']}")

    def generar_reporte_html(self): 
        html = ""
        html += "<html>"
        html += "<head>"
        html += "<title>Tabla de Errores</title>"
        html += "</head>"
        html += "<body>"
        html += "<h1>Tabla de Errores</h1>"
        html += """
        <table border='1'>
            <tr>
                <th>No.</th>
                <th>Tipo</th>
                <th>Descripción</th>
                <th>Línea</th>
                <th>Columna</th>
            </tr>
        """

        contador = 1

        for error in sorted(self.errores, key=lambda e: (e['linea'], e['columna'])):
            html += "<tr>"
            html += f"<td>{contador}</td>"
            html += f"<td>{error['tipo']}</td>"
            html += f"<td>{error['descripcion']}</td>"
            html += f"<td>{error['linea']}</td>"
            html += f"<td>{error['columna']}</td>"
            html += "</tr>"
            contador += 1

        html += "</table>"
        html += "</body>"
        html += "</html>"

        with open("reportes/tabla_errores.html", "w", encoding="utf-8") as archivo:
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
    errores = ListaErrores()

    errores.agregar('Semántico', "La variable 'total' no ha sido declarada.", 3, 15)
    errores.agregar('Semántico', "No es posible modificar la variable 'PI' porque es inmutable.", 7, 5)

    print(f"¿Hubo errores? {errores.hay_errores()}\n")
    errores.imprimir()
    errores.generar_reporte_html()