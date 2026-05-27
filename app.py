from functools import wraps
from flask import Flask, render_template, request, session, redirect
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from sqlalchemy import text

app = Flask(__name__)

bcrypt = Bcrypt(app)

app.secret_key = '123456'

app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:1234@localhost/trabalho_web'

db = SQLAlchemy(app)

def login_required(f):

    @wraps(f)
    def decorated_function(*args, **kwargs):

        if 'usuario' not in session:
            return redirect('/')

        return f(*args, **kwargs)

    return decorated_function

def admin_required(f):

    @wraps(f)
    def decorated_function(*args, **kwargs):

        if 'usuario' not in session:
            return redirect('/')

        if session['tipo'] != 'admin':
            return 'ACESSO NEGADO'

        return f(*args, **kwargs)

    return decorated_function

@app.route('/', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form['email']
        senha = request.form['senha']
        senha_hash = bcrypt.generate_password_hash(senha).decode('utf-8')

        sql = f"""
        SELECT * FROM usuarios
        WHERE email='{email}'
        AND senha='{senha}'
        AND ativo = TRUE
        """

        resultado = db.session.execute(text(sql))

        usuario = resultado.fetchone()

        if usuario:

            session['usuario'] = usuario[1]
            session['tipo'] = usuario[4]

            return redirect('/dashboard')

        return 'LOGIN INVÁLIDO'

    return render_template('login.html')

@app.route('/dashboard')
@login_required
def dashboard():

    return render_template(
        'dashboard.html',
        usuario=session['usuario'],
        tipo=session['tipo']
    )

@app.route('/logout')
def logout():

    session.clear()

    return redirect('/')

@app.route('/admin')
@admin_required
def admin():

    return 'PAINEL ADMIN'

@app.route('/usuarios')
@admin_required
def usuarios():

    if 'usuario' not in session:
        return redirect('/')

    if session['tipo'] != 'admin':
        return 'ACESSO NEGADO'

    sql = "SELECT * FROM usuarios"

    resultado = db.session.execute(text(sql))

    usuarios = resultado.fetchall()

    return render_template(
        'usuarios.html',
        usuarios=usuarios
    )

@app.route('/cadastrar-usuario', methods=['GET', 'POST'])
@admin_required
def cadastrar_usuario():

    if request.method == 'POST':

        nome = request.form['nome']
        email = request.form['email']
        senha = request.form['senha']
        senha_hash = bcrypt.generate_password_hash(senha).decode('utf-8')
        tipo = request.form['tipo']

        sql = f"""
        INSERT INTO usuarios
        (nome, email, senha, tipo, ativo)
        VALUES
        ('{nome}', '{email}', '{senha_hash}', '{tipo}', TRUE)
        """

        db.session.execute(text(sql))
        db.session.commit()

        return redirect('/usuarios')

    return render_template('cadastrar_usuario.html')

@app.route('/desativar-usuario/<id>')
@admin_required 
def desativar_usuario(id):

    sql = f"""
    UPDATE usuarios
    SET ativo = FALSE
    WHERE id = {id}
    """

    db.session.execute(text(sql))
    db.session.commit()

    return redirect('/usuarios')

@app.route('/ativar-usuario/<id>')
@admin_required
def ativar_usuario(id):

    sql = f"""
    UPDATE usuarios
    SET ativo = TRUE
    WHERE id = {id}
    """

    db.session.execute(text(sql))
    db.session.commit()

    return redirect('/usuarios')

if __name__ == '__main__':
    app.run(debug=True)