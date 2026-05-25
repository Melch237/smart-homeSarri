# Persistenza del registro eventi su file JSON
import json


class LogRepository:
    # Categorie ammesse per i messaggi di log
    CATEGORIE = ("accessi", "dispositivi", "allarmi", "backup", "automazione")

    def __init__(self, path: str = "log.json"):
        self._path = path
        self._log: list = []
        self.carica()

    def carica(self) -> None:
        try:
            with open(self._path, "r", encoding="utf-8") as f:
                self._log = json.load(f)
        except FileNotFoundError:
            self._log = []

    def salva(self) -> None:
        with open(self._path, "w", encoding="utf-8") as f:
            json.dump(self._log, f, indent=2)

    def registra(self, categoria: str, messaggio: str) -> None:
        # Aggiunge una voce e salva su disco
        if categoria not in self.CATEGORIE:
            categoria = "dispositivi"
        voce = {"categoria": categoria, "messaggio": messaggio}
        self._log.append(voce)
        self.salva()

    def recupera_per_categoria(self, categoria: str) -> list:
        return [v for v in self._log if v.get("categoria") == categoria]

    def tutte_categorie(self) -> list:
        return list(self.CATEGORIE)

    def tutti(self) -> list:
        return list(self._log)
