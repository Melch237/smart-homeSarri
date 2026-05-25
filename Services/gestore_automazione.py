# Motore regole automazione: sensori, tempo e soglie
import datetime
from Models.dispositivo import Sensore, Attuatore
from Repos import RegolaRepository


class GestoreAutomazione:
    # Classe che coordina l'automazione della casa

    def __init__(self, regola_repo: RegolaRepository):
        # Riceve la repository delle regole per poterle salvare su file
        self._regola_repo = regola_repo

    def aggiungiRegola(
        self,
        sensore: Sensore,
        attuatore: Attuatore,
        condizione_min=None,
        condizione_max=None,
    ) -> None:
        # Modificato per accettare sia un oggetto Sensore vero sia la stringa "TEMPO"
        if sensore != "TEMPO" and not isinstance(sensore, Sensore):
            raise TypeError("aggiungiRegola richiede un oggetto Sensore o la stringa 'TEMPO'")
        if not isinstance(attuatore, Attuatore):
            raise TypeError("aggiungiRegola richiede un oggetto Attuatore")

        # Salva la regola includendo le soglie o la fascia oraria scelte dall'utente
        self._regola_repo.aggiungi({
            "sensore": sensore,
            "attuatore": attuatore,
            "condizione_min": condizione_min,  # minima per temp / scelta giorno-notte / ora inizio
            "condizione_max": condizione_max,  # massima per temp / ora fine
        })

    def modificaCondizioni(self, attuatore_id: str, min_val=None, max_val=None) -> None:
        # Modifica i parametri di una regola esistente cercando l'ID dell'attuatore
        regola = self._regola_repo.trovaPerAttuatore(attuatore_id)
        if regola is None:
            raise ValueError(f"Nessuna regola trovata per attuatore '{attuatore_id}'")
        regola["condizione_min"] = min_val
        regola["condizione_max"] = max_val
        self._regola_repo.aggiungi(regola)

    def eliminaRegola(self, attuatore_id: str) -> None:
        # Rimuove una regola dal sistema
        if not self._regola_repo.elimina(attuatore_id):
            raise ValueError(f"Nessuna regola trovata per attuatore '{attuatore_id}'")

    def getRegolaPerAttuatore(self, attuatore_id: str):
        # Cerca una specifica regola associata a un dispositivo di output
        return self._regola_repo.trovaPerAttuatore(attuatore_id)

    def verificaCondizioni(self) -> list[str]:
        # Questo è il metodo principale che "esegue l'automazione" in tempo reale
        log = []
        for regola in self._regola_repo.tutte():
            sensore = regola["sensore"]
            attuatore: Attuatore = regola["attuatore"]
            cond_min = regola["condizione_min"]
            cond_max = regola["condizione_max"]
            nome_att = attuatore.getNome()

            # CONTROLLO 1: Se la regola è basata sul TEMPO reale
            if sensore == "TEMPO":
                log += self._valuta_tempo(attuatore, nome_att, cond_min, cond_max)
            
            # CONTROLLO 2: Se la regola usa un sensore fisico (Gas, Luce, Temperatura)
            else:
                valore = sensore.rileva()
                tipo_sensore = sensore.getTipoSensore()

                if tipo_sensore == "temperatura":
                    log += self._valuta_temperatura(
                        attuatore, valore, nome_att, cond_min, cond_max
                    )
                elif tipo_sensore in ("luminosita", "gas"):
                    log += self._valuta_booleano(
                        attuatore, valore, nome_att, tipo_sensore, cond_min
                    )
        return log

    def _valuta_temperatura(
        self,
        attuatore: Attuatore,
        valore: float,
        nome: str,
        cond_min,
        cond_max,
    ) -> list[str]:
        # Logica riscritta: si attiva SOLO se la temperatura è COMPRESA nel range
        log = []
        tipo_att = attuatore.getTipoAttuatore()

        attivo = True
        # Se l'utente ha messo una soglia minima e la temperatura attuale è sotto, spegne
        if cond_min is not None and valore < cond_min:
            attivo = False
        # Se l'utente ha messo una soglia massima e la temperatura attuale è sopra, spegne
        if cond_max is not None and valore > cond_max:
            attivo = False

        # Se non è saltata nessuna delle condizioni sopra, significa che è COMPRESA
        if attivo:
            attuatore.attiva()
            msg = f"{nome}: attivato (temperatura {valore}°C compresa nelle soglie impostate)"
            # Se è un termostato o clima, aggiorna anche il suo target interno
            if tipo_att in ("termostato", "climatizzatore"):
                target = cond_max if cond_max is not None else cond_min
                attuatore.setValoreImpostato(float(target))
                msg += f", target impostato a {target}°C"
            log.append(msg)
        else:
            attuatore.disattiva()
            log.append(f"{nome}: disattivato (temperatura {valore}°C fuori dal range impostato)")

        return log

    def _valuta_tempo(self, attuatore: Attuatore, nome: str, ora_inizio, ora_fine) -> list[str]:
        # Nuovo metodo per verificare l'orario reale del computer
        log = []
        # datetime.datetime.now().hour estrae l'ora corrente (es: se sono le 19:45 estrae 19)
        ora_attuale = datetime.datetime.now().hour
        
        attivo = False
        if ora_inizio is not None and ora_fine is not None:
            # Caso normale (es: dalle 08:00 alle 16:00)
            if ora_inizio <= ora_fine:
                attivo = ora_inizio <= ora_attuale < ora_fine
            # Caso orario notturno a cavallo della mezzanotte (es: dalle 22:00 alle 06:00)
            else:
                attivo = ora_attuale >= ora_inizio or ora_attuale < ora_fine
        
        if attivo:
            attuatore.attiva()
            log.append(f"{nome}: attivato (orario reale {ora_attuale}:00 compreso nel periodo {ora_inizio}:00-{ora_fine}:00)")
        else:
            attuatore.disattiva()
            log.append(f"{nome}: disattivato (orario reale {ora_attuale}:00 fuori dal periodo {ora_inizio}:00-{ora_fine}:00)")
        return log

    def _valuta_booleano(
        self,
        attuatore: Attuatore,
        valore: bool,
        nome: str,
        tipo_sensore: str,
        cond,
    ) -> list[str]:
        # Gestisce i sensori SI/NO (Luce = Giorno/Notte, Gas = Perdita/Nessuna perdita)
        log = []
        if cond is None:
            return log

        # Traduce il valore booleano grezzo in testo leggibile nei log
        if tipo_sensore == "luminosita":
            desc_stato = "giorno (luce)" if valore else "notte (buio)"
        elif tipo_sensore == "gas":
            desc_stato = "PERDITA GAS!" if valore else "nessuna perdita gas"
        else:
            desc_stato = f"stato: {valore}"

        # Se la situazione reale coincide con la scelta impostata dall'utente, accende il dispositivo
        if valore == cond:
            attuatore.attiva()
            if tipo_sensore == "gas" and valore is True:
                allerta = attuatore.segnala_allerta("Perdita gas rilevata")
                log.append(f"{nome}: ALLERTA — {allerta} ({desc_stato})")
            else:
                log.append(f"{nome}: attivato ({desc_stato})")
        else:
            # Se la condizione non è più soddisfatta, lo spegne
            attuatore.disattiva()
            log.append(f"{nome}: disattivato ({desc_stato})")

        return log

    def getRegole(self) -> list[dict]:
        # Esporta le regole. Modificato per non rompersi quando legge la regola del tempo
        risultato = []
        for r in self._regola_repo.tutte():
            sensore = r["sensore"]
            if sensore == "TEMPO":
                risultato.append({
                    "sensore_id": "TEMPO",
                    "sensore_tipo": "tempo",
                    "attuatore_id": r["attuatore"].getId(),
                    "attuatore_tipo": r["attuatore"].getTipoAttuatore(),
                    "condizione_min": r["condizione_min"],
                    "condizione_max": r["condizione_max"],
                })
            else:
                risultato.append({
                    "sensore_id": sensore.getId(),
                    "sensore_tipo": sensore.getTipoSensore(),
                    "attuatore_id": r["attuatore"].getId(),
                    "attuatore_tipo": r["attuatore"].getTipoAttuatore(),
                    "condizione_min": r["condizione_min"],
                    "condizione_max": r["condizione_max"],
                })
        return risultato

    def __str__(self) -> str:
        # Mostra l'elenco testuale delle regole formattando correttamente la regola temporale
        regole = self._regola_repo.tutte()
        if not regole:
            return "Nessuna regola attiva."
        righe = []
        for r in regole:
            att = r["attuatore"]
            sen = r["sensore"]
            
            if sen == "TEMPO":
                cond_str = f"Orario compreso tra le {r['condizione_min']}:00 e le {r['condizione_max']}:00"
                righe.append(f"  [Tempo Real-time] → attuatore [{att.getId()} / {att.getTipoAttuatore()}] | {cond_str}")
            else:
                if sen.getTipoSensore() == "temperatura":
                    cond_str = f"SogliaMin={r['condizione_min']}°C | SogliaMax={r['condizione_max']}°C (Compresa)"
                else:
                    # Per luce e gas mostra la scelta impostata (True/False tradotto per l'utente)
                    if sen.getTipoSensore() == "luminosita":
                        scelta = "Giorno" if r['condizione_min'] else "Notte"
                    else:
                        scelta = "Presenza Gas" if r['condizione_min'] else "Assenza Gas"
                    cond_str = f"Attiva quando={scelta}"
                    
                righe.append(
                    f"  sensore [{sen.getId()} / {sen.getTipoSensore()}] → "
                    f"attuatore [{att.getId()} / {att.getTipoAttuatore()}] | {cond_str}"
                )
        return "Regole automazione:\n" + "\n".join(righe)