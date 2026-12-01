from datetime import datetime
from trab_engsoft.observer import Observer
from trab_engsoft.notificacao import Notificacao
from trab_engsoft.comunicado import Comunicado
from trab_engsoft.repositorio_morador import Repositorio_Morador
from trab_engsoft.repositorio_notificacao import Repositorio_Notificacao

class Servico_de_Notificacoes(Observer):
    def __init__(self, publicador, repositorio_morador: Repositorio_Morador, repositorio_notificacao: Repositorio_Notificacao):
        self.publicador = publicador
        self.publicador.attach(self)
        self.repositorio_morador = repositorio_morador
        self.repositorio_notificacao = repositorio_notificacao

    def update(self):
        comunicado_atual = self.publicador.get_state()
        segmentacao = comunicado_atual.segmentacao
        alvo = comunicado_atual.id_alvo
        ids = []
        if segmentacao == 'todos':
            ids = self.repositorio_morador.obter_todos_ids_moradores()
        elif segmentacao == 'bloco':
            ids = self.repositorio_morador.obter_ids_moradores_por_bloco(alvo)
        elif segmentacao == 'unidade':
            ids = self.repositorio_morador.obter_ids_moradores_por_unidade(alvo)
        self.gerar_notificacao_moradores(comunicado_atual, ids)

    def gerar_notificacao_moradores(self, comunicado: Comunicado, ids_moradores: list):
        data_atual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        for id_morador in ids_moradores:
            nova_notificacao = Notificacao(id_morador=id_morador, id_comunicado=comunicado.id_comunicado, data_criacao=data_atual)
            self.repositorio_notificacao.salvar_notificacao(nova_notificacao)

    def listar_notificacoes_morador(self, id_morador: int):
        return self.repositorio_notificacao.listar_notificacoes_morador(id_morador)