from trab_engsoft import app, db
from flask import render_template, url_for, request, redirect
from trab_engsoft.models import Morador, Sindico
from trab_engsoft.forms import MoradorForm, AdmForm


@app.route("/", methods=["GET", "POST"])
def login():
    form = MoradorForm()
    if form.validate_on_submit():
        form.save()
        return redirect(url_for("home"))
    return render_template("login.html", form=form)

@app.route("/loginAdm", methods=["GET", "POST"])
def loginAdm():
    form = AdmForm()
    if form.validate_on_submit():
        form.save()
        return redirect(url_for("home"))
    return render_template("login_adm.html", form=form)

#implementar
@app.route("/criar_conta", methods=["GET", "POST"])
def criar_conta():
    return render_template("criar_conta_morador.html")

#implementar
@app.route("/criar_conta_adm", methods=["GET", "POST"])
def criar_conta_adm():
    return render_template("criar_conta_adm.html")

@app.route("/home")
def home():
    #implementar pegando do banco de dados
    usuario = "Maria"
    nome_completo = "Maria Sena"
    bloco = "A"
    apto = 105
    num_notificacoes = 2
    nao_lidos = 2
    novos_comunicados = 1
    return render_template("home.html", usuario=usuario, nome_completo=nome_completo, bloco=bloco, apto=apto, num_notificacoes=num_notificacoes, nao_lidos=nao_lidos, novos_comunicados=novos_comunicados)

@app.route("/comunicados")
def comunicados():
    # implementar pegando do banco de dados
    usuario = "Maria"
    nome_completo = "Maria Sena"
    bloco = "A"
    apto = 105
    num_notificacoes = 2
    return render_template("comunicados.html", usuario=usuario, nome_completo=nome_completo, bloco=bloco, apto=apto, num_notificacoes=num_notificacoes)

@app.route("/comunicados/detalhe")
def comunicados_detalhe():
    usuario = "Maria"
    nome_completo = "Maria Sena"
    bloco = "A"
    apto = 105
    num_notificacoes = 2
    return render_template("comunicados_detalhe.html", usuario=usuario, nome_completo=nome_completo, bloco=bloco, apto=apto, num_notificacoes=num_notificacoes)

@app.route("/comunicados_adm")
def comunicados_adm():
    return render_template("comunicados_adm.html")

@app.route("/comunicados_adm/novo")
def comunicados_novo():
    return render_template("comunicados_novo.html")

