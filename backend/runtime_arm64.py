def _mayus_minus(nombre, desde, hasta, op, descripcion):
    return f'''
// ----------------------------------------------------------
// {nombre}: copia el String de x0 {descripcion}
//   entrada: x0 = String    salida: x0 = String nuevo (malloc)
// ----------------------------------------------------------
{nombre}:
    stp x29, x30, [sp, #-32]!
    mov x29, sp
    stp x19, x20, [sp, #16]
    mov x19, x0                  // x19 = origen
    bl strlen
    add x0, x0, #1               // + el byte 0 del final
    bl malloc
    mov x20, x0                  // x20 = destino
    mov x1, x19                  // x1 = lee
    mov x2, x20                  // x2 = escribe
.L{nombre}_bucle:
    ldrb w3, [x1], #1
    cmp w3, #{desde}
    b.lt .L{nombre}_copiar
    cmp w3, #{hasta}
    b.gt .L{nombre}_copiar
    {op} w3, w3, #32             // cambia la letra
.L{nombre}_copiar:
    strb w3, [x2], #1
    cbnz w3, .L{nombre}_bucle
    mov x0, x20
    ldp x19, x20, [sp, #16]
    ldp x29, x30, [sp], #32
    ret
'''

def _random(cadena):
    return '''
// ----------------------------------------------------------
// rt_random: entero aleatorio en [x0, x1] (ambos incluidos)
//   entrada: x0 = mínimo, x1 = máximo    salida: x0
//   La primera vez siembra rand() con time(NULL).
// ----------------------------------------------------------
rt_random:
    stp x29, x30, [sp, #-32]!
    mov x29, sp
    stp x19, x20, [sp, #16]
    mov x19, x0                  // x19 = mínimo
    mov x20, x1                  // x20 = máximo
    adrp x2, rt_sembrado
    add x2, x2, :lo12:rt_sembrado
    ldr x3, [x2]
    cbnz x3, .Lrnd_listo         // ya estaba sembrado
    mov x3, #1
    str x3, [x2]
    mov x0, #0
    bl time                      // x0 = segundos actuales
    bl srand
.Lrnd_listo:
    sub x1, x20, x19
    add x1, x1, #1               // x1 = cantidad de valores posibles
    cmp x1, #1
    b.lt .Lrandom_rango          // máximo < mínimo: error en ejecución
    bl rand
    sxtw x0, w0
    sub x1, x20, x19             // (bl rand pisó x1)
    add x1, x1, #1
    sdiv x2, x0, x1
    msub x0, x2, x1, x0          // x0 = rand() % cantidad
    add x0, x0, x19              // + mínimo
    ldp x19, x20, [sp, #16]
    ldp x29, x30, [sp], #32
    ret
'''

def _replace(cadena):
    return '''
// ----------------------------------------------------------
// rt_replace: reemplaza TODAS las apariciones de x1 por x2 en el String x0
//   entrada: x0 = texto, x1 = buscar, x2 = reemplazo
//   salida:  x0 = String nuevo (malloc)
// ----------------------------------------------------------
rt_replace:
    stp x29, x30, [sp, #-96]!
    mov x29, sp
    stp x19, x20, [sp, #16]
    stp x21, x22, [sp, #32]
    stp x23, x24, [sp, #48]
    stp x25, x26, [sp, #64]
    str x27, [sp, #80]
    mov x19, x0                  // x19 = texto
    mov x20, x1                  // x20 = buscar
    mov x21, x2                  // x21 = reemplazo
    mov x0, x20
    bl strlen
    mov x22, x0                  // x22 = longitud de "buscar"
    mov x0, x21
    bl strlen
    mov x23, x0                  // x23 = longitud del reemplazo
    mov x0, x19
    bl strlen                    // x0 = longitud del texto
    // tamaño máximo = largo + (largo / max(buscar,1) + 1) * reemplazo + 1
    mov x1, #1
    cmp x22, #0
    csel x1, x22, x1, ne
    udiv x2, x0, x1
    add x2, x2, #1
    madd x2, x2, x23, x0
    add x0, x2, #1
    bl malloc
    mov x24, x0                  // x24 = inicio del resultado
    mov x25, x0                  // x25 = dónde se escribe
    mov x26, x19                 // x26 = dónde se lee
    cbz x22, .Lrep_resto         // "buscar" vacío: copia sin cambios
.Lrep_busca:
    mov x0, x26
    mov x1, x20
    bl strstr                    // x0 = próxima aparición o NULL
    cbz x0, .Lrep_resto
    mov x27, x0                  // x27 = aparición
    sub x2, x27, x26             // bytes antes de la aparición
    mov x0, x25
    mov x1, x26
    bl memcpy
    sub x2, x27, x26
    add x25, x25, x2
    mov x0, x25                  // copiar el reemplazo
    mov x1, x21
    mov x2, x23
    bl memcpy
    add x25, x25, x23
    add x26, x27, x22            // seguir después de lo reemplazado
    b .Lrep_busca
.Lrep_resto:
    mov x0, x25
    mov x1, x26
    bl strcpy                    // el resto del texto + el byte 0
    mov x0, x24
    ldr x27, [sp, #80]
    ldp x25, x26, [sp, #64]
    ldp x23, x24, [sp, #48]
    ldp x21, x22, [sp, #32]
    ldp x19, x20, [sp, #16]
    ldp x29, x30, [sp], #96
    ret
'''

