from modulos.persona import Persona

class Docente(Persona):
    def __init__(self, numero_empleado, nombre_completo, departamento):
        super().__init__(numero_empleado, nombre_completo)
        self.departamento = departamento