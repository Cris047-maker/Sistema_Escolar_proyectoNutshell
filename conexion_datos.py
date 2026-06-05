from flask import Flask
import mysql.connector

app = Flask(__name__)

def conectar_db(): 
    return mysql.connector.connect(
        host='localhost',
        user='root',
        password='',
        database='sistema_escolar'
    )

def verificar_conexion_y_columnas():
    try:
        conexion = conectar_db()
        if conexion.is_connected():
            cursor = conexion.cursor(dictionary=True)
            
       
            cursor.execute("SELECT control, clave, nombre_completo FROM admin LIMIT 1")
            resultado = cursor.fetchone()
            
            cursor.close()
            conexion.close() 
            
            
            return True, resultado
    except Exception as e:
       
        return False, str(e)

@app.route('/')
def inicio():
 
    conexion_ok, detalle = verificar_conexion_y_columnas()
    
    if conexion_ok:
        # Si la tabla existe pero no tiene registros cargados aún
        if detalle is None:
            return """
            <h1 style='color: blue; text-align: center;'>¡CONEXIÓN EXITOSA!</h1>
            <p style='text-align: center; color: green; font-weight: bold;'>
                Las columnas 'control', 'clave' y 'nombre_completo' se leyeron perfectamente, pero la tabla está vacía.
            </p>
            """
        
       
        return f"""
        <h1 style='color: blue; text-align: center;'>¡CONEXIÓN EXITOSA Y COLUMNAS VALIDADAS!</h1>
        <div style='max-width: 450px; margin: 20px auto; padding: 20px; border: 2px solid #5a32a8; border-radius: 12px; font-family: sans-serif; background: #fafafa;'>
            <h3 style='margin-top: 0; color: #5a32a8; text-align: center;'>Datos Detectados en la Base de Datos:</h3>
            <hr style='border: 0; border-top: 1px solid #eee;'>
            <p><b>Control / Usuario:</b> <span style='color:#333;'>{detalle['control']}</span></p>
            <p><b>Clave / Contraseña:</b> <span style='color:#333;'>{detalle['clave']}</span></p>
            <p><b>Nombre Guardado:</b> <span style='color:#333;'>{detalle['nombre_completo']}</span></p>
        </div>
        """
    else:
      
        return f"""
        <h1 style='color: red; text-align: center;'>Error de Conexión o Estructura</h1>
        <p style='text-align: center; font-weight: bold; color: #555;'>Detalle del problema:</p>
        <p style='text-align: center; background: #fff0f0; color: red; display: inline-block; padding: 10px; margin: 0 auto; width: 80%; border-radius: 5px; font-family: monospace;'>{detalle}</p>
        <p style='text-align: center; margin-top: 15px;'>Revisa que Wampserver esté en verde y que los nombres de las columnas coincidan en phpMyAdmin.</p>
        """

if __name__ == '__main__':
    app.run(debug=True)