import os
from flask import Flask, render_template_string, request, redirect, url_for, send_from_directory, session
from conexion_datos import conectar_db

from inicio_correcto import correcto_bp
from administrador_correcto import admin_bp
from inscripciones_bp import inscripciones_bp

app = Flask(__name__)

app.secret_key = "llave_secreta_nutshell_poo"

app.register_blueprint(correcto_bp)
app.register_blueprint(admin_bp)

app.register_blueprint(inscripciones_bp, url_prefix='/inscripciones')

CARPETA_IMAGENES = r'C:\BOSETO POO\IMAGENES'

@app.route('/external_static/<path:filename>')
def custom_static(filename):
    return send_from_directory(CARPETA_IMAGENES, filename)

@app.route('/')
def index():
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    tipo_usuario_error = 'estudiante'

    if request.method == 'POST':
        tipo_usuario = request.form.get('tipo_usuario')
        usuario = request.form.get('usuario')
        clave = request.form.get('clave')
        tipo_usuario_error = tipo_usuario
        
        try:
            db = conectar_db()
            cursor = db.cursor()
            
            if tipo_usuario == 'estudiante':
                tabla = "alumnos"
            elif tipo_usuario == 'personal':
                tabla = "personal"
            else:
                tabla = "admin"
                
            cursor.execute(f"SELECT * FROM {tabla} WHERE control = %s AND clave = %s", (usuario, clave))
            resultado = cursor.fetchone()
            db.close()
            
            if resultado:
                session['usuario_id'] = usuario      
                session['rol'] = tipo_usuario        

                if tipo_usuario == 'admin':
                    return redirect(url_for('administrador_correcto.panel_admin', pestana='alumnos'))
                else:
                    return redirect(url_for('inicio_correcto.dashboard', usuario=usuario, rol=tipo_usuario))
            else:
                error = "Usuario o contraseña incorrectos."
                
        except Exception as e:
            error = f"Error de conexión: {e}"
            
    return render_template_string(HTML_LOGIN, error=error, tipo_error=tipo_usuario_error)

