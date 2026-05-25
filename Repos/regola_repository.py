# Persistenza regole automazione (sensore/attuatore e soglie)
import json
from Repos.dispositivo_repository import DispositivoRepository
from Models.dispositivo import Sensore, Attuatore


class RegolaRepository:
    # Collega le regole agli oggetti dispositivo in memoria
    def __init__(self, path: str, dispositivo_repo: DispositivoRepository):
        self._path = path
        self._dispositivo_repo = dispositivo_repo
        self._regole: list[dict] = []
        self.carica()

    def carica(self) -> None:
        # Legge le regole dal JSON e risolve riferimenti a sensori e attuatori
        try:
            with open(self._path, "r", encoding="utf-8") as f:
                dati = json.load(f)
        except FileNotFoundError:
            dati = []

        self._regole = []
        for d in dati:
            sensore_id = d.get("sensore_id", "")
            attuatore = self._dispositivo_repo.trovaPerId(d.get("attuatore_id", ""))
            if isinstance(attuatore, Attuatore):
                if sensore_id == "TEMPO":
                    sensore = "TEMPO"
                else:
                    sensore = self._dispositivo_repo.trovaPerId(sensore_id)
                
                if sensore is not None:
                    self._regole.append({
                        "sensore": sensore,
                        "attuatore": attuatore,
                        "condizione_min": d.get("condizione_min"),
                        "condizione_max": d.get("condizione_max"),
                    })

    def salva(self) -> None:
        dati = []
        for r in self._regole:
            s_id = "TEMPO" if r["sensore"] == "TEMPO" else r["sensore"].getId()
            dati.append({
                "sensore_id": s_id,
                "attuatore_id": r["attuatore"].getId(),
                "condizione_min": r["condizione_min"],
                "condizione_max": r["condizione_max"],
            })
        with open(self._path, "w", encoding="utf-8") as f:
            json.dump(dati, f, indent=2, ensure_ascii=False)

    def tutte(self) -> list:
        return list(self._regole)

    def trovaPerAttuatore(self, attuatore_id: str):
        for regola in self._regole:
            if regola["attuatore"].getId() == attuatore_id:
                return regola
        return None

    def aggiungi(self, regola: dict) -> None:
        # Inserisce o sostituisce la regola dell'attuatore indicato
        for i, r in enumerate(self._regole):
            if r["attuatore"].getId() == regola["attuatore"].getId():
                self._regole[i] = regola
                self.salva()
                return
        self._regole.append(regola)
        self.salva()

    def elimina(self, attuatore_id: str) -> bool:
        for i, regola in enumerate(self._regole):
            if regola["attuatore"].getId() == attuatore_id:
                self._regole.pop(i)
                self.salva()
                return True
        return False
