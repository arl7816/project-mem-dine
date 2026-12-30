from abc import ABC, abstractmethod
from sqlite3 import Connection

class Package:
    pass

class DataBaseObject[P: Package](ABC):
    @abstractmethod
    def _package_factory(self, row: tuple) -> P:
        pass

    @abstractmethod
    def create(self, con: Connection) -> bool:
        pass