HTML_LOGIN = '''
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <title>Sistema Escolar - NutShell</title>
    <style>
        :root {
            --brand-green: #8fa89b;            
            --brand-green-hover: #7b9487;       
            --brand-brown: #4a3429;             
            --brand-brown-dark: #2c1a11;        
            --tabs-bg: #f4eee6;                 
            --tabs-text-muted: #bfae9c;        
            --body-bg: #fdfbf7;                 
            --text-dark: #2c1a11;              
            --border-color: #dcd1c4;            
        }

        body { 
            margin: 0; 
            padding: 0; 
            font-family: 'Segoe UI', system-ui, sans-serif; 
            display: flex; 
            justify-content: center;
            align-items: center;
            height: 100vh; 
            background: var(--body-bg); 
            overflow: hidden; 
        }

        .main-container {
            display: flex;
            width: 1000px;
            max-width: 95%;
            height: 580px;
            gap: 25px; 
        }
        
        .card-left { 
            width: 50%; 
            background: #ffffff; 
            display: flex; 
            flex-direction: column; 
            justify-content: space-between; 
            align-items: center; 
            border-radius: 16px;
            box-shadow: 0 10px 30px rgba(74, 52, 41, 0.05);
            overflow: hidden;
            box-sizing: border-box;
            border: 1px solid #f3ebe1;
        }

        .img-jovenes {
            width: 100%;
            height: 82%;
            object-fit: cover;
        }

        .welcome-text-bar {
            width: 100%;
            height: 18%;
            background: #ffffff;
            border-top: 1px solid #f3ebe1;
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            text-align: center;
            padding: 0 20px;
            box-sizing: border-box;
        }

        .welcome-text-bar h3 {
            margin: 0;
            font-size: 16px;
            color: var(--brand-brown);
            font-weight: 700;
        }

        .welcome-text-bar p {
            margin: 3px 0 0 0;
            font-size: 13px;
            color: #8a766a;
        }
        
        .card-right { 
            width: 50%; 
            background: #ffffff;
            border-radius: 16px;
            box-shadow: 0 10px 30px rgba(74, 52, 41, 0.05);
            display: flex; 
            justify-content: center; 
            align-items: center; 
            padding: 40px; 
            box-sizing: border-box; 
            border-top: 6px solid var(--brand-brown);
        }

        .login-box { width: 100%; max-width: 380px; text-align: center; }
        .logo-top { max-width: 100px; height: auto; margin-bottom: 5px; }

        .login-box h1 {
            font-size: 24px;
            color: var(--text-dark);
            margin: 0 0 25px 0;
            font-weight: 700;
            letter-spacing: -0.5px;
        }
        
        .tabs { 
            display: flex; 
            background: var(--tabs-bg); 
            padding: 5px; 
            border-radius: 30px; 
            margin-bottom: 30px; 
            position: relative;
            justify-content: space-between;
        }
        
        .tab-link { 
            text-decoration: none; 
            color: #6d5243; 
            font-weight: 700; 
            font-size: 13px; 
            padding: 10px 10px; 
            transition: color 0.3s ease; 
            cursor: pointer; 
            border: none; 
            background: transparent; 
            width: 33.33%; 
            text-align: center; 
            border-radius: 25px;
            z-index: 2;
        }
        
        .tab-link.active { color: #ffffff !important; }
        
        .selector-bg {
            position: absolute;
            top: 5px;
            left: 5px;
            height: calc(100% - 10px);
            width: calc(33.33% - 7px);
            background: var(--brand-brown); 
            border-radius: 25px;
            z-index: 1;
            transition: transform 0.35s cubic-bezier(0.4, 0, 0.2, 1);
        }
        
        .slider-wrapper { width: 100%; overflow: hidden; position: relative; }
        .slider-content { display: flex; width: 300%; transition: transform 0.45s cubic-bezier(0.4, 0, 0.2, 1); }
        .form-section { width: 33.333%; box-sizing: border-box; padding: 0 5px; }
        
        .form-group { margin-bottom: 20px; text-align: left; }
        .form-group label { display: block; font-size: 13px; color: #5c473c; font-weight: 600; margin-bottom: 6px; text-transform: uppercase; letter-spacing: 0.5px; }
        .form-group input { 
            width: 100%; 
            padding: 12px 14px; 
            border: 1.5px solid var(--border-color); 
            border-radius: 8px; 
            font-size: 14px; 
            box-sizing: border-box; 
            background: #faf8f5;
            color: var(--text-dark);
            transition: all 0.3s ease; 
        }
        .form-group input:focus { 
            border-color: var(--brand-green); 
            outline: none; 
            background: #ffffff;
            box-shadow: 0 0 0 3px rgba(143, 168, 155, 0.2); 
        }
        
        .btn-login { 
            width: 100%; 
            background: var(--brand-green); 
            color: white; 
            border: none; 
            padding: 13px; 
            border-radius: 8px; 
            font-size: 15px; 
            font-weight: bold; 
            cursor: pointer; 
            transition: all 0.2s ease; 
            margin-top: 5px; 
            box-shadow: 0 4px 12px rgba(143, 168, 155, 0.2);
        }
        .btn-login:hover { background: var(--brand-green-hover); transform: translateY(-0.5px); }
        .error-msg { text-align: left; background: #fff5f5; color: #c0392b; padding: 10px 12px; border-radius: 8px; font-size: 13px; margin-bottom: 20px; font-weight: 500; border-left: 4px solid #e74c3c; }
    </style>
</head>
<body>

    <div class="main-container">
        <div class="card-left">
            <img src="/external_static/logo_jovenes.png" class="img-jovenes" alt="Estudiantes">
            <div class="welcome-text-bar">
                <h3>Bienvenido al Portal NutShell</h3>
                <p>Innovación para su futuro académico.</p>
            </div>
        </div>

        <div class="card-right">
            <div class="login-box">
                <img src="/external_static/logo.jpeg" class="logo-top" alt="Logo NutShell">
                <h1>Iniciar Sesión <i>(Login)</i></h1>
                
                <div class="tabs">
                    <div class="selector-bg" id="selector"></div>
                    <button type="button" class="tab-link" onclick="cambiarPestana('estudiante', 0)">Estudiantes</button>
                    <button type="button" class="tab-link" onclick="cambiarPestana('personal', 1)">Personal</button>
                    <button type="button" class="tab-link" onclick="cambiarPestana('admin', 2)">Admins</button>
                </div>
                
                {% if error %}
                    <div class="error-msg">{{ error }}</div>
                {% endif %}
                
                <div class="slider-wrapper">
                    <div class="slider-content" id="slider">
                        
                        <div class="form-section">
                            <form method="POST" action="/login">
                                <input type="hidden" name="tipo_usuario" value="estudiante">
                                <div class="form-group">
                                    <label>Número de control</label>
                                    <input type="text" name="usuario" placeholder="Ej. 25181353" required>
                                </div>
                                <div class="form-group">
                                    <label>Contraseña</label>
                                    <input type="password" name="clave" placeholder="••••••••" required>
                                </div>
                                <button type="submit" class="btn-login">Iniciar sesión</button>
                            </form>
                        </div>

                        <div class="form-section">
                            <form method="POST" action="/login">
                                <input type="hidden" name="tipo_usuario" value="personal">
                                <div class="form-group">
                                    <label>Número de control / ID</label>
                                    <input type="text" name="usuario" placeholder="Ej. Personal ID" required>
                                </div>
                                <div class="form-group">
                                    <label>Contraseña</label>
                                    <input type="password" name="clave" placeholder="••••••••" required>
                                </div>
                                <button type="submit" class="btn-login">Iniciar sesión</button>
                            </form>
                        </div>

                        <div class="form-section">
                            <form method="POST" action="/login">
                                <input type="hidden" name="tipo_usuario" value="admin">
                                <div class="form-group">
                                    <label>Número de control / ID</label>
                                    <input type="text" name="usuario" placeholder="Ej. admin01" required>
                                </div>
                                <div class="form-group">
                                    <label>Contraseña</label>
                                    <input type="password" name="clave" placeholder="••••••••" required>
                                </div>
                                <button type="submit" class="btn-login">Iniciar sesión</button>
                            </form>
                        </div>
                        
                    </div>
                </div>
            </div>
        </div>
    </div>

    <script>
        const slider = document.getElementById('slider');
        const selector = document.getElementById('selector');
        const botones = document.querySelectorAll('.tab-link');

        function cambiarPestana(tipo, indice) {
            let desplazamientoForm = indice * -33.333;
            slider.style.transform = `translateX(${desplazamientoForm}%)`;
            selector.style.transform = `translateX(calc(${indice * 100}% + ${indice * 2}px))`;
            botones.forEach(btn => btn.classList.remove('active'));
            botones[indice].classList.add('active');
        }

        window.onload = function() {
            let tipoError = "{{ tipo_error }}";
            if (tipoError === "personal") {
                cambiarPestana('personal', 1);
            } else if (tipoError === "admin") {
                cambiarPestana('admin', 2);
            } else {
                cambiarPestana('estudiante', 0);
            }
        };
    </script>
</body>
</html>
'''

if __name__ == '__main__':
    app.run(debug=True)