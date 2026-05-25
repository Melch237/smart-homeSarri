# Modello utente con privilegi amministrativi (tipo A)
from datetime import date


class Amministratore:
    # Account admin con validazione nome, PIN e azienda
    def __init__(
        self,
        id: str,
        nome: str,
        pin: int,
        azienda: str,
        data_creazione: str = None,
        ultimo_accesso: str = None,
    ):
        if not isinstance(nome, str) or not (3 <= len(nome) <= 20):
            raise ValueError("Il nome deve essere una stringa tra 3 e 20 caratteri")
        if not isinstance(pin, int) or pin < 10000 or pin > 99999:
            raise ValueError("Il PIN deve essere un intero di 5 cifre")
        self._id = id
        self._nome = nome
        self._pin = pin
        self._azienda = azienda
        self._tipo = "A"
        oggi = str(date.today())
        self._data_creazione = data_creazione or oggi
        self._ultimo_accesso = ultimo_accesso or oggi

    def getId(self) -> str:
        return self._id

    def getNome(self) -> str:
        return self._nome

    def getPin(self) -> int:
        return self._pin

    def getAzienda(self) -> str:
        return self._azienda

    def getTipo(self) -> str:
        return self._tipo

    def setNome(self, nome: str) -> None:
        if not isinstance(nome, str) or not (3 <= len(nome) <= 20):
            raise ValueError("Il nome deve essere una stringa tra 3 e 20 caratteri")
        self._nome = nome

    def setPin(self, pin: int) -> None:
        if not isinstance(pin, int) or pin < 10000 or pin > 99999:
            raise ValueError("Il PIN deve essere un intero di 5 cifre")
        self._pin = pin

    def aggiorna_accesso(self) -> None:
        # Aggiorna la data dell'ultimo login
        self._ultimo_accesso = str(date.today())

    def toDict(self) -> dict:
        # Serializza l'oggetto per il salvataggio su JSON
        return {
            "id": self._id,
            "nome": self._nome,
            "pin": self._pin,
            "azienda": self._azienda,
            "tipo": self._tipo,
            "data_creazione": self._data_creazione,
            "ultimo_accesso": self._ultimo_accesso,
        }

    @classmethod
    def fromDict(cls, d: dict) -> "Amministratore":
        # Ricostruisce un Amministratore da dizionario
        return cls(
            d["id"],
            d["nome"],
            d["pin"],
            d["azienda"],
            d.get("data_creazione"),
            d.get("ultimo_accesso"),
        )

    def __str__(self) -> str:
        return f"{self._nome} [Admin - {self._azienda}] (id: {self._id})"
