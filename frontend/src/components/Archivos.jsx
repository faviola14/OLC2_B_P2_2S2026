/* Archivos.jsx: Componente para gestionar la lista de archivos, incluyendo selección, eliminación, 
creación y subida de archivos. */
function Archivos({ archivos, seleccionarArchivo, eliminarArchivo, crearArchivo, subirArchivo, fileInputRef, archivoActivo }) {
  return (
    <div className="archivos">

      <div className="infoAplicacion">

        <img src="/pom.png" alt="OxigenScript" className="logoAplicacion"/>
        
        <div className="textoAplicacion">

          <div className="nombreAplicacion">
            OxigenScript
          </div>

          <div className="descripcionAplicacion">
            Intérprete de un lenguaje inspirado en Rust
          </div>

        </div>

      </div>

      
      <h3>Archivos</h3>

      <button className="btnA" onClick={() => fileInputRef.current.click()}>
        + Subir Archivo
      </button>

      <button className="btnA" onClick={crearArchivo}>
        + Nuevo Archivo
      </button>

      <input
        type="file"
        ref={fileInputRef}
        style={{ display: "none" }}
        onChange={subirArchivo}
      />

      <div className="lista-archivos">
      <ul> 
        {archivos.map((archivo, index) => ( 
          <li key={index} className={`archivo-item ${archivoActivo?.nombre === archivo.nombre ? "activo" : ""}`}>
            
            <span onClick={() => seleccionarArchivo(archivo)}>
              <i className="fa-solid fa-heart" style={{ color: "rgb(177, 151, 252)" }}></i>
              {archivo.nombre}
            </span>

            <button
              className="btn-eliminar"
              onClick={() => eliminarArchivo(archivo)}
            >
              <i className="fa-solid fa-x" style={{ color: "rgb(247, 1, 1)" }}></i>
            </button>

          </li>
          
        ))}
      </ul>
      </div>
    </div>
  );
}

export default Archivos;