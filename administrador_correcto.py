from flask import Blueprint, render_template_string, request, redirect, url_for
from conexion_datos import conectar_db

admin_bp = Blueprint('administrador_correcto', __name__)

HTML_PANEL = '''
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <title>Panel de Administración - NutShell</title>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <style>
        body { font-family: 'Segoe UI', sans-serif; background: #edf1f2; margin: 0; display: flex; height: 100vh; color: #2c3e50; }
        
        
        .sidebar { width: 90px; background: #4a3728; color: white; display: flex; flex-direction: column; justify-content: space-between; flex-shrink: 0; box-shadow: 2px 0 10px rgba(0,0,0,0.1); }
        .sidebar-header { padding: 20px 5px; text-align: center; background: #36281d; font-weight: bold; font-size: 11px; letter-spacing: 1px; border-bottom: 1px solid #5c4533; text-transform: uppercase; }
        .sidebar-menu { list-style: none; padding: 20px 0; margin: 0; flex-grow: 1; text-align: center; }
        .sidebar-menu li { margin-bottom: 15px; }
        .sidebar-menu li a { display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 15px 5px; color: #e6dfd9; text-decoration: none; border-left: 4px solid transparent; transition: all 0.3s ease; }
        .sidebar-menu li a i { font-size: 24px; margin-bottom: 8px; }
        .sidebar-menu li a span { font-size: 11px; font-weight: 600; opacity: 0.8; }
        .sidebar-menu li a:hover, .sidebar-menu li a.active { background: #5c4533; border-left-color: #5d8a66; color: white; }
        .sidebar-menu li a:hover span, .sidebar-menu li a.active span { opacity: 1; }
        
        .btn-logout { display: flex; flex-direction: column; align-items: center; padding: 18px 5px; background: #d9534f; color: white; text-align: center; text-decoration: none; font-weight: bold; font-size: 11px; transition: background 0.3s; }
        .btn-logout i { font-size: 20px; margin-bottom: 5px; }
        .btn-logout:hover { background: #c9302c; }

        
        .main-content { flex-grow: 1; padding: 40px; overflow-y: auto; box-sizing: border-box; }
        .header-area { margin-bottom: 30px; }
        .header-title { margin: 0 0 5px 0; color: #36281d; font-size: 30px; font-weight: 700; }
        .header-subtitle { color: #7f8c8d; margin: 0; font-size: 14px; }
        
       
        .card-container { background: white; padding: 35px; border-radius: 16px; box-shadow: 0 5px 20px rgba(0,0,0,0.04); margin-bottom: 35px; border: 1px solid #e1e8e9; }
        .card-title { margin-top: 0; margin-bottom: 30px; color: #4a3728; font-size: 20px; font-weight: 700; display: flex; align-items: center; gap: 12px; border-bottom: 2px solid #f4f7f8; padding-bottom: 15px; }
        .card-title i { color: #5d8a66; font-size: 22px; }
        
       
        .registro-layout { display: flex; gap: 40px; flex-wrap: wrap; }
        .form-inputs-col { flex-grow: 1; min-width: 300px; }
        
        
        .photo-sidebar-col { width: 200px; display: flex; flex-direction: column; align-items: center; justify-content: flex-start; padding-top: 10px; }
        .photo-placeholder { width: 150px; height: 150px; border-radius: 50%; background: #eef2f3; border: 2px dashed #ccd5d6; display: flex; flex-direction: column; align-items: center; justify-content: center; color: #7f8c8d; position: relative; margin-bottom: 15px; }
        .photo-placeholder i { font-size: 55px; color: #bdc3c7; margin-bottom: 5px; }
        .photo-placeholder span { font-size: 12px; font-weight: bold; }
        .photo-label-info { font-size: 11px; color: #95a5a6; text-align: center; font-weight: 600; text-transform: uppercase; letter-spacing: 0.5px; }

        
        .form-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 20px; margin-bottom: 30px; }
        .form-grid .form-group { display: flex; flex-direction: column; }
        .form-group label { font-size: 13px; font-weight: 700; color: #5a6b6c; margin-bottom: 8px; }
        .form-group input, .form-group select { padding: 12px 16px; border: 1px solid #ccd5d6; border-radius: 10px; font-size: 14px; background-color: #fff; color: #2c3e50; transition: all 0.2s ease; box-sizing: border-box; }
        .form-group input:focus, .form-group select:focus { border-color: #5d8a66; outline: none; box-shadow: 0 0 0 3px rgba(93, 138, 102, 0.15); }
        .form-group input:disabled { background: #f0f3f4; color: #7f8c8d; font-weight: bold; border-color: #d1d9da; }
        
        
        .btn-submit { background: #5d8a66; color: white; border: none; padding: 14px 35px; border-radius: 10px; font-weight: bold; cursor: pointer; transition: background 0.3s, transform 0.1s; font-size: 14px; display: inline-flex; align-items: center; gap: 8px; }
        .btn-submit:hover { background: #4a7052; }
        
        .btn-search { background: #4a3728; color: white; border: none; padding: 12px 24px; border-radius: 10px; font-weight: bold; cursor: pointer; transition: background 0.3s; font-size: 14px; }
        .btn-search:hover { background: #36281d; }
        .btn-clear { padding: 12px 20px; background: #7f8c8d; color: white; text-decoration: none; border-radius: 10px; font-weight: bold; font-size: 14px; transition: background 0.3s; }
        .btn-clear:hover { background: #6c7778; }

       
        .table-container { background: white; padding: 25px; border-radius: 16px; box-shadow: 0 5px 20px rgba(0,0,0,0.04); border: 1px solid #e1e8e9; overflow-x: auto; }
        table { width: 100%; border-collapse: collapse; text-align: left; min-width: 600px; }
        th { background: #f8fafb; color: #5a6b6c; padding: 16px 12px; font-size: 13px; text-transform: uppercase; font-weight: 700; border-bottom: 2px solid #e1e8e9; }
        td { padding: 14px 12px; border-bottom: 1px solid #edf1f2; font-size: 14px; color: #2c3e50; vertical-align: middle; }
        
        .table-input { width: 100%; padding: 8px 12px; border: 1px solid #ccd5d6; border-radius: 6px; font-size: 13px; box-sizing: border-box; }
        .table-input:focus { border-color: #5d8a66; outline: none; }

        .btn-action { border: none; padding: 8px 14px; border-radius: 6px; cursor: pointer; text-decoration: none; font-size: 12px; font-weight: bold; transition: all 0.2s; display: inline-block; text-align: center; }
        .btn-update { background: #5d8a66; color: white; margin-right: 5px; }
        .btn-update:hover { background: #4a7052; }
        .btn-delete { background: #fbeeeed9; color: #d9534f; border: 1px solid #f5c6cb; }
        .btn-delete:hover { background: #d9534f; color: white; }
    </style>
</head>
<body>

    <div class="sidebar">
        <div>
            <div class="sidebar-header"><i class="fa-solid fa-nut"></i><br>NS</div>
            <ul class="sidebar-menu">
                <li>
                    <a href="/administrador/alumnos" class="{% if pestana_activa == 'alumnos' %}active{% endif %}">
                        <i class="fa-solid fa-graduation-cap"></i>
                        <span>Alumnos</span>
                    </a>
                </li>
                <li>
                    <a href="/administrador/docentes" class="{% if pestana_activa == 'docentes' %}active{% endif %}">
                        <i class="fa-solid fa-user-tie"></i>
                        <span>Docentes</span>
                    </a>
                </li>
                <li>
                    <a href="/administrador/admins" class="{% if pestana_activa == 'admins' %}active{% endif %}">
                        <i class="fa-solid fa-sliders"></i>
                        <span>Admins</span>
                    </a>
                </li>
                <li>
                    <a href="/inscripciones/panel">
                        <i class="fa-solid fa-book-bookmark"></i>
                        <span>Inscripciones</span>
                    </a>
                </li>
            </ul>
        </div>
        
        <a href="/" class="btn-logout">
            <i class="fa-solid fa-right-from-bracket"></i>
            <span>Salir</span>
        </a>
    </div>

    <div class="main-content">
        <div class="header-area">
            <h1 class="header-title">Gestión de {{ pestana_activa | capitalize }}</h1>
            <p class="header-subtitle">Registra nuevos folios o realiza una búsqueda específica para modificar elementos de la base de datos.</p>
        </div>

        <div class="card-container">
            <div class="card-title">
                <i class="fa-solid fa-address-card"></i> Registrar Nuevo {{ pestana_activa | capitalize | replace('s', '') }}
            </div>
            
            <form action="/administrador/registrar/{{ pestana_activa }}" method="POST">
                <div class="registro-layout">
                    <div class="form-inputs-col">
                        <div class="form-grid">
                            <div class="form-group">
                                <label>No. Control / ID (Fijo - 8 Dígitos)</label>
                                <input type="text" value="{{ proximo_id }}" disabled style="font-weight: bold; background: #eef2f3;">
                                <input type="hidden" name="control" value="{{ proximo_id }}">
                            </div>
                            <div class="form-group">
                                <label>Contraseña (Máx. 20 letras)</label>
                                <input type="text" name="clave" placeholder="Asignar contraseña" maxlength="20" required>
                            </div>
                            
                            {% if pestana_activa != 'admins' %}
                            <div class="form-group">
                                <label>Nombre Completo</label>
                                <input type="text" name="nombre_completo" placeholder="Ej. Juan Pérez" required>
                            </div>
                            
                            <div class="form-group">
                                {% if pestana_activa == 'alumnos' %}
                                    <label>Carrera Universitaria</label>
                                    <select name="carrera" required>
                                        <option value="" disabled selected>-- Selecciona una Carrera --</option>
                                        <option value="Ing. Mecatrónica">Ing. Mecatrónica</option>
                                        <option value="Ing. Sistemas Computacionales">Ing. Sistemas Computacionales</option>
                                        <option value="Ing. Industrial">Ing. Industrial</option>
                                        <option value="Ing. Electrónica">Ing. Electrónica</option>
                                        <option value="Ing. Mecánica">Ing. Mecánica</option>
                                        <option value="Ing. Eléctrica">Ing. Eléctrica</option>
                                        <option value="Ing. Informática">Ing. Informática</option>
                                        <option value="Ing. Semiconductores">Ing. Semiconductores</option>
                                        <option value="Ing. Logística">Ing. Logística</option>
                                        <option value="Ing. Gestión Empresarial">Ing. Gestión Empresarial</option>
                                        <option value="Lic. Turismo">Lic. Turismo</option>
                                        <option value="Lic. Administración">Lic. Administración</option>
                                    </select>
                                {% else %}
                                    <label>Departamento / Área</label>
                                    <input type="text" name="carrera" placeholder="Ej. Sistemas Computacionales" required>
                                {% endif %}
                            </div>
                            
                            <div class="form-group">
                                <label>Teléfono (10 dígitos)</label>
                                <input type="text" name="telefono" placeholder="4441234567" maxlength="10" pattern="[0-9]{10}">
                            </div>
                            <div class="form-group">
                                <label>Dirección Particular</label>
                                <input type="text" name="direccion" placeholder="Calle, Número y Colonia">
                            </div>
                            {% else %}
                            <div class="form-group">
                                <label>Nombre / Cargo Administrativo</label>
                                <input type="text" name="nombre_completo" placeholder="Ej. Coordinador de Sistemas" required>
                            </div>
                            {% endif %}

                            {% if pestana_activa == 'alumnos' %}
                            <div class="form-group">
                                <label>Semestre Curricular</label>
                                <select name="semestre">
                                    {% for i in range(1, 13) %}
                                    <option value="{{ i }}">{{ i }}° Semestre</option>
                                    {% endfor %}
                                </select>
                            </div>
                            {% endif %}
                        </div>
                        <button type="submit" class="btn-submit">
                            <i class="fa-solid fa-cloud-arrow-up"></i> Guardar Registro en BD
                        </button>
                    </div>

                    <div class="photo-sidebar-col">
                        <div class="photo-placeholder">
                            <i class="fa-solid fa-user"></i>
                            <span>Foto</span>
                        </div>
                        <div class="photo-label-info">Vista Previa</div>
                    </div>
                </div>
            </form>
        </div>

        <div class="card-container" style="padding: 25px 35px;">
            <div class="card-title" style="margin-bottom: 15px; font-size: 17px; border-bottom: none; padding-bottom: 0;">
                <i class="fa-solid fa-magnifying-glass" style="font-size: 18px; color: #4a3728;"></i> Buscador por Folio para Modificación
            </div>
            <form action="/administrador/{{ pestana_activa }}" method="GET" style="display: flex; gap: 15px; align-items: flex-end; flex-wrap: wrap;">
                <div class="form-group" style="flex-grow: 1; min-width: 250px;">
                    <label>Ingresa el Número de Control exacto para habilitar la edición</label>
                    <input type="text" name="buscar" value="{{ busqueda_actual }}" placeholder="Ej. 00000001" required>
                </div>
                <div style="display: flex; gap: 10px;">
                    <button type="submit" class="btn-search">Buscar Registro</button>
                    {% if busqueda_actual %}
                        <a href="/administrador/{{ pestana_activa }}" class="btn-clear">Mostrar Ninguno</a>
                    {% endif %}
                </div>
            </form>
        </div>

        <div class="table-container">
            <div class="card-title" style="font-size: 17px; border-bottom: none; padding-bottom: 0;">
                <i class="fa-solid fa-pen-to-square" style="font-size: 18px; color: #4a3728;"></i> Resultado de la Búsqueda
            </div>
            <table>
                <thead>
                    <tr>
                        <th>Control / ID</th>
                        <th>Clave (Contraseña)</th>
                        <th>Nombre Completo</th>
                        {% if pestana_activa != 'admins' %}
                            <th>Carrera / Depto</th>
                            <th>Teléfono</th>
                            <th>Dirección</th>
                        {% endif %}
                        {% if pestana_activa == 'alumnos' %}
                            <th>Semestre</th>
                        {% endif %}
                        <th style="width: 170px; text-align: center;">Acciones</th>
                    </tr>
                </thead>
                <tbody>
                    {% for fila in lista_datos %}
                    <tr>
                        <form action="/administrador/editar/{{ pestana_activa }}/{{ fila[0] }}" method="POST">
                            <td><b>{{ fila[0] }}</b></td>
                            <td><input type="text" name="clave" value="{{ fila[1] }}" class="table-input" maxlength="20" required></td>
                            <td><input type="text" name="nombre_completo" value="{{ fila[2] }}" class="table-input" required></td>
                            
                            {% if pestana_activa != 'admins' %}
                                <td>
                                    {% if pestana_activa == 'alumnos' %}
                                        <select name="carrera" style="padding: 6px; border-radius: 6px; border: 1px solid #ccd5d6; width: 100%;">
                                            <option value="Ing. Mecatrónica" {% if fila[3] == "Ing. Mecatrónica" %}selected{% endif %}>Ing. Mecatrónica</option>
                                            <option value="Ing. Sistemas Computacionales" {% if fila[3] == "Ing. Sistemas Computacionales" %}selected{% endif %}>Ing. Sistemas Computacionales</option>
                                            <option value="Ing. Industrial" {% if fila[3] == "Ing. Industrial" %}selected{% endif %}>Ing. Industrial</option>
                                            <option value="Ing. Electrónica" {% if fila[3] == "Ing. Electrónica" %}selected{% endif %}>Ing. Electrónica</option>
                                            <option value="Ing. Mecánica" {% if fila[3] == "Ing. Mecánica" %}selected{% endif %}>Ing. Mecánica</option>
                                            <option value="Ing. Eléctrica" {% if fila[3] == "Ing. Eléctrica" %}selected{% endif %}>Ing. Eléctrica</option>
                                            <option value="Ing. Informática" {% if fila[3] == "Ing. Informática" %}selected{% endif %}>Ing. Informática</option>
                                            <option value="Ing. Semiconductores" {% if fila[3] == "Ing. Semiconductores" %}selected{% endif %}>Ing. Semiconductores</option>
                                            <option value="Ing. Logística" {% if fila[3] == "Ing. Logística" %}selected{% endif %}>Ing. Logística</option>
                                            <option value="Ing. Gestión Empresarial" {% if fila[3] == "Ing. Gestión Empresarial" %}selected{% endif %}>Ing. Gestión Empresarial</option>
                                            <option value="Lic. Turismo" {% if fila[3] == "Lic. Turismo" %}selected{% endif %}>Lic. Turismo</option>
                                            <option value="Lic. Administración" {% if fila[3] == "Lic. Administración" %}selected{% endif %}>Lic. Administración</option>
                                        </select>
                                    {% else %}
                                        <input type="text" name="carrera" value="{{ fila[3] }}" class="table-input" required>
                                    {% endif %}
                                </td>
                                <td><input type="text" name="telefono" value="{{ fila[4] }}" class="table-input" maxlength="10" pattern="[0-9]{10}"></td>
                                <td><input type="text" name="direccion" value="{{ fila[5] }}" class="table-input"></td>
                            {% endif %}
                            
                            {% if pestana_activa == 'alumnos' %}
                                <td>
                                    <select name="semestre" style="padding: 6px; border-radius: 6px; border: 1px solid #ccd5d6;">
                                        {% for s in range(1, 13) %}
                                        <option value="{{ s }}" {% if fila[6]|int == s %}selected{% endif %}>{{ s }}°</option>
                                        {% endfor %}
                                    </select>
                                </td>
                            {% endif %}
                            <td style="text-align: center;">
                                <button type="submit" class="btn-action btn-update">Actualizar</button>
                                <a href="/administrador/eliminar/{{ pestana_activa }}/{{ fila[0] }}" class="btn-action btn-delete" onclick="return confirm('¿Seguro que deseas eliminar este registro?');">X</a>
                            </td>
                        </form>
                    </tr>
                    {% else %}
                    <tr>
                        <td colspan="8" style="text-align: center; color: #95a5a6; padding: 40px; font-size: 14px;">
                            {% if busqueda_actual %}
                                <i class="fa-solid fa-triangle-exclamation" style="margin-right: 5px; color: #e74c3c;"></i> No se encontró ningún registro con el ID: "<b>{{ busqueda_actual }}</b>".
                            {% else %}
                                <i class="fa-solid fa-info-circle" style="margin-right: 5px; color: #3498db;"></i> Utiliza el buscador de arriba con un ID válido para consultar y editar la información.
                            {% endif %}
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

def obtener_siguiente_id(pestana):
    proximo_num = 1
    tabla = "alumnos" if pestana == "alumnos" else "personal" if pestana == "docentes" else "admin"
        
    try:
        db = conectar_db()
        cursor = db.cursor()
        cursor.execute(f"SELECT control FROM {tabla}")
        todos = cursor.fetchall()
        db.close()
        
        if todos:
            numeros = []
            for t in todos:
                try:
                    numeros.append(int(t[0]))
                except ValueError:
                    continue
            if numeros:
                proximo_num = max(numeros) + 1
    except Exception as e:
        print(f"Error al calcular autoincremento numérico: {e}")
        
    return f"{proximo_num:08d}"

@admin_bp.route('/administrador/<pestana>', methods=['GET'])
def panel_admin(pestana):
    datos = []
    busqueda = request.args.get('buscar', '').strip()
    proximo = obtener_siguiente_id(pestana)
    
    if busqueda:
        try:
            db = conectar_db()
            cursor = db.cursor()
            if pestana == 'alumnos':
                cursor.execute("SELECT control, clave, nombre_completo, carrera, telefono, direccion, semestre FROM alumnos WHERE control = %s", (busqueda,))
            elif pestana == 'docentes':
                cursor.execute("SELECT control, clave, nombre_completo, departamento, telefono, direccion FROM personal WHERE control = %s", (busqueda,))
            elif pestana == 'admins':
                cursor.execute("SELECT control, clave, nombre_completo FROM admin WHERE control = %s", (busqueda,))
                
            datos = cursor.fetchall()
            db.close()
        except Exception as e:
            print(f"Error al realizar consulta SELECT: {e}")

    return render_template_string(HTML_PANEL, pestana_activa=pestana, lista_datos=datos, proximo_id=proximo, busqueda_actual=busqueda)

@admin_bp.route('/administrador/registrar/<pestana>', methods=['POST'])
def registrar(pestana):
    control = request.form.get('control')
    clave = request.form.get('clave')
    nombre = request.form.get('nombre_completo', '')
    carrera = request.form.get('carrera', '')
    telefono = request.form.get('telefono', '')
    direccion = request.form.get('direccion', '')
    semestre = request.form.get('semestre', 1)
    
    try:
        db = conectar_db()
        cursor = db.cursor()
        if pestana == 'alumnos':
            cursor.execute("INSERT INTO alumnos VALUES (%s, %s, %s, %s, %s, %s, %s)", (control, clave, nombre, carrera, telefono, direccion, semestre))
        elif pestana == 'docentes':
            cursor.execute("INSERT INTO personal VALUES (%s, %s, %s, %s, %s, %s)", (control, clave, nombre, carrera, telefono, direccion))
        elif pestana == 'admins':
            cursor.execute("INSERT INTO admin (control, clave, nombre_completo) VALUES (%s, %s, %s)", (control, clave, nombre))
        
        db.commit()
        db.close()
    except Exception as e: 
        print(f"Error crítico al guardar en la base de datos: {e}")
        
    return redirect(url_for('administrador_correcto.panel_admin', pestana=pestana))

@admin_bp.route('/administrador/eliminar/<pestana>/<id_control>', methods=['GET'])
def eliminar(pestana, id_control):
    try:
        db = conectar_db()
        cursor = db.cursor()
        tabla = "alumnos" if pestana == "alumnos" else "personal" if pestana == "docentes" else "admin"
        cursor.execute(f"DELETE FROM {tabla} WHERE control = %s", (id_control,))
        db.commit()
        db.close()
    except Exception as e: 
        print(f"Error al eliminar: {e}")
    return redirect(url_for('administrador_correcto.panel_admin', pestana=pestana))

@admin_bp.route('/administrador/editar/<pestana>/<id_control>', methods=['POST'])
def editar(pestana, id_control):
    clave = request.form.get('clave')
    nombre = request.form.get('nombre_completo')
    carrera = request.form.get('carrera')
    telefono = request.form.get('telefono')
    direccion = request.form.get('direccion')
    semestre = request.form.get('semestre')
    try:
        db = conectar_db()
        cursor = db.cursor()
        if pestana == 'alumnos':
            cursor.execute("UPDATE alumnos SET clave=%s, nombre_completo=%s, carrera=%s, telefono=%s, direccion=%s, semestre=%s WHERE control=%s", (clave, nombre, carrera, telefono, direccion, semestre, id_control))
        elif pestana == 'docentes':
            cursor.execute("UPDATE personal SET clave=%s, nombre_completo=%s, departamento=%s, telefono=%s, direccion=%s WHERE control=%s", (clave, nombre, carrera, telefono, direccion, id_control))
        elif pestana == 'admins':
            cursor.execute("UPDATE admin SET clave=%s, nombre_completo=%s WHERE control=%s", (clave, nombre, id_control))
        db.commit()
        db.close()
    except Exception as e: 
        print(f"Error al editar: {e}")
    return redirect(url_for('administrador_correcto.panel_admin', pestana='alumnos'))