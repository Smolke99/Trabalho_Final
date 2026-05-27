from app import db

class Usuario(db.Model):

    __tablename__ = 'usuarios'

    id = db.Column(db.Integer, primary_key=True)

    nome = db.Column(db.String(100))

    email = db.Column(db.String(100), unique=True)

    senha = db.Column(db.String(255))

    tipo = db.Column(db.String(20))

    ativo = db.Column(db.Boolean)