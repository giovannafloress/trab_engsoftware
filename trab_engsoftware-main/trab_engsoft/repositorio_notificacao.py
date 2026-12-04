import mysql.connector
from trab_engsoft.notificacao import Notificacao

#Classe responsável por persistir, remover e recuperar as informações das notificações no banco de dados
class Repositorio_Notificacao:
    def __init__(self, db_config):
        self.db_config = db_config

    #Metodo auxiliar para transformar a tupla do banco em um objeto Notificacao
    def _converter_para_objeto(self, linha):
        if not linha:
            return None
        notificacao = Notificacao(
            id_morador=linha[1],
            id_comunicado=linha[2],
            data_criacao=linha[3]
        )
        notificacao.id_notificacao = linha[0]
        return notificacao

    #Salva uma nova notificação no banco de dados
    def salvar_notificacao(self, notificacao: Notificacao):
        conn = mysql.connector.connect(**self.db_config)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO notificacao (id_usuario, id_comunicado, data_hora_criacao) VALUES (%s, %s, %s)",
            (notificacao.id_morador, notificacao.id_comunicado, notificacao.data_criacao)
        )
        conn.commit()
        cursor.close()
        conn.close()

    #Remove uma notificação do banco de dados
    def remover_notificacao(self, id_notificacao: int):
        conn = mysql.connector.connect(**self.db_config)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM notificacao WHERE id_notificacao = %s", (id_notificacao,))
        conn.commit()
        cursor.close()
        conn.close()

    #Retorna todas as notificações pendentes de um morador como uma lista de objetos Notificacao
    def listar_notificacoes_morador(self, id_morador: int):
        conn = mysql.connector.connect(**self.db_config)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id_notificacao, id_usuario, id_comunicado, data_hora_criacao "
            "FROM notificacao WHERE id_usuario = %s ORDER BY data_hora_criacao DESC",
            (id_morador,)
        )
        registros = cursor.fetchall()
        cursor.close()
        conn.close()
        return [self._converter_para_objeto(linha) for linha in registros]
        #Constrói e retorna uma lista de objetos Notificacao a partir dos dados recuperados