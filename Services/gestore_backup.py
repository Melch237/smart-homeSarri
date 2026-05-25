# Servizio backup: snapshot di utenti, dispositivi e log
import json
import os
from datetime import datetime
from config import BACKUP_DIR
from Repos import UtenteRepository, DispositivoRepository, LogRepository


class GestoreBackup:
    ORARIO_FINE_GIORNATA = "23:59"  # Orario per backup automatico programmato

    def __init__(
        self,
        utente_repo: UtenteRepository,
        dispositivo_repo: DispositivoRepository,
        log_repo: LogRepository,
        cartella_backup: str = None,
    ):
        self._utente_repo = utente_repo
        self._dispositivo_repo = dispositivo_repo
        self._log_repo = log_repo
        self._cartella = cartella_backup or BACKUP_DIR
        os.makedirs(self._cartella, exist_ok=True)

    def _percorso_backup(self) -> str:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return os.path.join(self._cartella, f"backup_{timestamp}.json")

    def effettuaBackup(self, eseguibile: bool = True) -> tuple[bool, str]:
        # Scrive un file JSON timestampato nella cartella backup
        if not eseguibile:
            return False, "Backup non eseguibile"
        dati = {
            "utenti": [u.toDict() for u in self._utente_repo.tutti()],
            "dispositivi": [d.toDict() for d in self._dispositivo_repo.tutti()],
            "log": self._log_repo.tutti(),
        }
        percorso = self._percorso_backup()
        with open(percorso, "w", encoding="utf-8") as f:
            json.dump(dati, f, indent=2)
        self._log_repo.registra("backup", f"Backup registrato: {percorso}")
        return True, "Backup eseguito"

    def verificaOrarioEBackup(self, orario: str) -> tuple[bool, str]:
        if orario == self.ORARIO_FINE_GIORNATA:
            return self.effettuaBackup(True)
        return False, "Backup non eseguibile"
