import subprocess
import os

def compilar_y_ejecutar(archivo_asm):
    nombre_base = archivo_asm.replace('.asm', '')
    try:
        subprocess.run(['nasm', '-f', 'elf32', archivo_asm, '-o', f'{nombre_base}.o'], check=True)
        subprocess.run(['ld', '-m', 'elf_i386', f'{nombre_base}.o', '-o', nombre_base, '-lc', '-I', '/lib/ld-linux.so.2'], check=True)
        resultado = subprocess.run([f'./{nombre_base}'], capture_output=True, text=True)
        print(resultado.stdout)
    except subprocess.CalledProcessError as e:
        print(f"Error de compilación: {e}")
    except FileNotFoundError:
        print("Instale nasm, binutils (ld) y libc.")

if __name__ == "__main__":
    if os.path.exists("codigo.asm"):
        compilar_y_ejecutar("codigo.asm")
    else:
        print("Falta codigo.asm")