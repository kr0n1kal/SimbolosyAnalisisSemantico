from lista_cosas import SemanticError

class TablaSimbolos:
    def __init__(self):
        self.simbolos = {}
        self.offset = 0

    def declarar(self, nombre, tipo):
        if nombre in self.simbolos:
            raise SemanticError(f"Error semántico: Variable '{nombre}' ya declarada.")
        self.offset -= 8
        self.simbolos[nombre] = {'tipo': tipo, 'offset': self.offset}

    def obtener(self, nombre):
        if nombre not in self.simbolos:
            raise SemanticError(f"Error semántico: Variable '{nombre}' no definida.")
        return self.simbolos[nombre]