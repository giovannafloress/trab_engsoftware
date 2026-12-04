from flask import Flask

from trab_engsoft.repositorio_comunicado import Repositorio_Comunicado
from trab_engsoft.repositorio_notificacao import Repositorio_Notificacao
from trab_engsoft.repositorio_morador import Repositorio_Morador
from trab_engsoft.publicador_de_comunicados import Publicador_de_Comunicados
from trab_engsoft.servico_notificacoes import Servico_de_Notificacoes
from trab_engsoft.servico_comunicados import Servico_de_Comunicados

app = Flask(__name__)
app.secret_key = 'chave_secreta_jambalaia'

db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'condominio'
}


#Instanciacão das classes responsáveis por gerenciar os bancos de dados
repositorio_comunicado = Repositorio_Comunicado(db_config)
repositorio_notificacao = Repositorio_Notificacao(db_config)
repositorio_morador = Repositorio_Morador(db_config)

#Instanciacão do publicador de comunicados (Concrete Subject)
publicador_de_comunicados = Publicador_de_Comunicados()

#Instanciacão do serviço de notificações (Concrete Observer)
servico_de_notificacoes = Servico_de_Notificacoes(
    publicador=publicador_de_comunicados,
    repositorio_morador=repositorio_morador,
    repositorio_notificacao=repositorio_notificacao
)

#Instanciacão do serviço de comunicados (Facade)
servico_de_comunicados = Servico_de_Comunicados(
    repositorio_comunicado=repositorio_comunicado,
    publicador_de_comunicados=publicador_de_comunicados,
    servico_de_notificacoes=servico_de_notificacoes
)

from trab_engsoft import routes

