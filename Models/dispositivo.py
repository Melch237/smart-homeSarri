# Gerarchia dispositivi: base, Sensore (lettura) e Attuatore (azione)
import random  # Valori simulati per le rilevazioni

# Classe base con id, nome, stato e stanza
class Dispositivo:
    def __init__(self, id: str, nome: str, stato: bool, stanza: str):
        self._id = id
        self._nome = nome
        self._stato = stato 
        self._stanza = stanza

#GET: resitituiscono il valore degli attributi privati
    def getId(self) -> str:
        return self._id
    def getNome(self) -> str:
        return self._nome
    def getStato(self) -> bool:
        return self._stato
    def getStanza(self) -> str:
        return self._stanza

#SET: modificano gli attributi con eventuali controlli 
    def setNome(self, nome: str) -> None:
        self._nome = nome 
    def setStato(self, stato: bool) -> None:
        if not isinstance(stato, bool):
            raise TypeError("Lo stato deve essere bool")
        self._stato = stato

#Restituisce una stringa di allarme 
#con nome dispositivo e la descrizione dell'anomalia
    def segnala_allerta(self, anomalia: str) -> str:
        return f"Allarme da {self._nome}: {anomalia}"

#Converte l'oggetto in dizionario per salvare su file JSON
    def toDict(self) -> dict:
        return {
            "id": self._id,
            "nome": self._nome,
            "stato": self._stato,
            "stanza": self._stanza,
        }

#Cambia lo stato del dispositivo
    def __str__(self) -> str: 
        stato = "ON" if self._stato else "OFF"
        return f"[{self._id}] {self._nome} [{self._stanza}] [{self.__class__.__name__}] — {stato}"

#Sensore: Legge dati dall'ambiente e non può essere spento
class Sensore(Dispositivo): #Eredità da dispositivo
    TIPI_VALIDI = ("temperatura", "luminosita", "gas")

    def __init__(self, id: str, nome: str, stanza: str, tipo_sensore: str):
        if tipo_sensore not in self.TIPI_VALIDI:
            raise ValueError(f"tipo_sensore deve essere uno tra: {self.TIPI_VALIDI}")
        super().__init__(id, nome, True, stanza) #Costringe il sensore ad essere sempre attivo
        self._tipo_sensore = tipo_sensore
        self._ultimo_valore = None #Inizialmente non ha ancora misurato nulla


#Restituisce il tipo del sensore ed il suo valore
    def getTipoSensore(self) -> str:
        return self._tipo_sensore
    def getUltimoValore(self):
        return self._ultimo_valore


    def rileva(self):
        # Simula una lettura (valore fisso dopo la prima rilevazione)
        if self._ultimo_valore is None:
            if self._tipo_sensore == "temperatura":
                self._ultimo_valore = round(random.uniform(-10.0, 40.0), 1)
            elif self._tipo_sensore == "luminosita":
                self._ultimo_valore = random.choice([True, False])
        return self._ultimo_valore

    def setStato(self, stato: bool) -> None:
        # I sensori restano sempre attivi
        pass

    def toDict(self) -> dict:
        d = super().toDict() #parte dal dizionario del padre 
        d["tipo"] = "sensore" #aggiunge il tag tipo per identificarlo dopo
        d["tipo_sensore"] = self._tipo_sensore
        return d

    @classmethod 
    #ricostruisce un oggetto Senspre da un dizionario
    def fromDict(cls, d: dict) -> "Sensore":
        return cls(
            id=d["id"],
            nome=d["nome"],
            stanza=d.get("stanza", ""), #d.get resituisce il valore o il default se la chiave manca
            tipo_sensore=d.get("tipo_sensore", ""),
        )

    def __str__(self) -> str:
        self.rileva()
        #se non è stat rilvato nulla, mostra "-" al posto del valore
        valore_str = str(self._ultimo_valore) if self._ultimo_valore is not None else "—"
        return (
            f"[{self._id}] {self._nome} [{self._stanza}] "
            f"[Sensore/{self._tipo_sensore}] ultimo valore: {valore_str}"
        )

#Attuatori: Ci sono i tipi validi 
class Attuatore(Dispositivo):
    TIPI_VALIDI = ("sicurezza", "clima", "illuminazione", "automazione", "comfort")

    def __init__(self, id: str, nome: str, stato: bool, intensita: float,
        stanza: str, tipo_attuatore: str, valore_impostato: float = None,):
        if tipo_attuatore not in self.TIPI_VALIDI:
            raise ValueError(f"tipo_attuatore deve essere uno tra: {self.TIPI_VALIDI}") 
        super().__init__(id, nome, stato, stanza)
        self._tipo_attuatore = tipo_attuatore
        self._valore_impostato = valore_impostato
        self._intensita = intensita 

    def getValoreImpostato(self):
        return self._valore_impostato
    def getTipoAttuatore(self) -> str:
        return self._tipo_attuatore
    def getIntensita(self):
        return self._intensita

    def setValoreImpostato(self, valore: float) -> None:
        #solo termostato e climatizzatore hanno un target di temperatura
        if self._tipo_attuatore not in ("termostato", "climatizzatore"):
            raise TypeError("setValoreImpostato è disponibile solo per termostato e climatizzatore")
        self._valore_impostato = valore
    def setIntensita(self, intensita: float) -> None:
        self._intensita = intensita

    def attiva(self) -> None:
        self._stato = True  #AttivtaAttuatore


    def disattiva(self) -> None: 
        self._stato = False  #AttivaSensore

    def toDict(self) -> dict:
        d = super().toDict()  
        d["tipo"] = "attuatore" #Tag per distinguerlo dal sensore
        d["tipo_attuatore"] = self._tipo_attuatore
        d["valore_impostato"] = self._valore_impostato
        return d

    @classmethod
    def fromDict(cls, d: dict) -> "Attuatore":
        # ricostruisce un Attuatore da dizionario
        return cls(
            id=d["id"],
            nome=d["nome"],
            stato=d.get("stato", False),
            stanza=d.get("stanza", ""),
            tipo_attuatore=d.get("tipo_attuatore", "illuminazione"),
            valore_impostato=d.get("valore_impostato"),
            intensita=d.get("intensita", 0.0), 
        )

    def __str__(self) -> str:
        stato = "ON" if self._stato else "OFF"
        extra = ""
        if self._valore_impostato is not None: #se ha un target impostato, lo aggiunge
            extra = f" | target: {self._valore_impostato}"
        return (
            f"[{self._id}] {self._nome} [{self._stanza}] "
            f"[Attuatore/{self._tipo_attuatore}] — {stato}{extra} "
            f"Valore: {self._intensita} "
        )

#Crea oggetto giusto in base al dizionario
def crea_dispositivo(d: dict) -> Dispositivo:
    #Legge il campo tipo se è assente allora si da attuatore
    tipo = d.get("tipo", "attuatore")
    if tipo == "sensore":
        return Sensore.fromDict(d) #delega la costruzione al classmethod del sensore
    return Attuatore.fromDict(d) #qualsiasi altro valore costruisce un Attuatore