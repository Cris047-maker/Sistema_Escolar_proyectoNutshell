from conexion_datos import conectar_db

class Usuario:
    @staticmethod
    def verificar_credenciales(id_usuario, contrasena):
        db = conectar_db()
        cursor = db.cursor()
        
        # Validar en Alumnos
        cursor.execute("SELECT control FROM alumnos WHERE control = %s AND contrasena = %s", (id_usuario, contrasena))
        if cursor.fetchone():
            db.close()
            return 'Alumno'
            
        # Validar en Personal
        cursor.execute("SELECT control FROM personal WHERE control = %s AND contrasena = %s", (id_usuario, contrasena))
        if cursor.fetchone():
            db.close()
            return 'Personal'
            
        db.close()
        return None