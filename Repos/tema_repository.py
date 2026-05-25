# Persistenza temi grafici e tema attivo
import json
from Models import Tema


class TemaRepository:
    def __init__(self, path: str = "temi.json"):
        self._path = path
        self._temi: dict = {}
        self._tema_attivo: str = ""
        self.carica()

    def carica(self) -> None:
        try:
            with open(self._path, "r", encoding="utf-8") as f:
                contenuto = json.load(f)
            if isinstance(contenuto, dict):
                self._tema_attivo = contenuto.get("tema_attivo", "")
                dati = contenuto.get("temi", [])
            else:
                dati = contenuto
            self._temi = {d["id"]: Tema.fromDict(d) for d in dati}
        except FileNotFoundError:
            self._temi = {}

    def salva(self) -> None:
        with open(self._path, "w", encoding="utf-8") as f:
            json.dump(
                {
                    "tema_attivo": self._tema_attivo,
                    "temi": [t.toDict() for t in self._temi.values()],
                },
                f,
                indent=2,
            )

    def trovaPerId(self, id: str):
        return self._temi.get(id)

    def tutti(self) -> list:
        return list(self._temi.values())

    def getTemaAttivo(self):
        if not self._tema_attivo:
            return None
        return self._temi.get(self._tema_attivo)

    def impostaAttivo(self, id: str) -> None:
        # Imposta il tema corrente e persiste la scelta
        if id in self._temi:
            self._tema_attivo = id
            self.salva()
