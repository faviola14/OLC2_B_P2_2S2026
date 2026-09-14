/* Editor.jsx: Componente para el área de edición de código, donde los usuarios pueden escribir su 
código. */
function Editor({ contenidoEditor, setContenidoEditor }) {
  return (
    <div className="editor">
      <textarea
        value={contenidoEditor}
        onChange={(e) => setContenidoEditor(e.target.value)}
        placeholder="Escribe tu código aquí..."
        style={{ width: "100%", height: "280px" }}
      />
    </div>
  );
}

export default Editor;