# Gerarchia utenti: base, Proprietario (P) e Ospite (O)
from datetime import date

class Utente:
    # Classe base con validazione nome e PIN a 5 cifre
    def __init__(self, id: str, nome: str, pin: int, 
                 tipo: str, data_creazione: str = None, ultimo_accesso: str = None,):
        self._valida_nome(nome)
        self._valida_pin(pin)
        self._id = id
        self._nome = nome
        self._pin = pin
        self._tipo = tipo
        oggi = str(date.today())
        self._data_creazione = data_creazione or oggi
        self._ultimo_accesso = ultimo_accesso or oggi

    @staticmethod
    def _valida_nome(nome: str) -> None:
        if not isinstance(nome, str) or not (3 <= len(nome) <= 20):
            raise ValueError("Il nome deve essere una stringa tra 3 e 20 caratteri")

    @staticmethod
    def _valida_pin(pin: int) -> None:
        if not isinstance(pin, int) or pin < 10000 or pin > 99999:
            raise ValueError("Il PIN deve essere un intero di 5 cifre")

    def getId(self) -> str:
        return self._id

    def getNome(self) -> str:
        return self._nome

    def getPin(self) -> int:
        return self._pin

    def getTipo(self) -> str:
        return self._tipo

    def getDataCreazione(self) -> str:
        return self._data_creazione

    def getUltimoAccesso(self) -> str:
        return self._ultimo_accesso

    def setNome(self, nome: str) -> None:
        self._valida_nome(nome)
        self._nome = nome

    def setPin(self, pin: int) -> None:
        self._valida_pin(pin)
        self._pin = pin

    def aggiorna_accesso(self) -> None:
        # Registra la data dell'ultimo accesso
        self._ultimo_accesso = str(date.today())

    def toDict(self) -> dict:
        return {
            "id": self._id,
            "nome": self._nome,
            "pin": self._pin,
            "tipo": self._tipo,
            "data_creazione": self._data_creazione,
            "ultimo_accesso": self._ultimo_accesso,
        }

    @classmethod
    def fromDict(cls, d: dict) -> "Utente":
        return cls(
            d["id"],
            d["nome"],
            d["pin"],
            d["tipo"],
            d.get("data_creazione"),
            d.get("ultimo_accesso"),
        )

    def __str__(self) -> str:
        return f"{self._nome} ({self._tipo}, id: {self._id})"


class Proprietario(Utente):
    # Utente con permessi di gestione (tipo P)
    def __init__(self, id: str, nome: str, pin: int, **kwargs):
        super().__init__(id, nome, pin, "P", **kwargs)


class Ospite(Utente):
    # Utente in sola lettura (tipo O)
    def __init__(self, id: str, nome: str, pin: int, **kwargs):
        super().__init__(id, nome, pin, "O", **kwargs)
