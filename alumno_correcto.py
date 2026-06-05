from flask import Blueprint, render_template_string, session, redirect, url_for
from conexion_datos import conectar_db

alumno_bp = Blueprint('alumno_correcto', __name__)
@alumno_bp.route('/dashboard/alumno')
def dashboard_alumno():
    if 'usuario_id' not in session or session.get('rol') != 'estudiante':
        return redirect(url_for('login'))
        
    usuario = str(session['usuario_id']).strip()
    
    nombre = col2 = col3 = tel = dir_p = ""
    materias_asignadas = [] 

    try:
        db = conectar_db()
        cursor = db.cursor()

      
        cursor.execute("SELECT nombre_completo, carrera, semestre, telefono, direccion FROM alumnos WHERE control = %s", (usuario,))
        res = cursor.fetchone()
        if res:
            nombre, col2, col3, tel, dir_p = res[0], res[1], f"{res[2]}° Semestre", res[3], res[4]

        #
        # No usamos JOIN porque toda la info está en esta tabla
        query = "SELECT 'N/A', materia, '1', IFNULL(calificacion, 'Pendiente') FROM control_inscripciones WHERE no_control = %s"
        cursor.execute(query, (usuario,))
        
        resultado_real = cursor.fetchall()
        
        if resultado_real:
            materias_asignadas = resultado_real
            print(f"DEBUG: BD encontró {len(resultado_real)} materias para {usuario}.")
        else:
            print(f"DEBUG: No hay registros en 'control_inscripciones' para el control: '{usuario}'.")

        db.close()
    except Exception as e:
        print(f"Error crítico en dashboard: {e}")

    return render_template_string(
        HTML_ALUMNO, usuario=usuario, rol='estudiante', nombre=nombre, 
        columna_2=col2, columna_3=col3, tel=tel, dir=dir_p, materias=materias_asignadas
    )
