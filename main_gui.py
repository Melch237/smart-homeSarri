"""Avvio interfaccia grafica Qt (la CLI resta in main.py)."""

from config import (
    init_data_files,
    UTENTI_PATH,
    DISPOSITIVI_PATH,
    REGOLE_PATH,
    TEMI_PATH,
    LOG_PATH,
)
from Repos import (
    UtenteRepository,
    DispositivoRepository,
    RegolaRepository,
    TemaRepository,
    LogRepository,
)
from Services import (
    GestoreAccount,
    GestoreDispositivi,
    GestoreAutomazione,
    GestoreBackup,
    GestoreStatistiche,
    GestoreTemi,
)
from Views.gui_smart_home import avvia_gui


if __name__ == "__main__":
    init_data_files()

    # Stessa composizione di main.py, ma avvia l'interfaccia Qt
    ur = UtenteRepository(UTENTI_PATH)
    dr = DispositivoRepository(DISPOSITIVI_PATH)
    rr = RegolaRepository(REGOLE_PATH, dr)
    tr = TemaRepository(TEMI_PATH)
    lr = LogRepository(LOG_PATH)

    automazione = GestoreAutomazione(rr)
    gestore_account = GestoreAccount(ur, lr)
    gestore_dispositivi = GestoreDispositivi(dr, lr, automazione)
    gestore_backup = GestoreBackup(ur, dr, lr)
    gestore_statistiche = GestoreStatistiche(lr)
    gestore_temi = GestoreTemi(tr, lr)

    avvia_gui(
        gestore_account,
        gestore_dispositivi,
        gestore_backup,
        gestore_statistiche,
        gestore_temi,
        tr,
    )
