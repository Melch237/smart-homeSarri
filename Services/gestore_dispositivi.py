# Servizio CRUD dispositivi, regole e allarmi
from Repos import DispositivoRepository, LogRepository
from Models.dispositivo import Sensore, Attuatore
from Services.gestore_automazione import GestoreAutomazione


class GestoreDispositivi:
    # Coordina repository, log e automazione
    TIPI_SENSORE = Sensore.TIPI_VALIDI
    TIPI_ATTUATORE = Attuatore.TIPI_VALIDI

    def __init__(
        self,
        dispositivo_repo: DispositivoRepository,
        log_repo: LogRepository,
        gestore_automazione: GestoreAutomazione,
    ):
        self._repo = dispositivo_repo #Gestisce il file JSON dei dispositivi
        self._log = log_repo #Gestisce il salvataggio dei log
        self._automazione = gestore_automazione #Gestisce le regole logiche di automazione

    def elencaDispositivi(self) -> list:
        #Restituisce lista di tutti i dispositivi
        return self._repo.tutti()

    def elencaSensori(self) -> list:
        #Restituisce lista di tutti i sensori
        return self._repo.sensori()

    def elencaAttuatori(self) -> list:
        #Restituisce lista di tutti gli attuatori
        return self._repo.attuatori()

    def aggiungiAttuatore(self, id: str, nome: str, intensita: float, stanza: str,
        tipo_attuatore: str, stato: bool = False, valore_impostato: float = None,) -> str:
        #Verifica se l'ID scelto è gia occupato da un altro dispositivo
        if self._repo.trovaPerId(id):
            return f"Dispositivo {id} già esistente"
        try:
            a = Attuatore(
                id=id,
                nome=nome,
                stato=stato,
                stanza=stanza,
                tipo_attuatore=tipo_attuatore,
                valore_impostato=valore_impostato,
                intensita=intensita,
            )
            #Aggiunge l'oggetto appena creato nel repository e lo salva su JSON
            self._repo.aggiungi(a)
            #Scrive l'evento nel registro dei log sotto la categoria "dispositivi"
            self._log.registra("dispositivi", f"Aggiunto attuatore: {nome} ({tipo_attuatore})")
            return f"Attuatore aggiunto: {a}"
        except (ValueError, TypeError) as e:
            #Se i dati non sono valida da l'errore
            return f"Impossibile aggiungere l'attuatore: {e}"
    
    def modificaDispositivo(self, id: str, nuova_intensita: float, nuovo_nome: str, nuovo_stato: bool = None) -> str:
        #Modifica le informazioni base di un dispositivo
        disp = self._repo.trovaPerId(id)
        vecchio_nome = disp.getNome()
        disp.setIntensita(nuova_intensita)
        #Se il dispositivo cercato non esiste, interrompe l'operazione
        if disp is None:
            return f"Dispositivo {id} non trovato"
        try:
            #Aggiorna il nome del dispositivo
            if nuovo_nome is None or nuovo_nome == "":
                disp.setNome(vecchio_nome)
            else:
                disp.setNome(nuovo_nome) 
            #Modifica lo stato ON/OFF solo se è stato richiesto 
            if nuovo_stato is not None and not isinstance(disp, Sensore):
                disp.setStato(nuovo_stato)
            #Rende permanenti le modifiche salvando sul file JSON
            self._repo.salva()
            #Registra la modifica nei log
            self._log.registra("dispositivi", f"Modificato dispositivo: {vecchio_nome} Nuovo nome: {nuovo_nome}")
            return f"Dispositivo modificato: {disp.getNome()} Vecchio nome: {vecchio_nome}"
        except (ValueError, TypeError) as e:
            #Gestisce eventuali errori
            return str(e)
        
    def cambiaStato(self, id: str, nuovo_stato: bool) -> str:
        #Cambia lo stato di base del dispositivo ON/OFF
        disp = self._repo.trovaPerId(id)
        if disp is None:
            return f"Dispositivo {id} non trovato"
        #I sensori leggono solo l'ambiente non possono essere accessi o spenti
        if isinstance(disp, Sensore):
            return "I sensori non hanno uno stato modificabile"
        try:
            #Imposta lo stato dell'attuatore
            disp.setStato(nuovo_stato)
            #Salva la modifica su disco
            self._repo.salva()
            #Registra l'azione nel log 
            self._log.registra("dispositivi", f"Stato cambiato: {disp.getNome()} → {'ON' if nuovo_stato else 'OFF'}")
            return f"{disp.getNome()} → {'ON' if nuovo_stato else 'OFF'}"
        except (ValueError, TypeError) as e:
            return str(e)

    def eliminaDispositivo(self, id: str) -> str:
        #Rimuovere un attuatore dal sistema e cancella anche le sue regole
        disp = self._repo.trovaPerId(id)
        if disp is None:
            return f"Dispositivo {id} non trovato"
        #I sensori non possono essere eliminati
        if isinstance(disp, Sensore):
            return "I sensori sono fissi e non possono essere eliminati"
        
        #Se è un attuatore, prima di eliminarlo, rimuove anche le sue regole
        if isinstance(disp, Attuatore):
            try:
                self._automazione.eliminaRegola(id)
            except ValueError:
                pass
        nome = disp.getNome()
        self._repo.elimina(id)
        self._log.registra("dispositivi", f"Eliminato dispositivo: {nome}")
        return f"Dispositivo eliminato: {nome}"

    def ricercaDispositivo(self, nome: str) -> str:
        #Cerca il dispositivo
        disp = self._repo.trovaPerNome(nome)
        if disp is None:
            return "Dispositivo non trovato"
        return str(disp)

    def recuperaDettagli(self, id: str) -> str:
        #Cerca un dispositivo per ID e ne restituisce la stringa
        disp = self._repo.trovaPerId(id)
        if disp is None:
            return f"Dispositivo {id} non trovato"
        return str(disp)

    def trovaDispositivo(self, id: str):
        #Restituisce direttamente l'oggetto del dispositivo cercato
        return self._repo.trovaPerId(id)

    def getRegolaPerAttuatore(self, attuatore_id: str):
        #Chiede al gestore automazione la regola legata a un attuatore
        return self._automazione.getRegolaPerAttuatore(attuatore_id)

    def impostaRegola(
        self,
        sensore_id: str,
        attuatore_id: str,
        condizione_min=None,
        condizione_max=None,
    ) -> str:
        #Mette in comunicazione un sensore e un attuatore creando una regola
        attuatore = self._repo.trovaPerId(attuatore_id)

        #Controlli di sicurezza per assicurarsi che gli ID corrispondono ai tipi corretti
        if not isinstance(attuatore, Attuatore):
            return f"Attuatore '{attuatore_id}' non trovato"
        if sensore_id == "TEMPO":
            sensore = "TEMPO"
            nome_sensore = "Tempo Real-time"
        else:
            sensore = self._repo.trovaPerId(sensore_id)
            if not isinstance(sensore, Sensore):
                return f"Sensore '{sensore_id}' non trovato"
            nome_sensore = sensore.getNome()
        #Invia gli oggetti al gestore dell'automazione per salvare la regola
        self._automazione.aggiungiRegola(
            sensore, attuatore, condizione_min, condizione_max
        )
        #Scrive l'evento nei log dell'automazione
        self._log.registra(
            "automazione",
            f"Regola: {nome_sensore} → {attuatore.getNome()} "
            f"(min={condizione_min}, max={condizione_max})",
        )
        return (
            f"Regola impostata: {nome_sensore} → {attuatore.getNome()} | "
            f"min={condizione_min} max={condizione_max}"
        )


    def modificaRegola(
        self, attuatore_id: str, condizione_min=None, condizione_max=None
    ) -> str:
        #Aggiorna i range o le condizioni di attivazione di una regola esistente
        attuatore = self._repo.trovaPerId(attuatore_id)
        if not isinstance(attuatore, Attuatore):
            return f"Attuatore '{attuatore_id}' non trovato"
        try:
            self._automazione.modificaCondizioni(attuatore_id, condizione_min, condizione_max)
            self._log.registra("automazione", f"Regola modificata per attuatore {attuatore_id}")
            return f"Regola aggiornata per attuatore {attuatore_id}"
        except ValueError as e:
            return str(e)

    def eliminaRegola(self, attuatore_id: str) -> str:
        #Cancella una regola di automazione
        try:
            self._automazione.eliminaRegola(attuatore_id)
            self._log.registra("automazione", f"Regola eliminata per attuatore {attuatore_id}")
            return f"Regola eliminata per attuatore {attuatore_id}"
        except ValueError as e:
            return str(e)

    def eseguiAutomazione(self) -> list[str]:
        #Avvia il controllo in tempo reale di tutte le regole
        log = self._automazione.verificaCondizioni()
        for voce in log:
            #Salva l'azione nel registro dell'automazione
            self._log.registra("automazione", voce)
            if "ALLERTA" in voce:
                self._log.registra("allarmi", voce)

        #Salva lo stato dei dispositivi 
        self._repo.salva()
        return log

    def gestisciAllarme(self, anomalia: str, contatta_supporto: bool = False) -> str:
        id_allarme = "ALLARME_SYS"
        disp = self._repo.trovaPerId(id_allarme)
        
        if disp is None:
            return "Allarme non avviato: Attuatore d'allarme di sistema non trovato."
        
        # Forza l'accensione dell'attuatore d'allarme
        disp.setStato(True)
        
        # Attiva allerta interna del dispositivo
        messaggio = disp.segnala_allerta(anomalia)
        
        # Salva immediatamente l'evento nel registro critico degli allarmi
        self._log.registra("allarmi", messaggio)
        
        # Se previsto dal sistema, simula l'invio della segnalazione al supporto tecnico
        if contatta_supporto:
            self._log.registra("allarmi", "Supporto contattato")
            self._repo.salva()
            return f"{messaggio}. Supporto contattato."
            
        self._repo.salva() # Scrive la modifica dello stato nel file JSON
        return messaggio