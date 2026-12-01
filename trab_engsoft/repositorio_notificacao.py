import mysql.connector
from trab_engsoft.notificacao import Notificacao

class Repositorio_Notificacao:
    def __init__(self, db_config):
            self.db_config = db_config

    def salvar_notificacao(self, notificacao:Notificacao):
        conn = mysql.connector.connect(**self.db_config)
        cursor = conn.cursor()
        cursor.execute("INSERT INTO notificacao (id_morador, id_comunicado, data_criacao) VALUES (%s, %s, %s)", (notificacao.id_morador, notificacao.id_comunicado, notificacao.data_criacao))
        conn.commit()
        cursor.close()
        conn.close()

    def remover_notificacao(self, id_notificacao: int):
            conn = mysql.connector.connect(**self.db_config)
            cursor = conn.cursor()
            cursor.execute("DELETE FROM notificacao WHERE id_notificacao = %s", (id_notificacao,))
            conn.commit()
            cursor.close()
            conn.close()

    def listar_notificacoes_morador(self, id_morador: int):
        conn = mysql.connector.connect(**self.db_config)
        cursor = conn.cursor()
        cursor.execute("SELECT id_notificacao, id_morador, id_comunicado, data_criacao FROM notificacao WHERE id_morador = %s ORDER BY data_criacao DESC", (id_morador,))
        registros = cursor.fetchall()
        cursor.close()
        conn.close()
        return registros
