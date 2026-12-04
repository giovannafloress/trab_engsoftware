from datetime import datetime
from trab_engsoft.observer import Observer
from trab_engsoft.notificacao import Notificacao
from trab_engsoft.comunicado import Comunicado
from trab_engsoft.repositorio_morador import Repositorio_Morador
from trab_engsoft.repositorio_notificacao import Repositorio_Notificacao

#Classe de Serviço que atua como Concrete Observer
class Servico_de_Notificacoes(Observer):
    
    #Se inscreve na lista de observadores do publicador (attach)
    def __init__(self, publicador, repositorio_morador: Repositorio_Morador, repositorio_notificacao: Repositorio_Notificacao):
        self.publicador = publicador
        self.publicador.attach(self)
        self.repositorio_morador = repositorio_morador
        self.repositorio_notificacao = repositorio_notificacao

    #Método acionado automaticamente pelo Subject sempre que um novo comunicado é salvo, gerando notificações para os moradores
    #   O método analisa a segmentação do comunicado e gera uma notificação individual para cada morador destinado
    def update(self):
        comunicado_atual = self.publicador.get_state() #Pega o comunicado publicado do publicador
        segmentacao = comunicado_atual.segmentacao
        alvo = comunicado_atual.id_alvo
        ids = []
        #Analisa a regra de segmentação para descobrir quais moradores devem receber o aviso
        if segmentacao == 'Todos':
            ids = self.repositorio_morador.obter_todos_ids_moradores()
        elif segmentacao == 'Bloco':
            ids = self.repositorio_morador.obter_ids_moradores_por_bloco(alvo)
        elif segmentacao == 'Unidade':
            ids = self.repositorio_morador.obter_ids_moradores_por_unidade(alvo)
        self.gerar_notificacao_moradores(comunicado_atual, ids)

    #Cria e salva no banco uma notificação individual para cada morador destinado
    def gerar_notificacao_moradores(self, comunicado: Comunicado, ids_moradores: list):
        data_atual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        for id_morador in ids_moradores:
            nova_notificacao = Notificacao(id_morador=id_morador, 
                                           id_comunicado=comunicado.id_comunicado,
                                           data_criacao=data_atual
                                           )
            self.repositorio_notificacao.salvar_notificacao(nova_notificacao)

    #Delega ao repositório a busca das notificações pendentes de um morador
    def listar_notificacoes_morador(self, id_morador: int):
        return self.repositorio_notificacao.listar_notificacoes_morador(id_morador)

    #Delega ao repositório a exclusão da notificação do banco de dados após a leitura
    def remover_notificacao(self, id_notificacao: int):
        self.repositorio_notificacao.remover_notificacao(id_notificacao)