/* Barra.jsx: Componente que contiene los botones para ejecutar el código, guardar archivos y generar 
reportes. */
function Barra({ ejecutar, reporteHTML, guardarArchivo }) {
  return (
    <div className="barra">
      <button className="btn ejecutar" onClick={ejecutar}>Ejecutar</button>

      <button className="btn" onClick={guardarArchivo}>
        Guardar
      </button>

      <button
        className="btn"
        onClick={() => window.open("http://localhost:3000/reportes/ast.png", "_blank")}>
        Árbol AST
      </button>

      <button
        className="btn"
        onClick={() => window.open("http://localhost:3000/reportes/tabla_tokens.html", "_blank")}>
        Tabla de Tokens
      </button>

      <button
        className="btn"
        onClick={() => window.open("http://localhost:3000/reportes/tabla_simbolos.html", "_blank")}>
        Tabla de Símbolos
      </button>

      <button
        className="btn"
      onClick={() => window.open("http://localhost:3000/reportes/tabla_errores.html", "_blank")}>
        Tabla de Errores
      </button>
    </div>
  );
}

export default Barra;