from flask import Blueprint, render_template_string, session, redirect, url_for, request
from conexion_datos import conectar_db


correcto_bp = Blueprint('inicio_correcto', __name__)

@correcto_bp.route('/dashboard')
def dashboard():
  
    if 'usuario_id' not in session:
        return redirect(url_for('login'))
        
    usuario = session['usuario_id']
    rol = session['rol']

    nombre_completo = ""
    carrera_departamento = ""
    semestre_puesto = ""
    telefono = ""
    direccion = ""
    materias_asignadas = []

    try:
        db = conectar_db()
        cursor = db.cursor()

        if rol == 'personal':
            cursor.execute("SELECT nombre_completo, departamento, telefono, direccion FROM personal WHERE control = %s", (usuario,))
            res_docente = cursor.fetchone()
            if res_docente:
                nombre_completo = res_docente[0]
                carrera_departamento = res_docente[1]
                semestre_puesto = "Personal Docente"
                telefono = res_docente[2]
                direccion = res_docente[3]

            query_materias = """
                SELECT DISTINCT materia 
                FROM control_inscripciones 
                WHERE docente = %s
            """
            cursor.execute(query_materias, (nombre_completo,))
            materias_asignadas = cursor.fetchall()
        
        elif rol == 'estudiante':
            cursor.execute("SELECT nombre_completo, carrera, semestre, telefono, direccion FROM alumnos WHERE control = %s", (usuario,))
            res_alumno = cursor.fetchone()
            if res_alumno:
                nombre_completo = res_alumno[0]
                carrera_departamento = res_alumno[1]
                semestre_puesto = f"{res_alumno[2]}° Semestre"
                telefono = res_alumno[3]
                direccion = res_alumno[4]


            query_materias_alumno = """
                SELECT 'N/A', materia, '1', IFNULL(calificacion, 'Pendiente') 
                FROM control_inscripciones 
                WHERE no_control = %s
            """
            cursor.execute(query_materias_alumno, (usuario,))
            materias_asignadas = cursor.fetchall()

        db.close()
    except Exception as e:
        print(f"Error al cargar información del panel: {e}")

    return render_template_string(
        HTML_DASHBOARD, 
        usuario=usuario, 
        rol=rol, 
        nombre=nombre_completo, 
        columna_2=carrera_departamento,
        columna_3=semestre_puesto,
        tel=telefono,
        dir=direccion,
        materias=materias_asignadas
    )

@correcto_bp.route('/materia/<string:nombre_materia>')
def detalle_materia(nombre_materia):
    db = conectar_db()
    cursor = db.cursor()
    
    cursor.execute("SELECT id, alumno, calificacion FROM control_inscripciones WHERE materia = %s", (nombre_materia,))
    alumnos_lista = cursor.fetchall()
    
    db.close()
    
    return render_template_string(HTML_LISTA_ALUMNOS, nombre_materia=nombre_materia, alumnos=alumnos_lista)

@correcto_bp.route('/editar_calif/<int:id_alumno>', methods=['GET', 'POST'])
def editar_calif(id_alumno):
    db = conectar_db()
    cursor = db.cursor()
    
    if request.method == 'POST':
        nueva_calif = request.form.get('calificacion')
        cursor.execute("UPDATE control_inscripciones SET calificacion = %s WHERE id = %s", (nueva_calif, id_alumno))
        db.commit()
        db.close()
        return redirect(url_for('inicio_correcto.dashboard')) # Regresa al inicio tras guardar

    cursor.execute("SELECT alumno, calificacion FROM control_inscripciones WHERE id = %s", (id_alumno,))
    alumno = cursor.fetchone()
    db.close()
    
    return f'''
   <style>
            body {{ font-family: 'Segoe UI', sans-serif; background-color: #fdfbf7; display: flex; justify-content: center; align-items: center; min-height: 100vh; margin: 0; }}
            .card {{ 
                background: white; padding: 40px; border-radius: 20px; 
                box-shadow: 0 10px 35px rgba(74,52,41,0.08); 
                border: 1px solid #eaddcd; width: 100%; max-width: 400px;
            }}
            h3 {{ color: #4a3429; margin-top: 0; text-transform: uppercase; letter-spacing: 1px; }}
            p {{ color: #8a766a; font-size: 14px; margin-bottom: 20px; }}
            input {{ 
                width: 100%; padding: 12px; border: 1px solid #e1d6c7; 
                border-radius: 10px; background: #fdfbf7; box-sizing: border-box; 
                font-size: 16px; margin-bottom: 20px;
            }}
            .btn-save {{ 
                width: 100%; padding: 12px; background: #8fa89b; color: white; 
                border: none; border-radius: 10px; font-weight: 700; cursor: pointer;
                transition: background 0.3s;
            }}
            .btn-save:hover {{ background: #7a9486; }}
            .btn-back {{ display: block; text-align: center; margin-top: 15px; color: #8a766a; text-decoration: none; font-size: 13px; font-weight: 600; }}
    </style>
    </head>
    <body>
        <div class="card">
            <h3>Editar Calificación</h3>
            <p>Alumno: <strong>{alumno[0]}</strong></p>
            <form method="POST">
                <input type="number" step="0.1" name="calificacion" value="{alumno[1] or ''}" required placeholder="0.0">
                <button type="submit" class="btn-save">Guardar Cambio</button>
            </form>
            <a href="/dashboard" class="btn-back">← Volver al inicio</a>
        </div>
    </body>
    '''

