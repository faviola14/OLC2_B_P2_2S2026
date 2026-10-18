import os 
class TablaTokens:

    def __init__(self):
        self.tokens = []

    def registrar(self, token, valor, linea, columna):
        self.tokens.append({
            'token': token,
            'valor': valor,
            'linea': linea,
            'columna': columna,
        })

    def imprimir(self):
        if not self.tokens:
            print("(tabla de tokens vacía)")
            return

        encabezado = f"{'#':>3} {'Token':<15} {'Valor':<15} {'Línea':>6} {'Columna':>8}"
        print(encabezado)
        print('-' * len(encabezado))
        for numero, token in enumerate(self.tokens, start=1):
            print(f"{numero:>3} {token['token']:<15} {token['valor']:<15} "
                f"{token['linea']:>6} {token['columna']:>8}")

    def generar_reporte_html(self): 
        html = ""
        html += "<html>"
        html += "<head>"
        html += "<title>Tabla de Tokens</title>"
        html += "</head>"
        html += "<body>"
        html += "<h1>Tabla de Tokens</h1>"
        html += """
        <table border='1'>
            <tr>
                <th>No.</th>
                <th>Token</th>
                <th>Valor</th>
                <th>Línea</th>
                <th>Columna</th>
            </tr>
        """

        contador = 1

        for token in self.tokens:
            html += "<tr>"
            html += f"<td>{contador}</td>"
            html += f"<td>{token['token']}</td>"
            html += f"<td>{token['valor']}</td>"
            html += f"<td>{token['linea']}</td>"
            html += f"<td>{token['columna']}</td>"
            html += "</tr>"
            contador += 1

        html += "</table>"
        html += "</body>"
        html += "</html>"
        os.makedirs("reportes", exist_ok=True)
        with open("reportes/tabla_tokens.html", "w", encoding="utf-8") as archivo:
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

if __name__ == "__main__":
    tabla_tokens = TablaTokens()
    tabla_tokens.registrar("if", "Palabra Reservada", 1, 1)
    tabla_tokens.registrar("x", "Identificador", 1, 4)
    tabla_tokens.registrar("==", "Operador Relacional", 1, 6)
    tabla_tokens.registrar("10", "Número", 1, 9)
    tabla_tokens.registrar("{", "Delimitador", 1, 11)
    tabla_tokens.registrar("}", "Delimitador", 2, 1)

    print("=== TABLA DE TOKENS ===")
    tabla_tokens.imprimir()

    print("\n=== GENERANDO REPORTE HTML ===")
    tabla_tokens.generar_reporte_html()
    print("Reporte HTML generado: tabla_tokens.html")