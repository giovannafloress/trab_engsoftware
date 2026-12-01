from trab_engsoft.subject import Subject
from trab_engsoft.comunicado import Comunicado

class Publicador_de_Comunicados(Subject):
    def __init__(self):
        super().__init__()
        self.comunicado_atual = None

    def set_state(self, comunicado_atual : Comunicado):
        self.comunicado_atual = comunicado_atual
        self.notify() 

    def get_state(self):
        return self.comunicado_atual