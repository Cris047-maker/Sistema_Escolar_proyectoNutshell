from flask import Blueprint, render_template_string, request, redirect, url_for
from conexion_datos import conectar_db

inscripciones_bp = Blueprint('inscripciones', __name__)

HTML_PANEL_INSCRIPCIONES = '''
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <title>Panel de Inscripciones y Cargas Académicas - NutShell</title>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <style>
        body { font-family: 'Segoe UI', sans-serif; background: #edf1f2; margin: 0; display: flex; height: 100vh; color: #2c3e50; }
        
        /* Barra lateral izquierda - Estilo Café NutShell */
        .sidebar { width: 90px; background: #4a3728; color: white; display: flex; flex-direction: column; justify-content: space-between; flex-shrink: 0; box-shadow: 2px 0 10px rgba(0,0,0,0.1); }
        .sidebar-header { padding: 20px 5px; text-align: center; background: #36281d; font-weight: bold; font-size: 11px; letter-spacing: 1px; border-bottom: 1px solid #5c4533; text-transform: uppercase; }
        .sidebar-menu { list-style: none; padding: 20px 0; margin: 0; flex-grow: 1; text-align: center; }
        .sidebar-menu li { margin-bottom: 15px; }
        .sidebar-menu li a { display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 15px 5px; color: #e6dfd9; text-decoration: none; border-left: 4px solid transparent; transition: all 0.3s ease; }
        .sidebar-menu li a i { font-size: 24px; margin-bottom: 8px; }
        .sidebar-menu li a span { font-size: 11px; font-weight: 600; opacity: 0.8; }
        .sidebar-menu li a:hover, .sidebar-menu li a.active { background: #5c4533; border-left-color: #5d8a66; color: white; }
        
        .btn-logout { display: flex; flex-direction: column; align-items: center; padding: 18px 5px; background: #d9534f; color: white; text-align: center; text-decoration: none; font-weight: bold; font-size: 11px; }
        .btn-logout i { font-size: 20px; margin-bottom: 5px; }

        /* Contenedor principal */
        .main-content { flex-grow: 1; padding: 40px; overflow-y: auto; box-sizing: border-box; }
        .header-area { margin-bottom: 30px; }
        .header-title { margin: 0 0 5px 0; color: #36281d; font-size: 30px; font-weight: 700; }
        .header-subtitle { color: #7f8c8d; margin: 0; font-size: 14px; }
        
        /* Grid de los formularios */
        .forms-layout { display: flex; gap: 30px; flex-wrap: wrap; margin-bottom: 35px; }
        .form-box { background: white; padding: 30px; border-radius: 16px; box-shadow: 0 5px 20px rgba(0,0,0,0.04); border: 1px solid #e1e8e9; flex: 1; min-width: 320px; box-sizing: border-box; }
        .card-title { margin-top: 0; margin-bottom: 25px; color: #4a3728; font-size: 18px; font-weight: 700; display: flex; align-items: center; gap: 12px; border-bottom: 2px solid #f4f7f8; padding-bottom: 15px; }
        .card-title i { color: #5d8a66; font-size: 20px; }
        
        .form-group { display: flex; flex-direction: column; margin-bottom: 20px; }
        .form-group label { font-size: 13px; font-weight: 700; color: #5a6b6c; margin-bottom: 8px; }
        .form-group select, .form-group input { padding: 12px 16px; border: 1px solid #ccd5d6; border-radius: 10px; font-size: 14px; background-color: #fff; color: #2c3e50; box-sizing: border-box; width: 100%; }
        .form-group select:focus, .form-group input:focus { border-color: #5d8a66; outline: none; }
        
        .btn-submit { color: white; border: none; padding: 14px 35px; border-radius: 10px; font-weight: bold; cursor: pointer; transition: background 0.3s; font-size: 14px; display: inline-flex; align-items: center; justify-content: center; gap: 8px; width: 100%; }
        .btn-green { background: #5d8a66; }
        .btn-green:hover { background: #4a7052; }
        .btn-coffee { background: #4a3728; }
        .btn-coffee:hover { background: #36281d; }

        /* Tabla */
        .table-container { background: white; padding: 25px; border-radius: 16px; box-shadow: 0 5px 20px rgba(0,0,0,0.04); border: 1px solid #e1e8e9; }
        table { width: 100%; border-collapse: collapse; text-align: left; }
        th { background: #f8fafb; color: #5a6b6c; padding: 16px 12px; font-size: 13px; text-transform: uppercase; font-weight: 700; border-bottom: 2px solid #e1e8e9; }
        td { padding: 14px 12px; border-bottom: 1px solid #edf1f2; font-size: 14px; }
        
        .btn-delete { background: #fbeeeed9; color: #d9534f; border: 1px solid #f5c6cb; padding: 6px 12px; border-radius: 6px; text-decoration: none; font-size: 12px; font-weight: bold; display: inline-block; }
        .btn-delete:hover { background: #d9534f; color: white; }
    </style>
</head>
<body>

    <div class="sidebar">
        <div>
            <div class="sidebar-header"><i class="fa-solid fa-nut"></i><br>NS</div>
            <ul class="sidebar-menu">
                <li><a href="/administrador/alumnos"><i class="fa-solid fa-graduation-cap"></i><span>Alumnos</span></a></li>
                <li><a href="/administrador/docentes"><i class="fa-solid fa-user-tie"></i><span>Docentes</span></a></li>
                <li><a href="/administrador/admins"><i class="fa-solid fa-sliders"></i><span>Admins</span></a></li>
                <li><a href="/inscripciones/panel" class="active"><i class="fa-solid fa-book-bookmark"></i><span>Inscripciones</span></a></li>
            </ul>
        </div>
        <a href="/" class="btn-logout"><i class="fa-solid fa-right-from-bracket"></i><span>Salir</span></a>
    </div>

    <div class="main-content">
        <div class="header-area">
            <h1 class="header-title">Panel de Inscripciones y Cargas Académicas</h1>
            <p class="header-subtitle">Asignación directa de materias, docentes, alumnos y grupos de Ingeniería.</p>
        </div>

        <div class="forms-layout">
            <div class="form-box" style="flex: 1; min-width: 100%;">
                <div class="card-title">
                    <i class="fa-solid fa-user-plus"></i> Registro Rápido de Carga Académica e Inscripción
                </div>
                <form action="procesar" method="POST">
                    <div style="display: flex; gap: 20px; flex-wrap: wrap;">
                        
                        <div style="flex: 1; min-width: 300px;">
                            <h4 style="color: #5d8a66; margin-top: 0;"><i class="fa-solid fa-chalkboard-user"></i> Datos de la Materia y Docente</h4>
                            <div class="form-group">
                                <label>Selecciona al Docente</label>
                                <select name="nombre_docente" required>
                                    <option value="" disabled selected>-- Selecciona un Docente --</option>
                                    {% for doc in lista_docentes %}
                                        <option value="{{ doc[1] }}">{{ doc[1] }} (ID: {{ doc[0] }})</option>
                                    {% endfor %}
                                </select>
                            </div>
                            <div class="form-group">
                                <label>Nombre de la Materia</label>
                                <input type="text" name="materia" placeholder="Ej. Programación Orientada a Objetos" required>
                            </div>
                            <div class="form-group">
                                <label>Carrera / Grupo de Ingeniería</label>
                                <input type="text" name="grupo" placeholder="Ej. Ing. Sistemas - Grupo A" required>
                            </div>
                        </div>

                        <div style="flex: 1; min-width: 300px; border-left: 1px solid #edf1f2; padding-left: 20px;">
                            <h4 style="color: #4a3728; margin-top: 0;"><i class="fa-solid fa-graduation-cap"></i> Datos del Alumno a Inscribir</h4>
                            <div class="form-group">
                                <label>Selecciona al Alumno</label>
                                <select name="id_alumno_nombre" required>
                                    <option value="" disabled selected>-- Selecciona un Alumno --</option>
                                    {% for alu in lista_alumnos %}
                                        <option value="{{ alu[0] }}|{{ alu[1] }}">{{ alu[1] }} (No. Control: {{ alu[0] }})</option>
                                    {% endfor %}
                                </select>
                            </div>
                            <div style="margin-top: 45px;">
                                <button type="submit" class="btn-submit btn-coffee">
                                    <i class="fa-solid fa-check-double"></i> Realizar Inscripción Completa
                                </button>
                            </div>
                        </div>

                    </div>
                </form>
            </div>
        </div>

        <div class="table-container">
            <div class="card-title" style="border-bottom: none; padding-bottom: 0;">
                <i class="fa-solid fa-table-list"></i> Lista General de Cargas e Inscripciones Activas
            </div>
            <table>
                <thead>
                    <tr>
                        <th>NO. CONTROL</th>
                        <th>ALUMNO</th>
                        <th>MATERIA</th>
                        <th>DOCENTE ASIGNADO</th>
                        <th>CARRERA / GRUPO</th>
                        <th style="text-align: center;">ACCIÓN</th>
                    </tr>
                </thead>
                <tbody>
                    {% for fila in lista_inscritos %}
                    <tr>
                        <td><b>{{ fila[1] }}</b></td>
                        <td>{{ fila[2] }}</td>
                        <td>{{ fila[3] }}</td>
                        <td>{{ fila[4] }}</td>
                        <td>{{ fila[5] }}</td>
                        <td style="text-align: center;">
                            <a href="borrar/{{ fila[0] }}" class="btn-delete" onclick="return confirm('¿Eliminar esta inscripción?');">Dar de Baja</a>
                        </td>
                    </tr>
                    {% else %}
                    <tr>
                        <td colspan="6" style="text-align: center; color: #95a5a6; padding: 40px;">
                            <i class="fa-solid fa-circle-info"></i> No hay inscripciones registradas en este momento.
                        </td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>
    </div>

</body>
</html>
'''

