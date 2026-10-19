import os
import shutil
import subprocess
import tempfile

COMPILADOR = 'aarch64-linux-gnu-gcc'
EMULADOR = 'qemu-aarch64'
TIEMPO_LIMITE = 10          

FALTA_TOOLCHAIN = """
No encontré: {faltantes}

En Ubuntu / Debian / WSL:
    sudo apt install binutils-aarch64-linux-gnu gcc-aarch64-linux-gnu qemu-user

El paquete es `qemu-user` (NO `qemu-user-static`).
""".strip()


def herramientas_faltantes():
    return [n for n in (COMPILADOR, EMULADOR) if shutil.which(n) is None]


def _a_texto(dato):
    if dato is None:
        return ''
    return dato.decode('utf-8', errors='replace') if isinstance(dato, bytes) else dato


def ensamblar_y_ejecutar(ruta_asm, ruta_ejecutable=None, tiempo_limite=TIEMPO_LIMITE):
    faltantes = herramientas_faltantes()
    if faltantes:
        return {'ok': False, 'etapa': 'toolchain', 'codigo': 1,
                'salida': FALTA_TOOLCHAIN.format(faltantes=', '.join(faltantes))}

    if ruta_ejecutable is None:
        ruta_ejecutable = os.path.splitext(ruta_asm)[0]

    compilacion = subprocess.run(
        [COMPILADOR, '-static', ruta_asm, '-o', ruta_ejecutable, '-lm'],  
        capture_output=True, text=True,
    )
    if compilacion.returncode != 0:
        return {'ok': False, 'etapa': 'ensamblado', 'codigo': compilacion.returncode,
                'salida': f"El ensamblador rechazó el código generado:\n\n{compilacion.stderr}"}

    try:
        ejecucion = subprocess.run(
            [EMULADOR, ruta_ejecutable],
            capture_output=True, text=True, timeout=tiempo_limite,
        )
    except subprocess.TimeoutExpired as e:
        parcial = _a_texto(e.stdout) + _a_texto(e.stderr)
        return {'ok': False, 'etapa': 'timeout', 'codigo': -1,
                'salida': parcial + f"\n[El programa superó {tiempo_limite} s y fue detenido]"}

    return {'ok': ejecucion.returncode == 0, 'etapa': 'ejecucion',
            'codigo': ejecucion.returncode,
            'salida': ejecucion.stdout + ejecucion.stderr}


def compilar_texto_asm(texto_asm, tiempo_limite=TIEMPO_LIMITE):
    with tempfile.TemporaryDirectory() as carpeta:
        ruta = os.path.join(carpeta, 'salida.s')
        with open(ruta, 'w', encoding='utf-8') as f:
            f.write(texto_asm)
        return ensamblar_y_ejecutar(ruta, tiempo_limite=tiempo_limite)