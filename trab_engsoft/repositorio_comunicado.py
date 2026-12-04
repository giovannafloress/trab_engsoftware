import mysql.connector
from trab_engsoft.comunicado import Comunicado

#Classe responsável por persistir e recuperar comunicados no banco de dados
class Repositorio_Comunicado:
    def __init__(self, db_config):
        self.db_config = db_config

    #Metodo auxiliar para transformar a tupla do banco em um objeto Comunicado
    def _converter_para_objeto(self, linha):
        if not linha:
            return None
        comunicado = Comunicado(
            id_criador=linha[1],
            nome_criador=linha[2],
            titulo=linha[3],
            conteudo=linha[4],
            segmentacao=linha[5],
            id_alvo=linha[6],
            data_publicacao=linha[7]
        )
        comunicado.id_comunicado = linha[0]
        return comunicado

    #Salva um novo comunicado no banco e atualiza a instância com o ID gerado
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
        cursor.execute("INSERT INTO comunicado (id_criador, nome_criador, titulo, conteudo, segmentacao, id_alvo, data_hora_publicacao) VALUES (%s, %s, %s, %s, %s, %s, %s)", valores)
        comunicado.id_comunicado = cursor.lastrowid #retorna o ID gerado
        conn.commit()
        cursor.close()
        conn.close()

    #Retorna apenas os comunicados globais, do bloco ou da unidade do morador
    def listar_comunicados_morador(self, id_usuario):
        conn = mysql.connector.connect(**self.db_config)
        cursor = conn.cursor()
        #Identifica o bloco e unidade pertencentes à conta
        cursor.execute("SELECT bloco, unidade FROM usuario WHERE id_usuario = %s", (id_usuario,))
        resultado = cursor.fetchone()
        #Se o morador não existir retorna uma lista vazia
        if not resultado:
            cursor.close()
            conn.close()
            return []
        bloco, unidade = resultado  
        # A consulta avalia 3 condições, todos, bloco (puxa avisos se o alvo for o bloco exato do morador)
        #   e 'unidade' (testa tanto o formato gerado pela f-string, quanto apenas pelo numero da unidade, como "A-101" e "101")
        cursor.execute(
            "SELECT id_comunicado, id_criador, nome_criador, titulo, conteudo, segmentacao, id_alvo, data_hora_publicacao "
            "FROM comunicado "
            "WHERE segmentacao = 'Todos' "
            "OR (segmentacao = 'Bloco' AND id_alvo = %s) "
            "OR (segmentacao = 'Unidade' AND id_alvo IN (%s, %s)) "
            "ORDER BY data_hora_publicacao DESC",
            (bloco, f"{bloco}-{unidade}", unidade)
        )
        registros = cursor.fetchall()
        cursor.close()
        conn.close()
        #Retorna todos os comunicados destinados ao morador recuperados e 
        #   ordenados do mais recente para o mais antigo pelo banco de dados
        return [self._converter_para_objeto(linha) for linha in registros] 
        #Constrói e retorna uma lista de objetos Comunicado a partir dos dados recuperados
    
    #Recupera um comunicado específico através do seu ID
    def buscar_comunicado(self, id_comunicado: int):
        conn = mysql.connector.connect(**self.db_config)
        cursor = conn.cursor()
        cursor.execute("SELECT id_comunicado, id_criador, nome_criador, titulo, conteudo, segmentacao, id_alvo, data_hora_publicacao " 
        "FROM comunicado " 
        "WHERE id_comunicado = %s",
        (id_comunicado,))
        registro = cursor.fetchone()
        cursor.close()
        conn.close()
        return self._converter_para_objeto(registro)

    #Retorna o histórico completo de todos os comunicados (usado pelo Síndico)
    def listar_todos(self):
        conn = mysql.connector.connect(**self.db_config)
        cursor = conn.cursor()
        cursor.execute("SELECT id_comunicado, id_criador, nome_criador, titulo, conteudo, segmentacao, id_alvo, data_hora_publicacao "
        "FROM comunicado ORDER BY data_hora_publicacao DESC")
        registros = cursor.fetchall()
        cursor.close()
        conn.close()
        return [self._converter_para_objeto(linha) for linha in registros]