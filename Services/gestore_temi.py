# Servizio applicazione temi grafici all'interfaccia
from Repos import TemaRepository, LogRepository
from Models import Tema


class GestoreTemi:
    def __init__(self, tema_repo: TemaRepository, log_repo: LogRepository):
        self._tema_repo = tema_repo
        self._log_repo = log_repo

    def elencaTemi(self) -> list:
        return self._tema_repo.tutti()

    def applicaTema(self, id: str) -> str:
        # Attiva il tema scelto e registra l'operazione
        tema = self._tema_repo.trovaPerId(id)
        if tema is None:
            return f"Tema {id} non trovato"
        tema.applica()
        self._tema_repo.impostaAttivo(id)
        self._log_repo.registra("accessi", f"Tema applicato: {tema.getNome()}")
        return f"Interfaccia modificata: tema '{tema.getNome()}' applicato"
