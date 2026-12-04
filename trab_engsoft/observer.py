from abc import ABC, abstractmethod

class Observer(ABC):
    @abstractmethod
    def update(self):
        pass

#interface padrao do padrao de projeto Observer que define o método update()
#   que será chamado pelo Subject quando houver uma mudança de estado.