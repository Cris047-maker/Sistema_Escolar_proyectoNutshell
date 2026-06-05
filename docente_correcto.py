from flask import Blueprint, render_template_string, session, redirect, url_for
from conexion_datos import conectar_db

docente_bp = Blueprint('docente_correcto', __name__)

HTML_DOCENTE = '''
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <title>Panel Docente - NutShell</title>
    <style>
        :root { --brand-brown: #4a3429; --brand-green: #8fa89b; --body-bg: #fdfbf7; }
        body { font-family: sans-serif; background-color: var(--body-bg); padding: 40px; }
        .main-wrapper { max-width: 900px; margin: auto; }
        .panel-container { background: white; padding: 40px; border-radius: 20px; border-top: 10px solid var(--brand-brown); }
        input { border: 1px solid #ccc; padding: 10px; width: 100%; border-radius: 5px; }
        .card-materia { margin-top: 20px; padding: 20px; border: 1px solid #eee; border-left: 5px solid var(--brand-green); }
    </style>
</head>
<body>
    <div class="main-wrapper">
        <div class="panel-container">
            <h2>DATOS DEL DOCENTE</h2>
            <p>Nombre: <input type="text" value="{{ nombre }}" readonly></p>
            <p>Departamento: <input type="text" value="{{ dept }}" readonly></p>
            <p>Teléfono: <input type="text" value="{{ tel }}" readonly></p>
            <p>Dirección: <input type="text" value="{{ dir }}" readonly></p>
            <a href="/login">Cerrar Sesión</a>
        </div>

        <div class="materias-container">
            <h3>Gestión de Calificaciones</h3>
            {% for materia in materias %}
                <div class="card-materia">
                    <h4>{{ materia.id_materia }}</h4>
                    <table>
                        {% for alumno in materia.alumnos %}
                        <tr>
                            <td>{{ alumno.nombre }}</td>
                            <td><input type="number" value="{{ alumno.calificacion }}"></td>
                        </tr>
                        {% endfor %}
                    </table>
                </div>
            {% endfor %}
        </div>
    </div>
</body>
</html>
'''

@docente_bp.route('/dashboard/docente')
def dashboard_docente():
    if 'usuario' not in session:
        return redirect(url_for('login'))
    
    db = conectar_db()
    cursor = db.cursor(dictionary=True)
    

    cursor.execute("SELECT * FROM personal WHERE id_personal = %s", (session['usuario'],))
    docente = cursor.fetchone()
 
    cursor.execute("SELECT * FROM materias_docentes WHERE id_docente = %s", (session['usuario'],))
    materias = cursor.fetchall()
    
    # BUSCAR ALUMNOS
    for materia in materias:
        cursor.execute("""
            SELECT a.nombre, i.calificacion 
            FROM alumnos a 
            JOIN inscripciones i ON a.id_alumno = i.id_alumno 
            WHERE i.id_materia = %s
        """, (materia['id_materia'],))
        materia['alumnos'] = cursor.fetchall()
        
    db.close()
    
    return render_template_string(HTML_DOCENTE, 
                                  nombre=docente['nombre'] if docente else "No encontrado",
                                  dept=docente['departamento'] if docente else "",
                                  tel=docente['telefono'] if docente else "",
                                  dir=docente['direccion'] if docente else "",
                                  usuario=session['usuario'],
                                  materias=materias)