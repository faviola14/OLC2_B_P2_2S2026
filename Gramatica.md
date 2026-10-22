# Gramática del Lenguaje

## Forma BNF

### Gramática BNF

```bnf
<programa> ::= <elementos>

<elementos> ::= <elementos> <elemento>
              | <error> LLAVEDER
              | <empty>

<elemento> ::= <funcion>
             | <struct>

<funcion> ::= FUNCION IDENTIFICADOR PARENTESISIZQ <parametros> PARENTESISDER <retorno> <bloque>
            | FUNCION MAIN PARENTESISIZQ <parametros> PARENTESISDER <retorno> <bloque>

<parametros> ::= <listaparametros>
               | <empty>

<listaparametros> ::= <parametro>
                    | <parametro> COMA <listaparametros>

<parametro> ::= IDENTIFICADOR DOSPUNTOS <tipot>

<retorno> ::= FLECHA <tipot>
            | <empty>

<llamadafuncion> ::= IDENTIFICADOR PARENTESISIZQ <argumentos> PARENTESISDER

<argumentos> ::= <expresion>
               | <expresion> COMA <argumentos>
               | <empty>

<bloque> ::= LLAVEIZQ <instrucciones> LLAVEDER
           | LLAVEIZQ LLAVEDER

<instrucciones> ::= <instruccion> <instrucciones>
                  | <instruccion>

<instruccion> ::= <variable> PUNTOYCOMA
                | <arreglo> PUNTOYCOMA
                | <if>
                | <match>
                | <asignacioncampo> PUNTOYCOMA
                | <asignacion> PUNTOYCOMA
                | <operadoresasignacion> PUNTOYCOMA
                | <llamadafuncion> PUNTOYCOMA
                | <expresion> PUNTOYCOMA
                | <slicecompleto> PUNTOYCOMA
                | <print> PUNTOYCOMA
                | <asignacionindexada> PUNTOYCOMA
                | <loop>
                | <while>
                | <dowhile>
                | <break> PUNTOYCOMA
                | <continue> PUNTOYCOMA
                | <return> PUNTOYCOMA
                | <bloque>
                | error PUNTOYCOMA

<instruccionesmatch> ::= <instruccionmatch> <instruccionesmatch>
                        | <instruccionmatch>

<instruccionmatch> ::= <variable>
                      | <arreglo>
                      | <if>
                      | <match>
                      | <asignacion>
                      | <operadoresasignacion>
                      | <llamadafuncion>
                      | <expresion>
                      | <asignacionindexada>
                      | <slicecompleto>
                      | <asignacioncampo>
                      | <print>
                      | <loop>
                      | <while>
                      | <dowhile>
                      | <break>
                      | <continue>
                      | <return>
                      | <bloque>

<variable> ::= LET MUT IDENTIFICADOR <inicializacion>
             | LET IDENTIFICADOR <inicializacion>
             | LET MUT IDENTIFICADOR
             | LET IDENTIFICADOR

<inicializacion> ::= DOSPUNTOS <tipot> IGUAL <expresion>
                   | IGUAL <expresion>
                   | DOSPUNTOS <tipot>
                   | IGUAL <estructura>

<tipot> ::= TIPO
          | <arreglotipo>
          | IDENTIFICADOR

<arreglo> ::= LET IDENTIFICADOR DOSPUNTOS <arreglotipo> IGUAL <arregloasignacion>
            | LET MUT IDENTIFICADOR DOSPUNTOS <arreglotipo> IGUAL <arregloasignacion>
            | LET MUT IDENTIFICADOR IGUAL <arregloasignacion>
            | LET IDENTIFICADOR IGUAL <arregloasignacion>
            | LET IDENTIFICADOR DOSPUNTOS <arreglotipo> IGUAL <llamadafuncion>
            | LET MUT IDENTIFICADOR DOSPUNTOS <arreglotipo> IGUAL <llamadafuncion>

<arreglotipo> ::= CORCHETEIZQ <tipot> PUNTOYCOMA <expresion> CORCHETEDER

<arregloasignacion> ::= CORCHETEIZQ <lista> CORCHETEDER
                      | CORCHETEIZQ <expresion> PUNTOYCOMA ENTERO CORCHETEDER

<indexado> ::= IDENTIFICADOR CORCHETEIZQ <expresion> CORCHETEDER
             | <indexado> CORCHETEIZQ <expresion> CORCHETEDER

<slicecompleto> ::= LET IDENTIFICADOR IGUAL <slice>

<slice> ::= IGRIEGA IDENTIFICADOR CORCHETEIZQ <expresion> PUNTO PUNTO <expresion> CORCHETEDER

<asignacion> ::= IDENTIFICADOR IGUAL <expresion>

<asignacionindexada> ::= <indexado> IGUAL <expresion>

<expresion> ::= <literal>
              | IDENTIFICADOR
              | <arregloasignacion>
              | <llamadafuncion>
              | <indexado>
              | PARENTESISIZQ <expresion> PARENTESISDER
              | <expresion> MAS <expresion>
              | <expresion> MENOS <expresion>
              | <expresion> ASTERISCO <expresion>
              | <expresion> BARRA <expresion>
              | <expresion> MOD <expresion>
              | <expresion> MAYOR <expresion>
              | <expresion> MENOR <expresion>
              | <expresion> MAYORIGUAL <expresion>
              | <expresion> MENORIGUAL <expresion>
              | <expresion> IGUALIGUAL <expresion>
              | <expresion> DIFERENTEIGUAL <expresion>
              | <expresion> AND <expresion>
              | <expresion> OR <expresion>
              | <expresion> PUNTO IDENTIFICADOR PARENTESISIZQ <argumentos> PARENTESISDER
              | <expresion> PUNTO IDENTIFICADOR
              | MENOS <expresion>
              | DIFERENTE <expresion>

<literal> ::= ENTERO
            | FLOAT
            | STRING
            | RAW_STRING
            | TRUE
            | CHAR
            | FALSE

<expresionlista> ::= <expresion>
                   | <expresion> COMA <expresionlista>

<print> ::= PRINTLN PARENTESISIZQ STRING COMA <argumentos> PARENTESISDER
          | PRINTLN PARENTESISIZQ STRING PARENTESISDER
          | <printvariable>

<printvariable> ::= PRINTLN PARENTESISIZQ <expresion> PARENTESISDER

<if> ::= IF <expresion> <bloque> <elses>

<elses> ::= ELSE IF <expresion> <bloque> <elses>
          | ELSE <bloque>
          | <empty>

<match> ::= MATCH <expresion> LLAVEIZQ <opcionesmatch> LLAVEDER

<opcionesmatch> ::= <opcionesmatch> <opcionmatch>
                  | <opcionmatch>

<opcionmatch> ::= ENTERO FLECHADOBLE <instruccionesmatch> COMA
                | GUIONBAJO FLECHADOBLE <instruccionesmatch> COMA

<loop> ::= <tag> DOSPUNTOS LOOP <bloque>
         | LOOP <bloque>

<tag> ::= COMILLA IDENTIFICADOR

<while> ::= WHILE <expresion> <bloque>

<dowhile> ::= LOOP <bloque> WHILE <expresion>

<break> ::= BREAK
          | BREAK <tag>

<continue> ::= CONTINUE
            | CONTINUE <tag>

<return> ::= RETURN
           | RETURN <expresion>

<lista> ::= <expresionlista>
          | <empty>

<estructura> ::= IDENTIFICADOR LLAVEIZQ <camposvarios> LLAVEDER

<struct> ::= STRUCT IDENTIFICADOR LLAVEIZQ <campos> LLAVEDER

<campos> ::= <campo> COMA <campos>
           | <campo> COMA
           | <campo>

<campo> ::= IDENTIFICADOR DOSPUNTOS <tipot>

<camposvarios> ::= <campovalor> COMA <camposvarios>
                 | <campovalor> COMA
                 | <campovalor>

<campovalor> ::= IDENTIFICADOR DOSPUNTOS <expresion>
               | IDENTIFICADOR DOSPUNTOS <estructura>

<operadoresasignacion> ::= IDENTIFICADOR MASIGUAL <expresion>
                         | IDENTIFICADOR MENOSIGUAL <expresion>
                         | IDENTIFICADOR ASTERISCOIGUAL <expresion>
                         | IDENTIFICADOR BARRAIGUAL <expresion>
                         | IDENTIFICADOR MODIGUAL <expresion>

<asignacioncampo> ::= <expresion> PUNTO IDENTIFICADOR IGUAL <expresion>

<empty> ::= ε
```