HTML_DASHBOARD = '''
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <title>Datos de Cuenta - NutShell</title>
    <style>
        :root {
            --brand-green: #8fa89b;
            --brand-brown: #4a3429;
            --brand-brown-dark: #2c1a11;
            --body-bg: #fdfbf7;
            --text-dark: #2c1a11;
            --card-bg: #ffffff;
            --border-color: #eaddcd;
            --input-bg: #f6f3ed;
        }
        body {
            margin: 0;
            padding: 40px 0;
            font-family: 'Segoe UI', system-ui, sans-serif;
            background-color: var(--body-bg);
            color: var(--text-dark);
            display: flex;
            justify-content: center;
            align-items: flex-start;
            min-height: 100vh;
            box-sizing: border-box;
        }
        .main-wrapper {
            width: 850px;
            max-width: 95%;
            display: flex;
            flex-direction: column;
            gap: 30px;
        }
        .panel-container {
            background: var(--card-bg);
            border-radius: 24px 24px 16px 16px;
            padding: 45px 50px;
            box-shadow: 0 10px 35px rgba(74,52,41,0.04);
            border-top: 12px solid var(--brand-brown);
            position: relative;
            box-sizing: border-box;
        }
        .header-title {
            text-align: center;
            margin-bottom: 35px;
        }
        .header-title h1 {
            margin: 0;
            font-size: 26px;
            color: var(--brand-brown-dark);
            text-transform: uppercase;
            letter-spacing: 1px;
            font-weight: 700;
        }
        .header-title p {
            margin: 5px 0 0 0;
            font-size: 11px;
            color: var(--brand-green);
            font-weight: 700;
            letter-spacing: 2px;
            text-transform: uppercase;
        }
        .section-divider {
            font-size: 13px;
            color: #8a766a;
            font-weight: 600;
            border-bottom: 1px solid #eedecb;
            padding-bottom: 8px;
            margin-bottom: 25px;
        }
        .content-layout {
            display: flex;
            gap: 40px;
        }
        .form-side {
            flex: 1;
        }
        .profile-side {
            width: 180px;
            display: flex;
            flex-direction: column;
            align-items: center;
            padding-top: 10px;
        }
        .avatar-circle {
            width: 130px;
            height: 130px;
            background: #fdfbf7;
            border: 2px dashed #ded5c9;
            border-radius: 50%;
            display: flex;
            justify-content: center;
            align-items: center;
            margin-bottom: 15px;
        }
        .avatar-circle svg {
            width: 60px;
            height: 60px;
            fill: #cbbdaf;
        }
        .avatar-label {
            font-size: 12px;
            color: #a89685;
            font-weight: 600;
            margin-bottom: 25px;
        }
        .control-box {
            background: #f4eee6;
            padding: 10px 20px;
            border-radius: 8px;
            text-align: center;
            width: 100%;
            box-sizing: border-box;
        }
        .control-box span {
            display: block;
            font-size: 10px;
            color: #9c8a7b;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            margin-bottom: 2px;
        }
        .control-box font {
            font-size: 16px;
            color: var(--brand-brown-dark);
            font-weight: 700;
        }
        .form-group {
            margin-bottom: 20px;
        }
        .form-group label {
            display: block;
            font-size: 11px;
            color: var(--brand-brown-dark);
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            margin-bottom: 6px;
        }
        .form-group input {
            width: 100%;
            padding: 12px 16px;
            border: 1px solid #e1d6c7;
            border-radius: 10px;
            font-size: 14px;
            box-sizing: border-box;
            background-color: var(--input-bg);
            color: #554337;
            font-weight: 500;
        }
        .btn-logout {
            display: inline-flex;
            align-items: center;
            background-color: var(--brand-brown);
            color: white;
            padding: 12px 24px;
            text-decoration: none;
            border-radius: 8px;
            font-weight: 700;
            font-size: 14px;
            margin-top: 15px;
            transition: background 0.2s ease;
        }
        .btn-logout:hover {
            background-color: var(--brand-brown-dark);
        }
        
        /* SECCIÓN DE MATERIAS (PARA ALUMNO Y DOCENTE) */
        .materias-container {
            background: var(--card-bg);
            border-radius: 16px;
            padding: 35px 40px;
            box-shadow: 0 10px 35px rgba(74,52,41,0.04);
            border: 1px solid var(--border-color);
            box-sizing: border-box;
        }
        .grid-materias {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
            gap: 20px;
            margin-top: 15px;
        }
        .card-materia {
            background: #fdfbf7;
            border-left: 5px solid var(--brand-green);
            border-radius: 10px;
            padding: 20px;
            border-top: 1px solid #f0e6da;
            border-right: 1px solid #f0e6da;
            border-bottom: 1px solid #f0e6da;
        }
        .card-materia h4 {
            margin: 0 0 10px 0;
            color: var(--brand-brown-dark);
            font-size: 17px;
            font-weight: 700;
        }
        .card-materia p {
            margin: 6px 0;
            font-size: 13.5px;
            color: #6d5243;
        }
        .card-materia strong {
            color: var(--brand-brown-dark);
        }
    </style>
</head>
<body>

    <div class="main-wrapper">
        <div class="panel-container">
            <div class="header-title">
                <h1>Datos del {% if rol == 'personal' %}Docente{% else %}Alumno{% endif %}</h1>
                <p>Nutshell Sistema Escolar • Sesión Activa</p>
            </div>
            
            <div class="section-divider">Información general de la cuenta</div>
            
            <div class="content-layout">
                <div class="form-side">
                    <div class="form-group">
                        <label>Nombre Completo:</label>
                        <input type="text" value="{{ nombre }}" readonly>
                    </div>
                    
                    <div class="form-group">
                        <label>{% if rol == 'personal' %}Departamento Adscrito:{% else %}Carrera Escolar:{% endif %}</label>
                        <input type="text" value="{{ columna_2 }}" readonly>
                    </div>
                    
                    <div class="form-group">
                        <label>{% if rol == 'personal' %}Puesto Curricular:{% else %}Semestre Curricular:{% endif %}</label>
                        <input type="text" value="{{ columna_3 }}" readonly>
                    </div>
                    
                    <div class="form-group">
                        <label>Teléfono de Contacto:</label>
                        <input type="text" value="{{ tel }}" readonly>
                    </div>
                    
                    <div class="form-group">
                        <label>Dirección Particular:</label>
                        <input type="text" value="{{ dir }}" readonly>
                    </div>
                    
                    <a href="/" class="btn-logout">← Cerrar Sesión</a>
                </div>
                
                <div class="profile-side">
                    <div class="avatar-circle">
                        <svg viewBox="0 0 24 24">
                            <path d="M12 12c2.21 0 4-1.79 4-4s-1.79-4-4-4-4 1.79-4 4 1.79 4 4 4zm0 2c-2.67 0-8 1.34-8 4v2h16v-2c0-2.66-5.33-4-8-4z"/>
                        </svg>
                    </div>
                    <div class="avatar-label">Fotografía Digital</div>
                    
                    <div class="control-box">
                        <span>Número de Control:</span>
                        <font>{{ usuario }}</font>
                    </div>
                </div>
            </div>
        </div>

        <div class="materias-container">
            <div class="section-divider" style="margin-bottom: 15px;">
                {% if rol == 'personal' %}✏️ Lista de Materias Asignadas{% else %}🎓 Su Carga de Materias Actual{% endif %}
            </div>

            {% if materias %}
                <div class="grid-materias">
                    {% for materia in materias %}
                        <div class="card-materia">
                            {% if rol == 'estudiante' %}
                                <h4>{{ materia[1] }}</h4>
                                <p><strong>Clave:</strong> {{ materia[0] }}</p>
                                <p><strong>Semestre:</strong> {{ materia[2] }}</p>
                                <p><strong>Calificación:</strong> {{ materia[3] }}</p>
                            {% else %}
                                {# ESTA ES LA PARTE PARA EL DOCENTE #}
                                <h4 style="color:#4a3429;">{{ materia[0] }}</h4>
                                <div style="margin-top: 15px;">
                                    <a href="/materia/{{ materia[0] }}" class="btn-ver" 
                                       style="background:#8fa89b; color:white; padding:8px 15px; text-decoration:none; border-radius:5px;">
                                       Ver alumnos
                                    </a>
                                </div>
                            {% endif %}
                        </div>
                    {% endfor %}
                </div>
            {% else %}
                <p style="color: #8a766a; font-style: italic; font-size: 14px; text-align: center; margin: 20px 0;">
                    No se encontraron materias cargadas para este periodo.
                </p>
            {% endif %}
        </div>
    </div>

</body>
</html>
'''
HTML_LISTA_ALUMNOS = '''
<!DOCTYPE html>
<html lang="es">
<head>
    <style>
    /* Variables de diseño NutShell */
    :root {
        --brand-green: #8fa89b;
        --brand-brown: #4a3429;
        --brand-brown-dark: #2c1a11;
        --body-bg: #fdfbf7;
        --card-bg: #ffffff;
        --border-color: #eaddcd;
    }

    body { 
        font-family: 'Segoe UI', system-ui, sans-serif; 
        background-color: var(--body-bg); 
        padding: 40px; 
        color: var(--brand-brown-dark);
    }
    
    .container { 
        max-width: 900px; 
        margin: auto; 
        background: var(--card-bg); 
        padding: 40px; 
        border-radius: 20px; 
        border: 1px solid var(--border-color); 
        box-shadow: 0 10px 35px rgba(74,52,41,0.04);
    }

    .header { 
        display: flex; 
        align-items: center; 
        gap: 20px; 
        border-bottom: 2px solid var(--brand-green); 
        padding-bottom: 20px; 
        margin-bottom: 30px; 
    }
    .logo { 
        width: 70px; 
        height: 70px; 
        border-radius: 50%; 
        object-fit: cover; 
    }
    h3 { 
        color: var(--brand-brown); 
        margin: 0; 
        font-size: 22px;
        text-transform: uppercase;
        letter-spacing: 1px;
    }

    table { 
        width: 100%; 
        border-collapse: collapse; 
        margin-top: 10px; 
    }
    th { 
        background-color: var(--brand-brown); 
        color: white; 
        padding: 14px; 
        text-align: center; 
        font-size: 14px;
    }
    td { 
        padding: 14px; 
        text-align: center; 
        border-bottom: 1px solid #f0e6da; 
        font-size: 14px;
    }

    .btn-editar { 
        background: var(--brand-green); 
        color: white; 
        padding: 8px 18px; 
        text-decoration: none; 
        border-radius: 8px; 
        font-weight: 600; 
        font-size: 13px;
        display: inline-block; 
        transition: 0.3s; 
    }
    .btn-editar:hover { background: #7a9486; }
    
    .btn-volver { 
        color: var(--brand-brown); 
        display: block; 
        margin-top: 30px; 
        font-weight: bold; 
        text-decoration: none; 
        font-size: 14px;
    }
</style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h3>Gestión de Alumnos: {{ nombre_materia }}</h3>
        </div>
        <table>
            <tr><th>Alumno</th><th>Calificación</th><th>Acción</th></tr>
            {% for a in alumnos %}
            <tr>
                <td>{{ a[1] }}</td>
                <td>{{ a[2] or 'Sin calificar' }}</td>
                <td><a href="/editar_calif/{{ a[0] }}" class="btn-editar">Editar Nota</a></td>
            </tr>
            {% endfor %}
        </table>
        <a href="/dashboard" class="btn-volver" style="
    display: inline-block;
    padding: 10px 20px;
    background-color: #f4eee6;
    color: #4a3429;
    text-decoration: none;
    border-radius: 8px;
    font-weight: 700;
    font-size: 13px;
    border: 1px solid #eaddcd;
    transition: background 0.2s;
">← Volver al inicio</a>
    </div>
</body>
</html>
'''