# Servizio consultazione log per categoria
from Repos import LogRepository


class GestoreStatistiche:
    def __init__(self, log_repo: LogRepository):
        self._log_repo = log_repo

    def elencaCategorie(self) -> list:
        return self._log_repo.tutte_categorie()

    def recuperaDatiLog(self, categoria: str) -> list:
        return self._log_repo.recupera_per_categoria(categoria)

    def visualizzaDati(self, categoria: str) -> str:
        # Formatta i messaggi di log per la visualizzazione
        if categoria not in self._log_repo.CATEGORIE:
            return "Categoria non valida"
        dati = self.recuperaDatiLog(categoria)
        if not dati:
            return f"Nessun dato per la categoria '{categoria}'"
        righe = [f"- {v['messaggio']}" for v in dati]
        return f"Dati categoria '{categoria}':\n" + "\n".join(righe)
