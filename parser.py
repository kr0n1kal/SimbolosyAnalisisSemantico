from lista_cosas import *

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def actual(self): return self.tokens[self.pos] if self.pos < len(self.tokens) else None
    
    def consumir(self, tipo=None, valor=None):
        tok = self.actual()
        if tok and (tipo is None or tok[0] == tipo) and (valor is None or tok[1] == valor):
            self.pos += 1
            return tok
        raise SyntaxError(f"Esperaba {tipo}, obtuvo {tok}")

    def parsear(self):
        self.consumir('KEYWORD', 'void')
        self.consumir('IDENTIFIER')
        self.consumir('DELIMITER', '(')
        self.consumir('DELIMITER', ')')
        self.consumir('DELIMITER', '{')
        cuerpo = []
        while self.actual() and self.actual()[1] != '}':
            cuerpo.append(self.sentencia())
        self.consumir('DELIMITER', '}')
        return NodoFuncion("main", cuerpo)

    def sentencia(self):
        tok = self.actual()
        if tok[1] in ['int', 'float']:
            tipo = self.consumir('KEYWORD')[1]
            nombre = self.consumir('IDENTIFIER')[1]
            self.consumir('DELIMITER', ';')
            return NodoDeclaracion(tipo, nombre)
        elif tok[0] == 'IDENTIFIER':
            nombre = self.consumir('IDENTIFIER')[1]
            self.consumir('OPERATOR', '=')
            exp = self.expresion()
            self.consumir('DELIMITER', ';')
            return NodoAsignacion(nombre, exp)
        elif tok[1] in ['print', 'println']:
            return self.parsear_print()
        self.pos += 1

    def parsear_print(self):
        tipo_p = self.consumir('KEYWORD')[1]
        self.consumir('DELIMITER', '(')
        exp = self.expresion()
        self.consumir('DELIMITER', ')')
        self.consumir('DELIMITER', ';')
        return NodoPrint(exp, tipo_p == 'println')

    def expresion(self):
        nodo = self.termino()
        while self.actual() and self.actual()[1] in ['+', '-']:
            op = self.consumir('OPERATOR')[1]
            nodo = NodoBinOp(nodo, op, self.termino())
        return nodo

    def termino(self):
        nodo = self.factor()
        while self.actual() and self.actual()[1] in ['*', '/']:
            op = self.consumir('OPERATOR')[1]
            nodo = NodoBinOp(nodo, op, self.factor())
        return nodo

    def factor(self):
        tok = self.actual()
        if tok[0] == 'NUMBER': return NodoNumero(self.consumir('NUMBER')[1])
        if tok[0] == 'IDENTIFIER': return NodoIdentificador(self.consumir('IDENTIFIER')[1])
        if tok[1] == '(':
            self.consumir('DELIMITER', '(')
            exp = self.expresion()
            self.consumir('DELIMITER', ')')
            return exp
        raise SyntaxError(f"Token inesperado: {tok}")