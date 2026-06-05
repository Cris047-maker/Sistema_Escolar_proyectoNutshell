from modulos.persona import Persona

class Alumno(Persona):
    def __init__(self, numero_control, nombre_completo, grupo, calificacion=0.0):
        super().__init__(numero_control, nombre_completo)
        self.grupo = grupo
        self.calificacion = calificacion