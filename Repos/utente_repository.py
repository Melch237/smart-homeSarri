# Persistenza utenti su file JSON
import json
from Models import Utente, Proprietario, Ospite, Amministratore


def _crea_utente(d: dict):
    # Factory: istanzia la sottoclasse corretta in base al tipo
    tipo = d.get("tipo", "P")
    kwargs = {
        "data_creazione": d.get("data_creazione"),
        "ultimo_accesso": d.get("ultimo_accesso"),
    }
    if tipo == "A":
        return Amministratore.fromDict(d)
    if tipo == "O":
        return Ospite(d["id"], d["nome"], d["pin"], **kwargs)
    if tipo == "P":
        return Proprietario(d["id"], d["nome"], d["pin"], **kwargs)
    return Utente.fromDict(d)


class UtenteRepository:
    # CRUD utenti con dizionario id -> oggetto
    def __init__(self, path: str = "utenti.json"):
        self._path = path
        self._utenti: dict = {}
        self.carica()

    def carica(self) -> None:
        try:
            with open(self._path, "r", encoding="utf-8") as f:
                dati = json.load(f)
            self._utenti = {d["id"]: _crea_utente(d) for d in dati}
        except FileNotFoundError:
            self._utenti = {}

    def salva(self) -> None:
        with open(self._path, "w", encoding="utf-8") as f:
            json.dump([u.toDict() for u in self._utenti.values()], f, indent=2)

    def trovaPerId(self, id: str):
        return self._utenti.get(id)

    def trovaPerNome(self, nome: str):
        nome_lower = nome.lower()
        for utente in self._utenti.values():
            if utente.getNome().lower() == nome_lower:
                return utente
        return None

    def aggiungi(self, utente) -> None:
        self._utenti[utente.getId()] = utente
        self.salva()

    def elimina(self, id: str) -> bool:
        if id not in self._utenti:
            return False
        del self._utenti[id]
        self.salva()
        return True

    def tutti(self) -> list:
        return list(self._utenti.values())