def _split(cadena):
    return '''
// ----------------------------------------------------------
// rt_split: parte el String x0 por el separador x1
//   entrada: x0 = texto, x1 = separador
//   salida:  x0 = arreglo de Strings: [cantidad][ptr0][ptr1]...
// ----------------------------------------------------------
rt_split:
    stp x29, x30, [sp, #-96]!
    mov x29, sp
    stp x19, x20, [sp, #16]
    stp x21, x22, [sp, #32]
    stp x23, x24, [sp, #48]
    stp x25, x26, [sp, #64]
    str x27, [sp, #80]
    mov x19, x0                  // x19 = dónde se lee
    mov x20, x1                  // x20 = separador
    mov x0, x20
    bl strlen
    mov x21, x0                  // x21 = longitud del separador
    mov x24, #1                  // x24 = cantidad de partes
    cbz x21, .Lsp_reservar       // separador vacío: una sola parte
    mov x26, x19
.Lsp_contar:
    mov x0, x26
    mov x1, x20
    bl strstr
    cbz x0, .Lsp_reservar
    add x24, x24, #1
    add x26, x0, x21
    b .Lsp_contar
.Lsp_reservar:
    add x0, x24, #1
    lsl x0, x0, #3               // (partes + 1) * 8 bytes
    bl malloc
    mov x22, x0                  // x22 = arreglo
    str x24, [x22]               // celda 0 = cantidad
    add x23, x22, #8             // x23 = próxima celda
    mov x27, x24                 // x27 = partes que faltan
.Lsp_parte:
    cmp x27, #1
    b.eq .Lsp_ultima
    mov x0, x19
    mov x1, x20
    bl strstr
    mov x25, x0                  // x25 = aparición del separador
    sub x26, x25, x19            // x26 = largo de la parte
    add x0, x26, #1
    bl malloc
    str x0, [x23], #8            // arreglo[i] = copia
    mov x2, x26
    mov x1, x19
    bl memcpy                    // x0 = destino
    strb wzr, [x0, x26]          // byte 0 final
    add x19, x25, x21            // seguir después del separador
    sub x27, x27, #1
    b .Lsp_parte
.Lsp_ultima:
    mov x0, x19
    bl strlen
    add x0, x0, #1
    bl malloc
    str x0, [x23], #8
    mov x1, x19
    bl strcpy                    // la última parte: lo que queda
    mov x0, x22
    ldr x27, [sp, #80]
    ldp x25, x26, [sp, #64]
    ldp x23, x24, [sp, #48]
    ldp x21, x22, [sp, #32]
    ldp x19, x20, [sp, #16]
    ldp x29, x30, [sp], #96
    ret
'''

def _arr_contains(cadena):
    return '''
// ----------------------------------------------------------
// rt_arr_contains: ¿el arreglo x0 contiene el valor x1?
//   salida: x0 = 1 si lo contiene, 0 si no. Rutina hoja.
// ----------------------------------------------------------
rt_arr_contains:
    ldr x2, [x0]                 // x2 = longitud
    add x0, x0, #8
.Lac_bucle:
    cbz x2, .Lac_no
    ldr x3, [x0], #8
    cmp x3, x1
    b.eq .Lac_si
    sub x2, x2, #1
    b .Lac_bucle
.Lac_si:
    mov x0, #1
    ret
.Lac_no:
    mov x0, #0
    ret
'''

