from abc import ABC
from trab_engsoft.observer import Observer

class Subject(ABC):
    def __init__(self):
        self.observers: list[Observer] = []

    def attach(self, observer: Observer):
        if observer not in self.observers:
            self.observers.append(observer)

    def detach(self, observer: Observer):
        if observer in self.observers:
            self.observers.remove(observer)

    def notify(self):
        for observer in self.observers:
            observer.update()