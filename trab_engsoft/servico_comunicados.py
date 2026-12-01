from datetime import datetime
from trab_engsoft.comunicado import Comunicado
from trab_engsoft.repositorio_comunicado import Repositorio_Comunicado
from trab_engsoft.publicador_de_comunicados import Publicador_de_Comunicados
from trab_engsoft.servico_notificacoes import Servico_de_Notificacoes

class Servico_de_Comunicados:
    def __init__(self, repositorio_comunicado: Repositorio_Comunicado, publicador_de_comunicados: Publicador_de_Comunicados, servico_de_notificacoes: Servico_de_Notificacoes):
        self.repositorio_comunicado = repositorio_comunicado
        self.publicador_de_comunicados = publicador_de_comunicados
        self.servico_de_notificacoes = servico_de_notificacoes

    def publicar_comunicado(self, id_criador, nome_criador, titulo, conteudo, segmentacao, id_alvo):
        novo_comunicado = Comunicado(id_criador, nome_criador = nome_criador, titulo=titulo, conteudo=conteudo, segmentacao=segmentacao, id_alvo=id_alvo, data_publicacao=datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        self.repositorio_comunicado.salvar_comunicado(novo_comunicado)
        self.publicador_de_comunicados.set_state(novo_comunicado)
        
    def listar_comunicados_morador(self, id_morador: int):
        return self.repositorio_comunicado.listar_comunicados_morador(id_morador)
    
    def buscar_comunicado(self, id_comunicado: int):
        return self.repositorio_comunicado.buscar_comunicado(id_comunicado)

    def listar_todos_comunicados(self):
        return self.repositorio_comunicado.listar_todos()

    def listar_notificacoes_morador(self, id_morador: int):
        return self.servico_de_notificacoes.listar_notificacoes_morador(id_morador)