def _arr_reverse(cadena):
    return '''
// ----------------------------------------------------------
// rt_arr_reverse: invierte el arreglo x0 EN EL LUGAR. Rutina hoja.
// ----------------------------------------------------------
rt_arr_reverse:
    ldr x1, [x0]                 // x1 = longitud
    add x0, x0, #8               // x0 = primera celda
    add x2, x0, x1, lsl #3
    sub x2, x2, #8               // x2 = última celda
.Lrv_bucle:
    cmp x0, x2
    b.hs .Lrv_fin
    ldr x3, [x0]
    ldr x4, [x2]
    str x4, [x0], #8
    str x3, [x2], #-8
    b .Lrv_bucle
.Lrv_fin:
    ret
'''

def _arr_a_texto(cadena):
    f_ld = cadena('%ld')
    f_str = cadena('"%s"')
    f_s = cadena('%s')
    f_chr = cadena("'%c'")
    verdadero = cadena('true')
    falso = cadena('false')
    return f'''
// ----------------------------------------------------------
// rt_arr_a_texto: convierte un arreglo a texto: [10, 20] / ["a", "b"]
//   entrada: x0 = arreglo o slice, x1 = tipo de elemento
//            (0 = i32, 1 = String, 2 = bool, 3 = char; +16 si x0 es un slice)
//   salida:  x0 = String nuevo (malloc)
// ----------------------------------------------------------
rt_arr_a_texto:
    stp x29, x30, [sp, #-96]!
    mov x29, sp
    stp x19, x20, [sp, #16]
    stp x21, x22, [sp, #32]
    stp x23, x24, [sp, #48]
    stp x25, x26, [sp, #64]
    str x27, [sp, #80]
    mov x19, x0                  // x19 = arreglo o slice
    and x20, x1, #15             // x20 = tipo de elemento
    add x27, x19, #8             // x27 = primer elemento de un arreglo
    tbz x1, #4, .Lat_base        // bit 4 encendido = es un slice
    ldr x27, [x19, #8]           // slice: el primer elemento está en la 2.ª celda
.Lat_base:
    ldr x21, [x19]               // x21 = cantidad
    mov x22, #8                  // x22 = tamaño del buffer: "[" "]" 0 + holgura
    cmp x20, #1
    b.ne .Lat_fijo
    mov x23, x27                 // Strings: sumar el largo de cada uno
    mov x24, x21
.Lat_largo:
    cbz x24, .Lat_reservar
    ldr x0, [x23], #8
    bl strlen
    add x22, x22, x0
    add x22, x22, #6             // comillas + ", "
    sub x24, x24, #1
    b .Lat_largo
.Lat_fijo:
    mov x0, #24                  // un número, true/false o char caben en 24
    madd x22, x21, x0, x22
.Lat_reservar:
    mov x0, x22
    bl malloc
    mov x25, x0                  // x25 = inicio del texto
    mov x26, x0                  // x26 = dónde se escribe
    mov w2, #91                  // '['
    strb w2, [x26], #1
    mov x23, x27                 // x23 = primera celda
    mov x24, #0                  // x24 = índice
.Lat_elem:
    cmp x24, x21
    b.ge .Lat_fin
    cbz x24, .Lat_sin_coma
    mov w2, #44                  // ','
    strb w2, [x26], #1
    mov w2, #32                  // ' '
    strb w2, [x26], #1
.Lat_sin_coma:
    ldr x2, [x23, x24, lsl #3]   // x2 = elemento
    mov x0, x26
    cmp x20, #1
    b.eq .Lat_f_str
    cmp x20, #2
    b.eq .Lat_f_bool
    cmp x20, #3
    b.eq .Lat_f_chr
    adrp x1, {f_ld}
    add x1, x1, :lo12:{f_ld}
    b .Lat_escribir
.Lat_f_str:
    adrp x1, {f_str}
    add x1, x1, :lo12:{f_str}
    b .Lat_escribir
.Lat_f_bool:
    adrp x1, {f_s}
    add x1, x1, :lo12:{f_s}
    adrp x3, {verdadero}
    add x3, x3, :lo12:{verdadero}
    adrp x4, {falso}
    add x4, x4, :lo12:{falso}
    cmp x2, #0
    csel x2, x3, x4, ne          // x2 = "true" o "false"
    b .Lat_escribir
.Lat_f_chr:
    adrp x1, {f_chr}
    add x1, x1, :lo12:{f_chr}
.Lat_escribir:
    bl sprintf                   // sprintf(escritura, formato, elemento)
    add x26, x26, w0, sxtw       // avanzar lo que escribió
    add x24, x24, #1
    b .Lat_elem
.Lat_fin:
    mov w2, #93                  // ']'
    strb w2, [x26], #1
    strb wzr, [x26]              // byte 0 final
    mov x0, x25
    ldr x27, [sp, #80]
    ldp x25, x26, [sp, #64]
    ldp x23, x24, [sp, #48]
    ldp x21, x22, [sp, #32]
    ldp x19, x20, [sp, #16]
    ldp x29, x30, [sp], #96
    ret
'''

