/* ConsolaARM64.jsx: Componente para mostrar el código ARM64 generado*/
function ConsolaARM({ outputARM }) {
    return (
    <div className="consolaARM">
        <h4 className="nombreConsola"> Código ARM64 generado: </h4>
        <div className="outputARM">
        <pre>{outputARM}</pre>
        </div>
    </div>
    );
}
export default ConsolaARM;