# Persistenza dispositivi: attuatori su JSON, sensori fissi da config
import json
from Models.dispositivo import crea_dispositivo, Sensore, Attuatore
from config import SENSORI_FISSI

class DispositivoRepository:
    # Gestisce caricamento, salvataggio e ricerca dispositivi
    def __init__(self, path: str = "dispositivi.json"):
        self._path = path #salva il percorso del file JSON che fa da database locale
        self._dispositivi: dict = {} #inizializza il dizionario
        self.carica() #Avvia il caricamento automatico dei dati, appena l'oggetto viene istanziato

    def carica(self) -> None:
        #Legge i dati dal file JSON
        try:
            #Apre il file in modalità lettura con codifica UTF-8
            with open(self._path, "r", encoding="utf-8") as f:
                dati = json.load(f)
        except FileNotFoundError:
            dati = []

        #Svuota il dizionario per ricaricare i dati da 0
        self._dispositivi = {}
        for d in dati:
            #Se nel JSON c'è un vecchio sensore, lo ignora
            if d.get("tipo") == "sensore":
                continue
            disp = crea_dispositivo(d)
            #Salva l'oggetto nel dizionario usando il suo ID come chiave
            self._dispositivi[disp.getId()] = disp

        #Inserisce i sensori 
        self._garantisci_sensori_fissi()
        #Inserisce allarme predefinito nel sistema
        self._garantisci_allarme_default()
        self.salva()

    def _garantisci_sensori_fissi(self) -> None:
        #sincronizza la memoria con i sensori
        for s in SENSORI_FISSI:
            #Caso 1: Il sensore fisso non è presente nel dizionario allora lo aggiunge 
            if s["id"] not in self._dispositivi:
                self._dispositivi[s["id"]] = Sensore.fromDict(s)
            #Caso 2: L'ID esiste ma l'oggetto associato non di tipo Sensore allora lo sovrasrive
            elif not isinstance(self._dispositivi[s["id"]], Sensore):
                self._dispositivi[s["id"]] = Sensore.fromDict(s)
            #Caso 3: L'oggetto è un Sensore, ma il suo sotto-tipo è diverso da quello in config allora lo aggiorna
            else:
                esistente = self._dispositivi[s["id"]]
                if esistente.getTipoSensore() != s["tipo_sensore"]:
                    self._dispositivi[s["id"]] = Sensore.fromDict(s)

    def _garantisci_allarme_default(self) -> None:
        id_allarme = "ALLARME_SYS"
        if id_allarme not in self._dispositivi:
            dati_allarme = {
                "id": id_allarme,
                "nome": "Sirena Allarme Sistema",
                "stato": False,
                "stanza": "Corridoio",
                "tipo_attuatore": "sicurezza", 
                "intensita": 0.0
            }
            self._dispositivi[id_allarme] = Attuatore.fromDict(dati_allarme)
    
    def salva(self) -> None:
        #Scrive lo stato attuale dei dispositivi in memoria sul file JSON
        dispositivi = []

        #Inserisce nella lista di salvataggio i sensori fissi
        for s in SENSORI_FISSI:
            sid = s["id"]
            if sid in self._dispositivi and isinstance(self._dispositivi[sid], Sensore):
                dispositivi.append(self._dispositivi[sid].toDict())

       #Inserisce nella lista di salvataggio i dispositivi che sono Attuatore         
        for disp in self._dispositivi.values():
            if isinstance(disp, Attuatore):
                dispositivi.append(disp.toDict())

        #Scrive la lista nel file JSON 
        with open(self._path, "w", encoding="utf-8") as f:
            json.dump(dispositivi, f, indent=2, ensure_ascii=False)

    def trovaPerId(self, dispositivi_id: str):
        #Cerca un dispositivo tramite il suO ID
        return self._dispositivi.get(dispositivi_id)

    def trovaPerNome(self, nome: str):
        #Cerca un dispositivo per nome
        nome_lower = nome.lower()
        for disp in self._dispositivi.values():
            if nome_lower in disp.getNome().lower():
                return disp
        return None

    def trovaSensorePerTipo(self, tipo_sensore: str):
        #scorre la lista dei sensori e restituisce il primo che corrisponde
        for disp in self.sensori():
            if disp.getTipoSensore() == tipo_sensore:
                return disp
        return None

    def aggiungi(self, dispositivo) -> None:
        #Aggiunge un nuovo dispositivo 
        if isinstance(dispositivo, Sensore):
            raise ValueError("I sensori sono fissi e non possono essere aggiunti")
        self._dispositivi[dispositivo.getId()] = dispositivo
        self.salva()

    def elimina(self, dispositivi_id: str) -> bool:
        #Rimuove un attuatore dal sistema 
        disp = self._dispositivi.get(dispositivi_id)
        if isinstance(disp, Sensore):
            return False
        if dispositivi_id not in self._dispositivi:
            return False
        del self._dispositivi[dispositivi_id]
        self.salva()
        return True

    def tutti(self) -> list:
        #Restituisce lista contenente tutti i dispositivi
        return list(self._dispositivi.values())

    def sensori(self) -> list:
        #Restituisce solo Sensori
        return [d for d in self._dispositivi.values() if isinstance(d, Sensore)]

    def attuatori(self) -> list:
        #Restituisce solo Attuatore
        return [d for d in self._dispositivi.values() if isinstance(d, Attuatore)]
