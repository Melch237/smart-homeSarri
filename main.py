# Punto di ingresso CLI: inizializza dati, repository, servizi e avvia il form testuale
from config import (
    init_data_files,
    UTENTI_PATH,
    DISPOSITIVI_PATH,
    REGOLE_PATH,
    TEMI_PATH,
    LOG_PATH,
)
from Repos import UtenteRepository, DispositivoRepository, RegolaRepository, TemaRepository, LogRepository
from Services import (
    GestoreAccount,
    GestoreDispositivi,
    GestoreAutomazione,
    GestoreBackup,
    GestoreStatistiche,
    GestoreTemi,
)
from Views import FormSmartHome


if __name__ == "__main__":
    init_data_files()

    # Repository per persistenza su JSON
    ur = UtenteRepository(UTENTI_PATH)
    dr = DispositivoRepository(DISPOSITIVI_PATH)
    rr = RegolaRepository(REGOLE_PATH, dr)
    tr = TemaRepository(TEMI_PATH)
    lr = LogRepository(LOG_PATH)

    # Servizi di business logic
    automazione = GestoreAutomazione(rr)
    gestore_account = GestoreAccount(ur, lr)
    gestore_dispositivi = GestoreDispositivi(dr, lr, automazione)
    gestore_backup = GestoreBackup(ur, dr, lr)
    gestore_statistiche = GestoreStatistiche(lr)
    gestore_temi = GestoreTemi(tr, lr)

    form = FormSmartHome(
        gestore_account,
        gestore_dispositivi,
        gestore_backup,
        gestore_statistiche,
        gestore_temi,
    )
    form.avvia()
