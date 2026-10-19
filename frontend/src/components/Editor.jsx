/* Editor.jsx: Componente para el área de edición de código, donde los usuarios pueden escribir su 
código. */
import { useRef } from "react";
function Editor({ contenidoEditor, setContenidoEditor }) {

  const textareaRef = useRef(null);
  const lineasRef = useRef(null);
  const lineas = contenidoEditor.split("\n").length;
  const sincronizarScroll = () => {
    if (lineasRef.current && textareaRef.current) {
      lineasRef.current.scrollTop = textareaRef.current.scrollTop;
    }
  };

  return (
    <div className="editor">

      <div
        className="numeros-linea"
        ref={lineasRef}
      >
        {Array.from(
          { length: lineas },
          (_, index) => (
            <div key={index}>
              {index + 1}
            </div>
          )
        )}
      </div>

      <textarea
        ref={textareaRef}
        value={contenidoEditor}
        onChange={(e) => setContenidoEditor(e.target.value)}
        onScroll={sincronizarScroll}
        placeholder="Escribe tu código aquí..."
        spellCheck={false}
      />

    </div>
  );
}

export default Editor;