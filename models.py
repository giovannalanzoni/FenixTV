from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

# ------------------------------
# Tabela de usuários
# ------------------------------
class Cadastrados(db.Model):
    __tablename__ = 'teste3'

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    sobrenome = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    senha = db.Column(db.String(255), nullable=False)
    telefone = db.Column(db.String(20), nullable=False)
    cpf = db.Column(db.String(14), unique=True, nullable=False)

    # Novas colunas
    plano_id = db.Column(db.Integer, db.ForeignKey('planos.id'), nullable=True)
    pagamento_id = db.Column(db.Integer, db.ForeignKey('pagamentos.id'), nullable=True)

    # Relacionamentos
    pagamentos = db.relationship(
        'Pagamentos',
        backref='usuario',
        lazy=True,
        foreign_keys='Pagamentos.usuario_id'
    )
    plano = db.relationship('Planos')


# ------------------------------
# Tabela de Planos
# ------------------------------
class Planos(db.Model):
    __tablename__ = 'planos'

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(50), unique=True, nullable=False)
    preco = db.Column(db.Float, nullable=False)
    qualidade = db.Column(db.String(50), nullable=False)
    horas_live = db.Column(db.String(50), nullable=False)
    chat = db.Column(db.String(100), nullable=False)
    monetizacao = db.Column(db.String(100), nullable=False)

    pagamentos = db.relationship('Pagamentos', backref='plano', lazy=True)

    def __repr__(self):
        return f'<Plano {self.nome}>'

# ------------------------------
# Tabela de Pagamentos
# ------------------------------
class Pagamentos(db.Model):
    __tablename__ = 'pagamentos'

    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('teste3.id'), nullable=False)
    plano_id = db.Column(db.Integer, db.ForeignKey('planos.id'), nullable=False)
    metodo_pagamento = db.Column(db.String(50), nullable=False)
    status = db.Column(db.String(50), default="pendente")  # pendente, pago, cancelado
    valor = db.Column(db.Float, nullable=False)

    def __repr__(self):
        return f'<Pagamento {self.id} - Usuário {self.usuario_id} - Plano {self.plano_id}>'
