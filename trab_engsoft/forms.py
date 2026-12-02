from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, IntegerField
from wtforms.validators import DataRequired, Length, Email
from trab_engsoft.models import Morador, Sindico
from trab_engsoft.init import db

class MoradorForm(FlaskForm):
    nome = StringField("Nome", validators=[DataRequired()])
    apartamento = IntegerField("Apartamento", validators=[DataRequired()])
    bloco = StringField("Bloco", validators=[DataRequired()])
    email = StringField("Email", validators=[DataRequired(), Email()])
    senha = PasswordField("Senha", validators=[DataRequired(), Length(min=8, max=20)])
    btnSubmit = SubmitField("Enviar")

    def save(self):
        morador = Morador(nome_morador=self.nome.data, email_morador=self.email.data, senha_morador=self.senha.data, bloco_morador=self.bloco.data, apartamento_morador=self.apartamento.data)

        db.session.add(morador)
        db.session.commit()


class AdmForm(FlaskForm):
    nome = StringField("Nome", validators=[DataRequired()])
    email = StringField("Email", validators=[DataRequired(), Email()])
    senha = PasswordField("Senha", validators=[DataRequired(), Length(min=8, max=20)])
    btnSubmit = SubmitField("Enviar")

    def save(self):
        adm = Sindico(nome_sindico=self.nome.data, email_sindico=self.email.data, senha_sindico=self.senha.data)

        db.session.add(adm)
        db.session.commit()