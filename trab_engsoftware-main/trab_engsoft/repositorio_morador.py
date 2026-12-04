import mysql.connector

#Classe responsável por recuperar os dados dos moradores para o envio de notificações
class Repositorio_Morador:
    def __init__(self, db_config):
        self.db_config = db_config

    #Retorna uma lista com o ID de todos os moradores cadastrados
    def obter_todos_ids_moradores(self):
        conn = mysql.connector.connect(**self.db_config)
        cursor = conn.cursor()
        cursor.execute("SELECT id_usuario FROM usuario WHERE is_sindico = FALSE")
        ids = [row[0] for row in cursor.fetchall()]
        cursor.close()
        conn.close()
        return ids

    #Retorna os IDs dos moradores que pertencem a um bloco específico
    def obter_ids_moradores_por_bloco(self, bloco):
        conn = mysql.connector.connect(**self.db_config)
        cursor = conn.cursor()
        cursor.execute("SELECT id_usuario FROM usuario WHERE bloco = %s AND is_sindico = FALSE", (bloco,))
        ids = [row[0] for row in cursor.fetchall()]
        cursor.close()
        conn.close()
        return ids

    #Retorna os IDs dos moradores de uma unidade (aceita formatos "A-101" ou "101")
    def obter_ids_moradores_por_unidade(self, unidade):
        conn = mysql.connector.connect(**self.db_config)
        cursor = conn.cursor()
        
        #Se a string tiver um traço (ex: "A-101"), separa para filtrar pelo bloco e unidade
        if '-' in unidade:
            b, u = unidade.split('-')
            cursor.execute("SELECT id_usuario FROM usuario WHERE bloco = %s AND unidade = %s AND is_sindico = FALSE", (b, u))
        
        #Se for apenas "101", busca direto pela unidade
        else:
            cursor.execute("SELECT id_usuario FROM usuario WHERE unidade = %s AND is_sindico = FALSE", (unidade,))
        # Transforma as tuplas que vêm do banco [(15,), (22,)] em uma lista simples [15, 22]
        ids = [row[0] for row in cursor.fetchall()]
        cursor.close()
        conn.close()
        return ids