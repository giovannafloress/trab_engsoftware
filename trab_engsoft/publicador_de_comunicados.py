from trab_engsoft.subject import Subject
from trab_engsoft.comunicado import Comunicado

#Classe Concrete Subject, atuando como um publicador de eventos
class Publicador_de_Comunicados(Subject):
    def __init__(self):
        super().__init__()
        self.comunicado_atual = None

    def set_state(self, comunicado_atual : Comunicado):
        self.comunicado_atual = comunicado_atual
        self.notify() 
    #Atualiza o seu estado e notifica todos os seus observadores

    def get_state(self):
        return self.comunicado_atual
    #Permite que os observadores acessem o estado atual, 
    #   permitindo que utilizem as informacoes do comunicado publicado para realizar suas ações