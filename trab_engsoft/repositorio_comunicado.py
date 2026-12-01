import mysql.connector
from trab_engsoft.comunicado import Comunicado

class Repositorio_Comunicado:
    def __init__(self, db_config):
            self.db_config = db_config

    def salvar_comunicado(self, comunicado: Comunicado):
        conn = mysql.connector.connect(**self.db_config)
        cursor = conn.cursor()
        valores = (
            comunicado.id_criador,
            comunicado.nome_criador,
            comunicado.titulo,
            comunicado.conteudo,
            comunicado.segmentacao,
            comunicado.id_alvo,
            comunicado.data_publicacao
        )
        cursor.execute("INSERT INTO comunicado (id_criador, nome_criador, titulo, conteudo, segmentacao, id_alvo, data_publicacao) VALUES (%s, %s, %s, %s, %s, %s, %s)", valores)
        comunicado.id_comunicado = cursor.lastrowid
        conn.commit()
        cursor.close()
        conn.close()

    def listar_comunicados_morador(self, id_morador):
        conn = mysql.connector.connect(**self.db_config)
        cursor = conn.cursor()
        cursor.execute("SELECT c.id_comunicado, c.id_criador, c.nome_criador, c.titulo, c.conteudo, c.segmentacao, c.id_alvo, c.data_publicacao FROM comunicado c JOIN morador m ON m.id_morador = %s WHERE c.segmentacao = 'todos' OR (c.segmentacao = 'bloco' AND c.id_alvo = m.bloco) OR (c.segmentacao = 'unidade' AND c.id_alvo = m.unidade) ORDER BY c.data_publicacao DESC", (id_morador,))
        registros = cursor.fetchall()
        cursor.close()
        conn.close()
        return registros
    
    def buscar_comunicado(self, id_comunicado: int):
        conn = mysql.connector.connect(**self.db_config)
        cursor = conn.cursor()
        cursor.execute("SELECT id_comunicado, id_criador, nome_criador, titulo, conteudo, segmentacao, id_alvo,  data_publicacao FROM comunicado WHERE id_comunicado = %s", (id_comunicado,))
        registro = cursor.fetchone()
        cursor.close()
        conn.close()
        return registro

    def listar_todos(self):
        conn = mysql.connector.connect(**self.db_config)
        cursor = conn.cursor()
        cursor.execute("SELECT id_comunicado, id_criador, nome_criador, titulo, conteudo, segmentacao, id_alvo, data_publicacao FROM comunicado ORDER BY data_publicacao DESC")
        registros = cursor.fetchall()
        cursor.close()
        conn.close()
        return registros