@inscripciones_bp.route('/panel', methods=['GET'])
def panel_inscripciones():
    docentes = []
    alumnos = []
    inscritos = []
    
    try:
        db = conectar_db()
        cursor = db.cursor()
        
        cursor.execute("SELECT control, nombre_completo FROM personal")
        docentes = cursor.fetchall()
        
        cursor.execute("SELECT control, nombre_completo FROM alumnos")
        alumnos = cursor.fetchall()
        
        try:
            cursor.execute("SELECT id, no_control, alumno, materia, docente, grupo FROM control_inscripciones ORDER BY id DESC")
            inscritos = cursor.fetchall()
        except Exception as e:
            print(f"La tabla control_inscripciones no existe o está vacía: {e}")
            inscritos = []
            
        db.close()
    except Exception as e:
        print(f"Error cargando los catálogos de la BD: {e}")
        
    return render_template_string(
        HTML_PANEL_INSCRIPCIONES,
        lista_docentes=docentes,
        lista_alumnos=alumnos,
        lista_inscritos=inscritos
    )


@inscripciones_bp.route('/procesar', methods=['POST'])
def procesar_inscripcion():
    nombre_docente = request.form.get('nombre_docente')
    materia = request.form.get('materia')
    grupo = request.form.get('grupo')
    
    id_alumno_raw = request.form.get('id_alumno_nombre')
    no_control, nombre_alumno = id_alumno_raw.split('|')
    
    try:
        db = conectar_db()
        cursor = db.cursor()
        
        query_check = "SELECT * FROM control_inscripciones WHERE no_control = %s AND materia = %s"
        cursor.execute(query_check, (no_control, materia))
        existe = cursor.fetchone()
        
        if not existe:
            query_insert = """
                INSERT INTO control_inscripciones (no_control, alumno, materia, docente, grupo) 
                VALUES (%s, %s, %s, %s, %s)
            """
            cursor.execute(query_insert, (no_control, nombre_alumno, materia, nombre_docente, grupo))
            db.commit()
            
        db.close()
    except Exception as e:
        print(f"Error registrando la inscripción: {e}")
        
    return redirect(url_for('inscripciones.panel_inscripciones'))


@inscripciones_bp.route('/borrar/<int:id_registro>', methods=['GET'])
def borrar_inscripcion(id_registro):
    try:
        db = conectar_db()
        cursor = db.cursor()
        cursor.execute("DELETE FROM control_inscripciones WHERE id = %s", (id_registro,))
        db.commit()
        db.close()
    except Exception as e:
        print(f"Error al borrar registro: {e}")
    return redirect(url_for('inscripciones.panel_inscripciones'))