HTML_ALUMNO = '''
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <title>Datos de Cuenta - NutShell</title>
    <style>
        :root { --brand-green: #8fa89b; --brand-brown: #4a3429; --brand-brown-dark: #2c1a11; --body-bg: #fdfbf7; --text-dark: #2c1a11; --card-bg: #ffffff; --border-color: #eaddcd; --input-bg: #f6f3ed; }
        body { margin: 0; padding: 40px 0; font-family: 'Segoe UI', system-ui, sans-serif; background-color: var(--body-bg); color: var(--text-dark); display: flex; justify-content: center; min-height: 100vh; box-sizing: border-box; }
        .main-wrapper { width: 850px; max-width: 95%; display: flex; flex-direction: column; gap: 30px; }
        .panel-container { background: var(--card-bg); border-radius: 24px 24px 16px 16px; padding: 45px 50px; box-shadow: 0 10px 35px rgba(74,52,41,0.04); border-top: 12px solid var(--brand-brown); }
        .header-title { text-align: center; margin-bottom: 35px; }
        .header-title h1 { margin: 0; font-size: 26px; color: var(--brand-brown-dark); text-transform: uppercase; }
        .header-title p { margin: 5px 0 0 0; font-size: 11px; color: var(--brand-green); font-weight: 700; text-transform: uppercase; letter-spacing: 2px; }
        .section-divider { font-size: 13px; color: #8a766a; font-weight: 600; border-bottom: 1px solid #eedecb; padding-bottom: 8px; margin-bottom: 25px; }
        .content-layout { display: flex; gap: 40px; }
        .form-side { flex: 1; }
        .profile-side { width: 180px; display: flex; flex-direction: column; align-items: center; }
        .avatar-circle { width: 130px; height: 130px; background: #fdfbf7; border: 2px dashed #ded5c9; border-radius: 50%; display: flex; justify-content: center; align-items: center; margin-bottom: 15px; }
        .avatar-circle svg { width: 60px; height: 60px; fill: #cbbdaf; }
        .control-box { background: #f4eee6; padding: 10px 20px; border-radius: 8px; text-align: center; width: 100%; box-sizing: border-box; }
        .control-box span { display: block; font-size: 10px; color: #9c8a7b; text-transform: uppercase; }
        .control-box font { font-size: 16px; color: var(--brand-brown-dark); font-weight: 700; }
        .form-group { margin-bottom: 20px; }
        .form-group label { display: block; font-size: 11px; color: var(--brand-brown-dark); font-weight: 700; text-transform: uppercase; margin-bottom: 6px; }
        .form-group input { width: 100%; padding: 12px 16px; border: 1px solid #e1d6c7; border-radius: 10px; background-color: var(--input-bg); color: #554337; box-sizing: border-box; }
        .btn-logout { display: inline-flex; background-color: var(--brand-brown); color: white; padding: 12px 24px; text-decoration: none; border-radius: 8px; font-weight: 700; }
        .materias-container { background: var(--card-bg); border-radius: 16px; padding: 35px 40px; border: 1px solid var(--border-color); }
        .card-materia { background: #fdfbf7; border-radius: 10px; padding: 24px; border: 1px solid #f0e6da; border-left: 5px solid var(--brand-green); }
        .card-materia h4 { margin: 0 0 10px 0; color: var(--brand-brown-dark); font-size: 18px; }
        .badge-calif { display: inline-block; margin-top: 10px; padding: 6px 14px; background-color: #f4eee6; border-radius: 6px; color: var(--brand-brown); font-weight: 700; }
    </style>
</head>
<body>
    <div class="main-wrapper">
        <div class="panel-container">
            <div class="header-title">
                <h1>Datos del Alumno</h1>
                <p>Nutshell Sistema Escolar • Sesión Activa</p>
            </div>
            <div class="section-divider">Información general de la cuenta</div>
            <div class="content-layout">
                <div class="form-side">
                    <div class="form-group"><label>Nombre Completo:</label><input type="text" value="{{ nombre }}" readonly></div>
                    <div class="form-group"><label>Carrera Escolar:</label><input type="text" value="{{ columna_2 }}" readonly></div>
                    <div class="form-group"><label>Semestre Curricular:</label><input type="text" value="{{ columna_3 }}" readonly></div>
                    <div class="form-group"><label>Teléfono de Contacto:</label><input type="text" value="{{ tel }}" readonly></div>
                    <div class="form-group"><label>Dirección Particular:</label><input type="text" value="{{ dir }}" readonly></div>
                    <a href="/" class="btn-logout">← Cerrar Sesión</a>
                </div>
                <div class="profile-side">
                    <div class="avatar-circle"><svg viewBox="0 0 24 24"><path d="M12 12c2.21 0 4-1.79 4-4s-1.79-4-4-4-4 1.79-4 4 1.79 4 4 4zm0 2c-2.67 0-8 1.34-8 4v2h16v-2c0-2.66-5.33-4-8-4z"/></svg></div>
                    <div class="control-box"><span>Número de Control:</span><font>{{ usuario }}</font></div>
                </div>
            </div>
        </div>

        <div class="materias-container">
    <div class="section-divider" style="margin-bottom: 15px;">🎓 Su Carga de Materias Actual</div>
    
    {% if materias %}
        <div style="display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 20px; margin-top: 15px;">
            {% for materia in materias %}
                <div class="card-materia" style="border: 1px solid #ddd; padding: 15px; border-radius: 8px; background-color: #fff;">
                    <h4 style="margin: 0 0 10px 0;">{{ materia[1] }}</h4>
                    <p style="margin: 5px 0;"><strong>Clave:</strong> {{ materia[0] }}</p>
                    <p style="margin: 5px 0;"><strong>Semestre:</strong> {{ materia[2] }}° Semestre</p>
                    <div class="badge-calif" style="margin-top: 10px; padding: 5px; background-color: #f4ece9; border-radius: 4px; font-weight: bold;">
                        Calificación: {{ materia[3] if materia[3] is not none else 'Pendiente' }}
                    </div>
                </div>
            {% endfor %}
        </div>
    {% else %}
        <p style="color: #8a766a; font-style: italic; font-size: 14px; text-align: center; margin: 20px 0;">No se encontraron materias asignadas.</p>
    {% endif %}
</div>
            {% else %}
                <p style="color: #8a766a; font-style: italic; font-size: 14px; text-align: center; margin: 20px 0;">No se encontraron materias asignadas.</p>
            {% endif %}
        </div>
    </div>
</body>
</html>
'''