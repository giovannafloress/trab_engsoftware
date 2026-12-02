from abc import ABC
from trab_engsoft.observer import Observer

class Subject(ABC):
    def __init__(self):
        self.observers: list[Observer] = []
    #Registra todos os observadores que desejam ser notificados quando a classe Subject mudar de estado

    def attach(self, observer: Observer):
        if observer not in self.observers:
            self.observers.append(observer)
    #Inscreve um novo observador na lista de obervadores

    def detach(self, observer: Observer):
        if observer in self.observers:
            self.observers.remove(observer)
    #Remove um observador da lista de obervadores

    def notify(self):
        for observer in self.observers:
            observer.update()
    #Notifica todos os observadores inscritos sobre uma mudança de estado da classe Subject