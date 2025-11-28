from flask import Flask, render_template, request, redirect, session, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, Cadastrados, Planos, Pagamentos
from dotenv import load_dotenv
import os

# ------------------------------
# Configurações
# ------------------------------
env_path = os.path.join(os.path.dirname(__file__), '.env')
load_dotenv(dotenv_path=env_path)

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "chave-secreta-padrao")
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv("DATABASE_URL")
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)  # <- usar o db do models.py

# ------------------------------
# Criar tabelas e inserir planos se não existir
# ------------------------------
with app.app_context():
    db.create_all()
    if Planos.query.count() == 0:
        planos_iniciais = [
            Planos(nome="Básico", preco=19.90, qualidade="720p", horas_live="30h/mês", chat="Padrão", monetizacao="Não disponível"),
            Planos(nome="Pro", preco=39.90, qualidade="Full HD", horas_live="100h/mês", chat="Personalizável", monetizacao="Limitada"),
            Planos(nome="Premium", preco=79.90, qualidade="4K", horas_live="Ilimitado", chat="Avançado + Emojis exclusivos", monetizacao="Total")
        ]
        db.session.add_all(planos_iniciais)
        db.session.commit()
        print("Planos adicionados!")

# ------------------------------
# Rotas
# ------------------------------
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/cadastro', methods=['GET', 'POST'])
def cadastro():
    mensagem = None
    cor = "primary"
    if request.method == "POST":
        nome = request.form.get('nome')
        sobrenome = request.form.get('sobrenome')
        email = request.form.get('email')
        senha = request.form.get('password')
        telefone = request.form.get('telefone')
        cpf = request.form.get('cpf')

        if not (nome and sobrenome and email and senha and telefone and cpf):
            mensagem = "⚠️ Preencha todos os campos!"
            cor = "warning"
        else:
            senha_hash = generate_password_hash(senha)
            novo_usuario = Cadastrados(nome=nome, sobrenome=sobrenome, email=email, senha=senha_hash, telefone=telefone, cpf=cpf)
            try:
                db.session.add(novo_usuario)
                db.session.commit()
                session['usuario_id'] = novo_usuario.id
                session['usuario_nome'] = novo_usuario.nome
                return redirect('/planos')
            except Exception as e:
                db.session.rollback()
                mensagem = f"❌ Erro ao cadastrar: {str(e)}"
                cor = "danger"

    return render_template('cadastro.html', mensagem=mensagem, cor=cor)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == "GET":
        return render_template('login.html')

    data = request.get_json()
    email = data.get("email")
    senha = data.get("senha")

    usuario = Cadastrados.query.filter_by(email=email).first()
    if email == "adm" and senha == "1234":
        session['admin'] = True
        return jsonify({"status": "ok", "redirect": "/crudFilmesUsuarios"})
    if not usuario or not check_password_hash(usuario.senha, senha):
        return jsonify({"status": "erro", "mensagem": "Email ou senha incorreto!"})
    # Caso seja admin
    

    session['usuario_id'] = usuario.id
    session['usuario_nome'] = usuario.nome
    return jsonify({"status": "ok", "redirect": "/home"})
    

@app.route('/planos')
def planos():
    lista_planos = Planos.query.all()
    return render_template('planos.html', planos=lista_planos)

@app.route('/pagamento', methods=['GET', 'POST'])
def pagamento():
    if request.method == "GET":
        return render_template("pagamento.html")

    data = request.get_json()

    if not data:
        return jsonify({"status": "erro", "mensagem": "Nenhum dado recebido"})

    plano_id = data.get("plano_id")
    metodo = data.get("metodo")
    usuario_id = session.get("usuario_id")

    if not usuario_id:
        return jsonify({"status": "erro", "mensagem": "Usuário não logado"})

    if not plano_id:
        return jsonify({"status": "erro", "mensagem": "Plano não encontrado no envio!"})

    plano = Planos.query.get(plano_id)

    if not plano:
        return jsonify({"status": "erro", "mensagem": "Esse plano não existe no banco"})

    # Cria o pagamento
    pagamento = Pagamentos(
        usuario_id=usuario_id,
        plano_id=plano.id,
        metodo_pagamento=metodo,
        status="pago",
        valor=plano.preco
    )

    db.session.add(pagamento)
    db.session.commit()

    # Atualiza o usuário com plano_id e pagamento_id
    usuario = Cadastrados.query.get(usuario_id)
    usuario.plano_id = plano.id
    usuario.pagamento_id = pagamento.id
    db.session.commit()

    return jsonify({"status": "ok", "redirect": "/login"})


@app.route('/home')
def home():
    return render_template('home.html')
@app.route('/esqueciasenha')
def esqueciasenha():
    return render_template('esqueciasenha.html')
@app.route('/crudFilmesUsuarios')
def crudFilmesUsuarios():
    if not session.get('admin'):
        return redirect('/login')
    return render_template('crudFilmesUsuarios.html')


if __name__ == "__main__":
    app.run(debug=True)