def _concat(cadena):
    return '''
// ----------------------------------------------------------
// rt_concat: x0 = x0 + x1 (String nuevo con malloc)
// ----------------------------------------------------------
rt_concat:
    stp x29, x30, [sp, #-64]!
    mov x29, sp
    stp x19, x20, [sp, #16]
    stp x21, x22, [sp, #32]
    mov x19, x0                  // x19 = izquierdo
    mov x20, x1                  // x20 = derecho
    bl strlen
    mov x21, x0                  // x21 = largo del izquierdo
    mov x0, x20
    bl strlen
    add x0, x0, x21
    add x0, x0, #1               // + byte 0
    bl malloc
    mov x22, x0                  // x22 = resultado
    mov x1, x19
    bl strcpy                    // copia el izquierdo
    add x0, x22, x21
    mov x1, x20
    bl strcpy                    // copia el derecho + byte 0
    mov x0, x22
    ldp x21, x22, [sp, #32]
    ldp x19, x20, [sp, #16]
    ldp x29, x30, [sp], #64
    ret
'''

def _repeat(cadena):
    return '''
// ----------------------------------------------------------
// rt_repeat: x0 = texto, x1 = veces  ->  x0 = String nuevo
// ----------------------------------------------------------
rt_repeat:
    stp x29, x30, [sp, #-80]!
    mov x29, sp
    stp x19, x20, [sp, #16]
    stp x21, x22, [sp, #32]
    str x23, [sp, #48]
    mov x19, x0                  // x19 = texto
    mov x20, x1                  // x20 = veces
    cmp x20, #0
    csel x20, xzr, x20, lt       // negativo: 0 veces
    bl strlen
    mov x21, x0                  // x21 = largo del texto
    mul x0, x0, x20
    add x0, x0, #1
    bl malloc
    mov x22, x0                  // x22 = inicio del resultado
    mov x23, x0                  // x23 = dónde se escribe
.Lrpt_bucle:
    cbz x20, .Lrpt_fin
    mov x0, x23
    mov x1, x19
    mov x2, x21
    bl memcpy
    add x23, x23, x21
    sub x20, x20, #1
    b .Lrpt_bucle
.Lrpt_fin:
    strb wzr, [x23]
    mov x0, x22
    ldr x23, [sp, #48]
    ldp x21, x22, [sp, #32]
    ldp x19, x20, [sp, #16]
    ldp x29, x30, [sp], #80
    ret
'''

_RUTINAS = {
    'upper': lambda c: _mayus_minus('rt_upper', 97, 122, 'sub', 'en MAYÚSCULAS'),
    'lower': lambda c: _mayus_minus('rt_lower', 65, 90, 'add', 'en minúsculas'),
    'random': _random,
    'replace': _replace,
    'split': _split,
    'arr_contains': _arr_contains,
    'arr_reverse': _arr_reverse,
    'arr_texto': _arr_a_texto,
    'concat': _concat,
    'repeat': _repeat,
}

def rutina_rt(nombre, cadena):
    return _RUTINAS[nombre](cadena)

def bss_rt(nombres):
    texto = ''
    if 'random' in nombres:
        texto += 'rt_sembrado:\n    .skip 8\n'
    return texto