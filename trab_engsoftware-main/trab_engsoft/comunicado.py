from trab_engsoft.segmentacao import Segmentacao

class Comunicado:
    def __init__(self, id_criador, nome_criador, titulo, conteudo, segmentacao : Segmentacao, id_alvo, data_publicacao):
        self.id_comunicado = None #id definido pelo banco de dados
        self.id_criador = id_criador
        self.nome_criador = nome_criador
        self.titulo = titulo
        self.conteudo = conteudo
        self.segmentacao = segmentacao
        self.id_alvo = id_alvo
        self.data_publicacao = data_publicacao
      
