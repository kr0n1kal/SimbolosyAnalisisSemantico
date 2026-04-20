from lexico import identificar_tokens
from parser import Parser
from tabla_simbolos import TablaSimbolos
from lista_cosas import CompilerError

codigo_fuente = """
void main() {
    float x;
    int y;
    x = 10.5 + 2.5;
    y = 5;
    println(x * y);
}
"""

try:
    tokens = identificar_tokens(codigo_fuente)
    parser = Parser(tokens)
    arbol = parser.parsear()
    tabla = TablaSimbolos()
    codigo_asm = arbol.traducirAsm(tabla)

    with open("codigo.asm", "w") as f:
        f.write(codigo_asm)
    print("Éxito: Archivo 'codigo.asm' generado con validación semántica.")
except CompilerError as e:
    print(f"Error de Compilación: {e}")