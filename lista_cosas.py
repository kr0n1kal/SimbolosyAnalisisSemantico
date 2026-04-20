class CompilerError(Exception): pass
class SemanticError(CompilerError): pass
class SyntaxError(CompilerError): pass

class NodoAST:
    def traducirAsm(self, tabla): raise NotImplementedError()

class NodoFuncion(NodoAST):
    def __init__(self, nombre, cuerpo):
        self.nombre = nombre
        self.cuerpo = cuerpo

    def traducirAsm(self, tabla):
        seccion_data = "SECTION .data\n    fmt_str db '%s', 0\n    fmt_int db '%d', 0\n    fmt_float db '%f', 0\n    newline db 10, 0\n    temp dq 0.0\n"
        seccion_text = "\nSECTION .text\n    extern printf\n    global _start\n\n_start:\n    push ebp\n    mov ebp, esp\n    sub esp, 128\n"
        cuerpo_asm = ""
        datos_asm = ""
        for inst in self.cuerpo:
            codigo, dato = inst.traducirAsm(tabla)
            cuerpo_asm += codigo
            datos_asm += dato
        footer = "\n    mov esp, ebp\n    pop ebp\n    mov ebx, 0\n    mov eax, 1\n    int 80h\n"
        return seccion_data + datos_asm + seccion_text + cuerpo_asm + footer

class NodoDeclaracion(NodoAST):
    def __init__(self, tipo, nombre):
        self.tipo = tipo
        self.nombre = nombre

    def traducirAsm(self, tabla):
        tabla.declarar(self.nombre, self.tipo)
        return "", ""

class NodoAsignacion(NodoAST):
    def __init__(self, nombre, expresion):
        self.nombre = nombre
        self.expresion = expresion

    def traducirAsm(self, tabla):
        var = tabla.obtener(self.nombre)
        asm_exp, dato = self.expresion.traducirAsm(tabla)
        asm = asm_exp
        if var['tipo'] == 'int' and self.expresion.tipo_retorno == 'INT':
            asm += f"    mov eax, [temp]\n    mov [ebp{var['offset']}], eax\n"
        else:
            asm += f"    fld qword [temp]\n    fstp qword [ebp{var['offset']}]\n"
        return asm, dato

class NodoPrint(NodoAST):
    def __init__(self, contenido, nueva_linea):
        self.contenido = contenido
        self.nueva_linea = nueva_linea

    def traducirAsm(self, tabla):
        asm, dato = self.contenido.traducirAsm(tabla)
        tipo = self.contenido.tipo_retorno
        formato = "fmt_float" if tipo == 'FLOAT' else "fmt_int"
        if tipo == 'FLOAT':
            asm += f"    sub esp, 8\n    fld qword [temp]\n    fstp qword [esp]\n"
        else:
            asm += f"    push dword [temp]\n"
        asm += f"    push {formato}\n    call printf\n    add esp, 12\n"
        if self.nueva_linea:
            asm += "    push newline\n    call printf\n    add esp, 4\n"
        return asm, dato

class NodoBinOp(NodoAST):
    def __init__(self, izquierda, op, derecha):
        self.izquierda = izquierda
        self.op = op
        self.derecha = derecha
        self.tipo_retorno = 'FLOAT'

    def traducirAsm(self, tabla):
        asm1, dato1 = self.izquierda.traducirAsm(tabla)
        asm2, dato2 = self.derecha.traducirAsm(tabla)
        asm = asm1 + "    fld qword [temp]\n" + asm2 + "    fld qword [temp]\n"
        if self.op == '+': asm += "    faddp\n"
        elif self.op == '-': asm += "    fsubp st1, st0\n"
        elif self.op == '*': asm += "    fmulp\n"
        elif self.op == '/': asm += "    fdivp st1, st0\n"
        asm += "    fstp qword [temp]\n"
        return asm, dato1 + dato2

class NodoNumero(NodoAST):
    def __init__(self, valor):
        self.valor = valor
        self.tipo_retorno = 'FLOAT' if '.' in valor else 'INT'

    def traducirAsm(self, tabla):
        label = f"n_{id(self)}"
        if self.tipo_retorno == 'FLOAT':
            return f"    fld qword [{label}]\n    fstp qword [temp]\n", f"    {label} dq {self.valor}\n"
        return f"    mov eax, {self.valor}\n    mov [temp], eax\n", ""

class NodoIdentificador(NodoAST):
    def __init__(self, nombre):
        self.nombre = nombre

    def traducirAsm(self, tabla):
        var = tabla.obtener(self.nombre)
        self.tipo_retorno = 'FLOAT' if var['tipo'] == 'float' else 'INT'
        if self.tipo_retorno == 'FLOAT':
            return f"    fld qword [ebp{var['offset']}]\n    fstp qword [temp]\n", ""
        return f"    mov eax, [ebp{var['offset']}]\n    mov [temp], eax\n", ""