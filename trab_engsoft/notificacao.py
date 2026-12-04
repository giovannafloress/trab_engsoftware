class Notificacao:
    def __init__(self, id_morador, id_comunicado, data_criacao):
        self.id_notificacao = None #id definido pelo banco de dados
        self.id_morador = id_morador
        self.id_comunicado = id_comunicado
        self.data_criacao = data_criacao