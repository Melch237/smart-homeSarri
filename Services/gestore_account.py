# Servizio gestione account: login, CRUD e permessi per ruolo
from typing import Optional, Tuple
from Repos import UtenteRepository, LogRepository
from Models import Utente, Proprietario, Ospite, Amministratore


class GestoreAccount:
    def __init__(self, utente_repo: UtenteRepository, log_repo: LogRepository):
        self._utente_repo = utente_repo
        self._log_repo = log_repo

    def login(self, id: str, pin: int) -> Tuple[bool, Optional[object], str]:
        # Verifica credenziali; restituisce esito, utente e messaggio
        utente = self._utente_repo.trovaPerId(id)
        if utente is None:
            return False, None, "Utente non trovato"
        try:
            if utente.getPin() != pin:
                return False, None, "PIN errato"
        except AttributeError:
            return False, None, "PIN errato"
        utente.aggiorna_accesso()
        self._utente_repo.salva()
        self._log_repo.registra("accessi", f"Login: {utente.getNome()} ({utente.getTipo()})")
        return True, utente, f"Benvenuto, {utente.getNome()}"

    def puoGestire(self, utente) -> bool:
        # Proprietario e admin possono modificare il sistema
        return utente.getTipo() in ("P", "A")

    def puoSoloVisualizzare(self, utente) -> bool:
        # L'ospite ha accesso in sola lettura
        return utente.getTipo() == "O"

    def elencaAccount(self) -> list:
        return self._utente_repo.tutti()

    def aggiungiAccount(self, id: str, nome: str, pin: int, tipo: str, azienda: str = "") -> str:
        # Crea Proprietario, Ospite o Amministratore in base al tipo
        if self._utente_repo.trovaPerId(id):
            return f"Account {id} già esistente"
        try:
            if tipo == "A":
                utente = Amministratore(id, nome, pin, azienda)
            elif tipo == "O":
                utente = Ospite(id, nome, pin)
            elif tipo == "P":
                utente = Proprietario(id, nome, pin)
            else:
                return "Tipo non valido. Usa P (Proprietario), O (Ospite) o A (Admin)"
            self._utente_repo.aggiungi(utente)
            self._log_repo.registra("accessi", f"Creato account: {nome}")
            return f"Account creato: {utente}"
        except (ValueError, TypeError) as e:
            return str(e)

    def modificaAccount(self, id: str, nuovo_nome: str, nuovo_pin: int = None) -> str:
        utente = self._utente_repo.trovaPerId(id)
        if utente is None:
            return f"Account {id} non trovato"
        try:
            utente.setNome(nuovo_nome)
            if nuovo_pin is not None:
                utente.setPin(nuovo_pin)
            self._utente_repo.salva()
            self._log_repo.registra("accessi", f"Modificato account: {nuovo_nome}")
            return f"Account modificato: {utente.getNome()}"
        except (ValueError, TypeError) as e:
            return str(e)

    def eliminaAccount(self, id: str) -> str:
        utente = self._utente_repo.trovaPerId(id)
        if utente is None:
            return f"Account {id} non trovato"
        nome = utente.getNome()
        self._utente_repo.elimina(id)
        self._log_repo.registra("accessi", f"Eliminato account: {nome}")
        return f"Account eliminato: {nome}"

    def ricercaUtente(self, nome: str) -> str:
        utente = self._utente_repo.trovaPerNome(nome)
        if utente is None:
            return "Utente non trovato"
        return str(utente)
