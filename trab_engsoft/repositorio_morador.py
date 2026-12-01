import mysql.connector

class Repositorio_Morador:
    def __init__(self, db_config):
        self.db_config = db_config
    
    def obter_todos_ids_moradores(self):
        conn = mysql.connector.connect(**self.db_config)
        cursor = conn.cursor()
        cursor.execute("SELECT id_morador FROM morador")
        registros = cursor.fetchall()
        cursor.close()
        conn.close()
        return [row[0] for row in registros]

    def obter_ids_moradores_por_bloco(self, bloco: str):
        conn = mysql.connector.connect(**self.db_config)
        cursor = conn.cursor()
        cursor.execute("SELECT id_morador FROM morador WHERE bloco_morador=%s", (bloco,))
        registros = cursor.fetchall()
        cursor.close()
        conn.close()
        return [row[0] for row in registros]

    def obter_ids_moradores_por_unidade(self, unidade: str):
        conn = mysql.connector.connect(**self.db_config)
        cursor = conn.cursor()
        cursor.execute("SELECT id_morador FROM morador WHERE unidade_morador=%s", (unidade,))
        registros = cursor.fetchall()
        cursor.close()
        conn.close()
        return [row[0] for row in registros]