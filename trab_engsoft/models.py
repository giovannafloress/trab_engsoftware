from trab_engsoft.init import db
from datetime import datetime

class Morador(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome_morador = db.Column(db.String, nullable=False)
    email_morador = db.Column(db.String, nullable=False, unique=True)
    senha_morador = db.Column(db.String, nullable=False)
    bloco_morador = db.Column(db.String, nullable=False)
    apartamento_morador = db.Column(db.Integer, nullable=False)


class Sindico(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome_sindico = db.Column(db.String, nullable=False)
    email_sindico = db.Column(db.String, nullable=False, unique=True)
    senha_sindico = db.Column(db.String, nullable=False)


class Mensagem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    titulo_mensagem = db.Column(db.String, nullable=False)
    texto_mensagem = db.Column(db.String, nullable=False)
    data_mensagem = db.Column(db.Date, nullable=False)
    tipo_mensagem = db.Column(db.String, nullable=False)
    enviar_para = db.Column(db.String, nullable=False)
    remetente = db.Column(db.String, nullable=False)


    # comandos do bd para atualizar o banco
    # flask db migrate -m "mensagem"
    # flask db upgrade