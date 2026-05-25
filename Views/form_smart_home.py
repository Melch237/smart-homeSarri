# Interfaccia a riga di comando per Smart Home
from Models.dispositivo import Sensore, Attuatore
from Services import (
    GestoreAccount,
    GestoreDispositivi,
    GestoreBackup,
    GestoreStatistiche,
    GestoreTemi,
)


class FormSmartHome:
    #Classe che gestisce l'interfaccia testuale della SmartHome
    def __init__(
        self,
        gestore_account: GestoreAccount,
        gestore_dispositivi: GestoreDispositivi,
        gestore_backup: GestoreBackup,
        gestore_statistiche: GestoreStatistiche,
        gestore_temi: GestoreTemi,
    ):
        #Prende i servizi per far funzionare il programmma
        self._account = gestore_account
        self._dispositivi = gestore_dispositivi
        self._backup = gestore_backup
        self._statistiche = gestore_statistiche
        self._temi = gestore_temi
        self._utente = None 


    #Punto di ingresso nell'applicazione
    def avvia(self) -> None:
        #Se il login fallisce, l'applicazione termina
        if not self._esegui_login():
            return
        #Controllo dei permessi 
        if self._account.puoSoloVisualizzare(self._utente):
            self._menu_ospite()
        else:
            self._menu_completo()

    def _esegui_login(self) -> bool:
        #Gestisce la procedura di autenticazione dell'utente
        print("\n=== Smart Home - Accesso ===")
        id_u = input("(In grande)ID utente: ").strip()
        pin_txt = input("PIN (5 cifre): ").strip()
        #Validazione dell'input
        try:
            pin = int(pin_txt)
        except ValueError:
            print("PIN non valido.")
            return False
        
        ok, utente, messaggio = self._account.login(id_u, pin)
        print(f"\n→ {messaggio}")
        if ok:
            self._utente = utente
            ruoli = {"P": "Proprietario", "O": "Ospite", "A": "Amministratore"}
            print(f"  Ruolo: {ruoli.get(utente.getTipo(), utente.getTipo())}")
        return ok

    def _menu_ospite(self) -> None:
        #Menu limitato per Ospiti
        while True:
            print("\n=== Smart Home (Ospite - sola visualizzazione) ===")
            print("1. Elenco utenti")
            print("2. Elenco dispositivi")
            print("0. Esci")
            scelta = input("Scelta: ").strip()

            if scelta == "1":
                self._mostra_utenti()
            elif scelta == "2":
                self._mostra_dispositivi()
            elif scelta == "0":
                print("Arrivederci.")
                break

    def _menu_completo(self) -> None:
        #Menu principale per Proprietario e Admin
        while True:
            print("\n=== Smart Home - Gestionale ===")
            print("1. Gestione account")
            print("2. Gestione dispositivi")
            print("3. Ricerca")
            print("4. Regole automazione")
            print("5. Esegui automazione")
            print("6. Allarme manuale")
            print("7. Statistiche log")
            print("8. Backup")
            print("9. Temi interfaccia")
            print("0. Esci")
            scelta = input("Scelta: ").strip()

            if scelta == "1":
                self._menu_account()
            elif scelta == "2":
                self._menu_dispositivi()
            elif scelta == "3":
                self._menu_ricerca()
            elif scelta == "4":
                self._menu_automazione()
            elif scelta == "5":
                self._esegui_automazione()
            elif scelta == "6":
                self._menu_allarme()
            elif scelta == "7":
                self._menu_statistiche()
            elif scelta == "8":
                self._menu_backup()
            elif scelta == "9":
                self._menu_temi()
            elif scelta == "0":
                print("Arrivederci.")
                break

    def _mostra_utenti(self) -> None:
        #Recupera e stampa la lista di tutti gli utenti
        utenti = self._account.elencaAccount()
        if not utenti:
            print("Nessun utente in archivio.")
            return
        print("\nUtenti registrati:")
        for u in utenti:
            print(" ", u)

    def _mostra_dispositivi(self) -> None:
        #Recupera e stampa la lista di tutti i dispositivi presenti
        dispositivi = self._dispositivi.elencaDispositivi()
        if not dispositivi:
            print("Nessun dispositivo in archivio.")
            return
        print("\nDispositivi:")
        for d in dispositivi:
            print(" ", d)

    def _menu_account(self) -> None:
        # Sottomenu CRUD account
        print("\n--- Account ---")
        print("1. Elenco  2. Aggiungi  3. Modifica  4. Elimina  0. Indietro")
        scelta = input("Scelta: ").strip()
        if scelta == "1":
            self._mostra_utenti()
        elif scelta == "2":
            id_u = input("ID: ").strip()
            nome = input("Nome (3-20 caratteri): ").strip()
            try:
                pin = int(input("PIN (5 cifre): ").strip())
            except ValueError:
                print("PIN non valido.")
                return
            tipo = input("Tipo (P=Proprietario, O=Ospite, A=Admin): ").strip().upper()
            azienda = input("Azienda (solo admin): ").strip() if tipo == "A" else ""
            print(self._account.aggiungiAccount(id_u, nome, pin, tipo, azienda))
        elif scelta == "3":
            id_u = input("ID account: ").strip()
            nome = input("Nuovo nome: ").strip()
            conferma = input("Confermi modifiche? (s/n): ").strip().lower()
            if conferma == "s":
                pin_txt = input("Nuovo PIN (invio per non cambiare): ").strip()
                pin = int(pin_txt) if pin_txt else None
                print(self._account.modificaAccount(id_u, nome, pin))
            else:
                print("Modifiche annullate.")
        elif scelta == "4":
            id_u = input("ID account: ").strip()
            conferma = input("Confermi eliminazione? (s/n): ").strip().lower()
            if conferma == "s":
                print(self._account.eliminaAccount(id_u))
            else:
                print("Eliminazione annullata.")

    def _menu_dispositivi(self) -> None:
        # Sottomenu gestione attuatori (sensori fissi)
        print("\n--- Dispositivi ---")
        print("Sensori fissi: S01=gas  S02=temperatura  S03=luminosita")
        print(
            "1. Elenco  2. Dettagli  3. Aggiungi attuatore  "
            "4. Modifica  5. Elimina  6. Cambia stato  0. Indietro"
        )
        scelta = input("Scelta: ").strip()

        if scelta == "1":
            self._mostra_dispositivi()

        elif scelta == "2":
            id_d = input("ID dispositivo: ").strip()
            print(self._dispositivi.recuperaDettagli(id_d))

        elif scelta == "3":
            id_d = input("ID attuatore: ").strip()
            nome = input("Nome: ").strip()
            stanza = input("Stanza: ").strip()
            print("Tipi attuatore: sicurezza | clima | illuminazione | automazione | comfort")
            tipo = input("Tipo attuatore: ").strip().lower()
            if tipo not in {"sicurezza", "clima", "illuminazione", "automazione", "comfort"}:
                print("Tipo attuatore non valido.")
                return

            intensita = input("Inserisci il valore dell'intensità se il dispositivo non è booleano: ")
            stato = input("s=Accesso n=Spento? (s/n): ").strip().lower() == "s"
            print(self._dispositivi.aggiungiAttuatore(id_d, nome, intensita, stanza, tipo, stato))

        elif scelta == "4":
            id_d = input("ID: ").strip()
            nome_txt = input("Nuovo nome (invio=non cambiare): ").strip()
            nuovo_nome = nome_txt if nome_txt != "" else None        
            intensita = input("Inserisci la nuova intensità se il dispositivo non è booleano: ")
            print(f"\nRiepilogo: ID={id_d}, nome={nuovo_nome!r}, intensità={intensita}")
            if input("Confermi? (s/n): ").strip().lower() == "s":
                print(self._dispositivi.modificaDispositivo(id_d, intensita, nuovo_nome))
            else:
                print("Modifiche annullate.")

        elif scelta == "5":
            id_d = input("ID: ").strip()
            if input("Confermi eliminazione? (s/n): ").strip().lower() == "s":
                print(self._dispositivi.eliminaDispositivo(id_d))
            else:
                print("Eliminazione annullata.")

        elif scelta == "6":                                      
            id_d = input("ID attuatore: ").strip()
            stato_txt = input("s=Accesso n=Spento? (s/n): ").strip().lower()
            if stato_txt not in ("s", "n"):
                print("Input non valido. Inserisci 's' o 'n'.")
                return
            nuovo_stato = stato_txt == "s"
            print(self._dispositivi.cambiaStato(id_d, nuovo_stato))

        elif scelta != "0":
            print("Scelta non valida.")

    def _menu_ricerca(self) -> None:
        # Ricerca utente o dispositivo per nome
        print("\n--- Ricerca ---")
        print("1. Utente  2. Dispositivo  0. Indietro")
        scelta = input("Scelta: ").strip()
        nome = input("Nome da cercare: ").strip().lower()
        if scelta == "1":
            print(self._account.ricercaUtente(nome))
        elif scelta == "2":
            print(self._dispositivi.ricercaDispositivo(nome))

    def _menu_automazione(self) -> None:
        # Creazione e modifica regole sensore-attuatore o tempo
        print("\n--- Automazione ---")
        print("1. Nuova regola  2. Modifica regola  3. Elimina regola  0. Indietro")
        scelta = input("Scelta: ").strip()
        if scelta == "0":
            return

        att_id = input("ID attuatore: ").strip()

        if scelta == "1":
            print("\nIn base a cosa vuoi impostare la regola?")
            print("1. Temperatura (Sensore S02)")
            print("2. Luminosità (Sensore S03)")
            print("3. Gas (Sensore S01)")
            print("4. Tempo (Orario reale)")
            tipo_scelta = input("Scelta (1-4): ").strip()

            sen_id = None
            c_min = None
            c_max = None

            if tipo_scelta == "1":
                sen_id = "S02"
                min_txt = input("Soglia minima °C (invio per ignorare): ").strip()
                max_txt = input("Soglia massima °C (invio per ignorare): ").strip()
                c_min = float(min_txt) if min_txt else None
                c_max = float(max_txt) if max_txt else None
            elif tipo_scelta == "2":
                sen_id = "S03"
                cond = input("Attivare quando è Giorno o Notte? (g=giorno / n=notte): ").strip().lower()
                c_min = True if cond == "g" else False
                c_max = None
            elif tipo_scelta == "3":
                sen_id = "S01"
                cond = input("Attivare quando c'è perdita di gas o nessuna perdita? (p=perdita / n=nessuna): ").strip().lower()
                c_min = True if cond == "p" else False
                c_max = None
            elif tipo_scelta == "4":
                sen_id = "TEMPO"
                try:
                    c_min = int(input("Ora inizio (0-23): ").strip())
                    c_max = int(input("Ora fine (0-23): ").strip())
                except ValueError:
                    print("Orario non valido.")
                    return
            else:
                print("Scelta non valida.")
                return

            print(self._dispositivi.impostaRegola(sen_id, att_id, c_min, c_max))

        elif scelta == "2":
            regola = self._dispositivi.getRegolaPerAttuatore(att_id)
            if regola is None:
                print("Nessuna regola trovata per questo attuatore.")
                return
            sen = regola["sensore"]
            if sen == "TEMPO":
                try:
                    c_min = int(input("Nuova ora inizio (0-23): ").strip())
                    c_max = int(input("Nuova ora fine (0-23): ").strip())
                except ValueError:
                    print("Orario non valido.")
                    return
            else:
                tipo_sen = sen.getTipoSensore()
                if tipo_sen == "temperatura":
                    min_txt = input("Nuova soglia minima °C (invio=skip): ").strip()
                    max_txt = input("Nuova soglia massima °C (invio=skip): ").strip()
                    c_min = float(min_txt) if min_txt else regola["condizione_min"]
                    c_max = float(max_txt) if max_txt else regola["condizione_max"]
                elif tipo_sen == "luminosita":
                    cond = input("Nuova condizione (g=giorno / n=notte, invio=skip): ").strip().lower()
                    c_min = True if cond == "g" else (False if cond == "n" else regola["condizione_min"])
                    c_max = None
                elif tipo_sen == "gas":
                    cond = input("Nuova condizione (p=perdita / n=nessuna, invio=skip): ").strip().lower()
                    c_min = True if cond == "p" else (False if cond == "n" else regola["condizione_min"])
                    c_max = None
            print(self._dispositivi.modificaRegola(att_id, c_min, c_max))

        elif scelta == "3":
            print(self._dispositivi.eliminaRegola(att_id))
    
    def _esegui_automazione(self) -> None:
        # Valuta tutte le regole e mostra il risultato
        log = self._dispositivi.eseguiAutomazione()
        if not log:
            print("Nessuna regola attiva o nessuna azione eseguita.")
            return
        print("\nRisultato automazione:")
        for voce in log:
            print(" ", voce)

    def _menu_allarme(self) -> None:
        # Attiva sirena di sistema e opzionalmente contatta supporto
        anomalia = input("Descrizione anomalia: ").strip()
        print("1. Contatta supporto  2. Disattiva manualmente")
        scelta = input("Scelta: ").strip()
        supporto = scelta == "1"
        print(self._dispositivi.gestisciAllarme(anomalia, supporto))

    def _menu_statistiche(self) -> None:
        # Visualizza log filtrati per categoria
        categorie = self._statistiche.elencaCategorie()
        print("\nCategorie:", ", ".join(categorie))
        cat = input("Scegli categoria: ").strip()
        print(self._statistiche.visualizzaDati(cat))

    def _menu_backup(self) -> None:
        # Backup manuale o informativo su quello automatico
        print("\n--- Backup ---")
        print("1. Backup manuale  2. Backup automatico (orario)  0. Indietro")
        scelta = input("Scelta: ").strip()
        if scelta == "1":
            ok, msg = self._backup.effettuaBackup(True)
            print(f"Backup {'eseguito' if ok else 'non eseguibile'}: {msg}")
        elif scelta == "2":
            print("Orario: 23:59")

    def _menu_temi(self) -> None:
        # Selezione e applicazione tema interfaccia
        temi = self._temi.elencaTemi()
        if not temi:
            print("Nessun tema disponibile.")
            return
        for t in temi:
            print(" ", t)
        id_t = input("ID tema da applicare: ").strip()
        conferma = input("Confermi modifica interfaccia? (s/n): ").strip().lower()
        if conferma == "s":
            print(self._temi.applicaTema(id_t))
        else:
            print("Modifiche annullate.")