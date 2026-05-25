"""Interfaccia grafica Qt per Smart Home (non modifica la CLI esistente)."""

from __future__ import annotations

import sys
from typing import Callable, Optional

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import (
    QApplication,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QStackedWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from Models.dispositivo import Attuatore
from Repos import TemaRepository
from Services import (
    GestoreAccount,
    GestoreBackup,
    GestoreDispositivi,
    GestoreStatistiche,
    GestoreTemi,
)

RUOLI = {"P": "Proprietario", "O": "Ospite", "A": "Amministratore"}


# Helper per messaggi Qt
def _info(parent: QWidget, title: str, text: str) -> None:
    QMessageBox.information(parent, title, text)


def _warn(parent: QWidget, title: str, text: str) -> None:
    QMessageBox.warning(parent, title, text)


def _confirm(parent: QWidget, text: str) -> bool:
    return (
        QMessageBox.question(
            parent,
            "Conferma",
            text,
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        == QMessageBox.StandardButton.Yes
    )


def _result_dialog(parent: QWidget, title: str, text: str) -> None:
    dlg = QDialog(parent)
    dlg.setWindowTitle(title)
    layout = QVBoxLayout(dlg)
    view = QTextEdit()
    view.setReadOnly(True)
    view.setPlainText(text or "(nessun risultato)")
    layout.addWidget(view)
    close_btn = QPushButton("Chiudi")
    close_btn.clicked.connect(dlg.accept)
    layout.addWidget(close_btn)
    dlg.resize(520, 360)
    dlg.exec()


class SubMenuDialog(QDialog):
    """Dialog con pulsanti per sotto-menu (account, dispositivi, ecc.)."""

    def __init__(self, parent: QWidget, title: str, actions: list[tuple[str, Callable[[], None]]]):
        super().__init__(parent)
        self.setWindowTitle(title)
        layout = QVBoxLayout(self)
        for label, handler in actions:
            btn = QPushButton(label)
            btn.clicked.connect(lambda _checked=False, h=handler: h())
            layout.addWidget(btn)
        close_btn = QPushButton("Chiudi")
        close_btn.clicked.connect(self.reject)
        layout.addWidget(close_btn)


class SmartHomeGui:
    # Controller GUI: delega le operazioni ai servizi
    def __init__(
        self,
        gestore_account: GestoreAccount,
        gestore_dispositivi: GestoreDispositivi,
        gestore_backup: GestoreBackup,
        gestore_statistiche: GestoreStatistiche,
        gestore_temi: GestoreTemi,
        tema_repo: TemaRepository,
    ):
        self._account = gestore_account
        self._dispositivi = gestore_dispositivi
        self._backup = gestore_backup
        self._statistiche = gestore_statistiche
        self._temi = gestore_temi
        self._tema_repo = tema_repo
        self._utente = None
        self._window: Optional[SmartHomeWindow] = None

    def avvia(self) -> None:
        # Crea applicazione Qt e mostra la finestra principale
        app = QApplication.instance() or QApplication(sys.argv)
        self._window = SmartHomeWindow(self)
        self._applica_tema_attivo()
        self._window.show()
        app.exec()

    def _applica_tema_attivo(self) -> None:
        tema = self._tema_repo.getTemaAttivo()
        if tema and self._window:
            self._window.applica_tema(tema.applica())

    # --- Login ---

    def _login(self, id_u: str, pin_txt: str) -> bool:
        try:
            pin = int(pin_txt.strip())
        except ValueError:
            _warn(self._window, "Accesso", "PIN non valido.")
            return False
        ok, utente, messaggio = self._account.login(id_u.strip(), pin)
        if ok:
            self._utente = utente
            ruolo = RUOLI.get(utente.getTipo(), utente.getTipo())
            _info(self._window, "Accesso", f"{messaggio}\nRuolo: {ruolo}")
            return True
        _warn(self._window, "Accesso", messaggio)
        return False

    # --- Visualizzazione liste ---

    def _mostra_utenti(self) -> None:
        utenti = self._account.elencaAccount()
        if not utenti:
            _info(self._window, "Utenti", "Nessun utente in archivio.")
            return
        _result_dialog(self._window, "Utenti registrati", "\n".join(str(u) for u in utenti))

    def _mostra_dispositivi(self) -> None:
        dispositivi = self._dispositivi.elencaDispositivi()
        if not dispositivi:
            _info(self._window, "Dispositivi", "Nessun dispositivo in archivio.")
            return
        _result_dialog(
            self._window, "Dispositivi", "\n".join(str(d) for d in dispositivi)
        )

    # --- Account ---

    def _dialog_account(self) -> None:
        SubMenuDialog(
            self._window,
            "Gestione account",
            [
                ("Elenco utenti", self._mostra_utenti),
                ("Aggiungi account", self._aggiungi_account),
                ("Modifica account", self._modifica_account),
                ("Elimina account", self._elimina_account),
            ],
        ).exec()

    def _aggiungi_account(self) -> None:
        dlg = QDialog(self._window)
        dlg.setWindowTitle("Nuovo account")
        form = QFormLayout(dlg)
        id_e = QLineEdit()
        nome_e = QLineEdit()
        pin_e = QLineEdit()
        pin_e.setEchoMode(QLineEdit.EchoMode.Password)
        tipo_e = QComboBox()
        tipo_e.addItems(["P — Proprietario", "O — Ospite", "A — Admin"])
        azienda_e = QLineEdit()
        form.addRow("ID:", id_e)
        form.addRow("Nome (3-20 caratteri):", nome_e)
        form.addRow("PIN (5 cifre):", pin_e)
        form.addRow("Tipo:", tipo_e)
        form.addRow("Azienda (solo admin):", azienda_e)
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(dlg.accept)
        buttons.rejected.connect(dlg.reject)
        form.addRow(buttons)
        if dlg.exec() != QDialog.DialogCode.Accepted:
            return
        try:
            pin = int(pin_e.text().strip())
        except ValueError:
            _warn(self._window, "Account", "PIN non valido.")
            return
        tipo = tipo_e.currentText()[0]
        azienda = azienda_e.text().strip() if tipo == "A" else ""
        msg = self._account.aggiungiAccount(
            id_e.text().strip(), nome_e.text().strip(), pin, tipo, azienda
        )
        _info(self._window, "Account", msg)

    def _modifica_account(self) -> None:
        id_u, ok = self._ask_line("Modifica account", "ID account:")
        if not ok:
            return
        nome, ok = self._ask_line("Modifica account", "Nuovo nome:")
        if not ok:
            return
        if not _confirm(self._window, "Confermi le modifiche?"):
            _info(self._window, "Account", "Modifiche annullate.")
            return
        pin_txt, ok = self._ask_line(
            "Modifica account", "Nuovo PIN (lascia vuoto per non cambiare):", password=False
        )
        if not ok:
            return
        pin = None
        if pin_txt.strip():
            try:
                pin = int(pin_txt)
            except ValueError:
                _warn(self._window, "Account", "PIN non valido.")
                return
        msg = self._account.modificaAccount(id_u, nome, pin)
        _info(self._window, "Account", msg)

    def _elimina_account(self) -> None:
        id_u, ok = self._ask_line("Elimina account", "ID account:")
        if not ok:
            return
        if not _confirm(self._window, f"Eliminare l'account {id_u}?"):
            _info(self._window, "Account", "Eliminazione annullata.")
            return
        _info(self._window, "Account", self._account.eliminaAccount(id_u))

    # --- Dispositivi ---

    def _dialog_dispositivi(self) -> None:
        SubMenuDialog(
            self._window,
            "Gestione dispositivi",
            [
                ("Elenco dispositivi", self._mostra_dispositivi),
                ("Dettagli dispositivo", self._dettagli_dispositivo),
                ("Aggiungi attuatore", self._aggiungi_attuatore),
                ("Modifica dispositivo", self._modifica_dispositivo),
                ("Elimina dispositivo", self._elimina_dispositivo),
                ("Cambia stato attuatore", self._cambia_stato),
            ],
        ).exec()

    def _dettagli_dispositivo(self) -> None:
        id_d, ok = self._ask_line("Dettagli", "ID dispositivo:")
        if ok:
            _info(self._window, "Dettagli", self._dispositivi.recuperaDettagli(id_d))

    def _aggiungi_attuatore(self) -> None:
        dlg = QDialog(self._window)
        dlg.setWindowTitle("Nuovo attuatore")
        form = QFormLayout(dlg)
        id_e = QLineEdit()
        nome_e = QLineEdit()
        stanza_e = QLineEdit()
        tipo_e = QComboBox()
        tipo_e.addItems(list(Attuatore.TIPI_VALIDI))
        intensita_e = QLineEdit()
        intensita_e.setPlaceholderText("0 se non usata")
        stato_e = QComboBox()
        stato_e.addItems(["Spento", "Acceso"])
        form.addRow("ID:", id_e)
        form.addRow("Nome:", nome_e)
        form.addRow("Stanza:", stanza_e)
        form.addRow("Tipo attuatore:", tipo_e)
        form.addRow("Intensità:", intensita_e)
        form.addRow("Stato iniziale:", stato_e)
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(dlg.accept)
        buttons.rejected.connect(dlg.reject)
        form.addRow(buttons)
        if dlg.exec() != QDialog.DialogCode.Accepted:
            return
        try:
            intensita = float(intensita_e.text().strip() or "0")
        except ValueError:
            _warn(self._window, "Dispositivi", "Intensità non valida.")
            return
        stato = stato_e.currentIndex() == 1
        msg = self._dispositivi.aggiungiAttuatore(
            id_e.text().strip(),
            nome_e.text().strip(),
            intensita,
            stanza_e.text().strip(),
            tipo_e.currentText(),
            stato,
        )
        _info(self._window, "Dispositivi", msg)

    def _modifica_dispositivo(self) -> None:
        id_d, ok = self._ask_line("Modifica", "ID dispositivo:")
        if not ok:
            return
        nome, ok = self._ask_line("Modifica", "Nuovo nome (vuoto = non cambiare):")
        if not ok:
            return
        intensita, ok = self._ask_line("Modifica", "Nuova intensità:")
        if not ok:
            return
        nuovo_nome = nome if nome.strip() else None
        if not _confirm(self._window, f"Confermi modifica di {id_d}?"):
            _info(self._window, "Dispositivi", "Modifiche annullate.")
            return
        _info(
            self._window,
            "Dispositivi",
            self._dispositivi.modificaDispositivo(id_d, intensita, nuovo_nome),
        )

    def _elimina_dispositivo(self) -> None:
        id_d, ok = self._ask_line("Elimina", "ID dispositivo:")
        if not ok:
            return
        if not _confirm(self._window, f"Eliminare il dispositivo {id_d}?"):
            _info(self._window, "Dispositivi", "Eliminazione annullata.")
            return
        _info(self._window, "Dispositivi", self._dispositivi.eliminaDispositivo(id_d))

    def _cambia_stato(self) -> None:
        id_d, ok = self._ask_line("Stato", "ID attuatore:")
        if not ok:
            return
        dlg = QDialog(self._window)
        dlg.setWindowTitle("Nuovo stato")
        layout = QVBoxLayout(dlg)
        layout.addWidget(QLabel("Seleziona stato:"))
        acceso = QPushButton("Acceso (ON)")
        spento = QPushButton("Spento (OFF)")
        layout.addWidget(acceso)
        layout.addWidget(spento)

        def apply(stato: bool) -> None:
            dlg.accept()
            _info(self._window, "Stato", self._dispositivi.cambiaStato(id_d, stato))

        acceso.clicked.connect(lambda: apply(True))
        spento.clicked.connect(lambda: apply(False))
        dlg.exec()

    # --- Ricerca ---

    def _dialog_ricerca(self) -> None:
        SubMenuDialog(
            self._window,
            "Ricerca",
            [
                ("Cerca utente", self._cerca_utente),
                ("Cerca dispositivo", self._cerca_dispositivo),
            ],
        ).exec()

    def _cerca_utente(self) -> None:
        nome, ok = self._ask_line("Ricerca utente", "Nome da cercare:")
        if ok:
            _info(self._window, "Ricerca", self._account.ricercaUtente(nome.lower()))

    def _cerca_dispositivo(self) -> None:
        nome, ok = self._ask_line("Ricerca dispositivo", "Nome da cercare:")
        if ok:
            _info(self._window, "Ricerca", self._dispositivi.ricercaDispositivo(nome.lower()))

    # --- Automazione ---

    def _dialog_automazione(self) -> None:
        SubMenuDialog(
            self._window,
            "Regole automazione",
            [
                ("Nuova regola", self._nuova_regola),
                ("Modifica regola", self._modifica_regola),
                ("Elimina regola", self._elimina_regola),
            ],
        ).exec()

    def _nuova_regola(self) -> None:
        att_id, ok = self._ask_line("Nuova regola", "ID attuatore:")
        if not ok:
            return
        dlg = QDialog(self._window)
        dlg.setWindowTitle("Tipo condizione")
        layout = QVBoxLayout(dlg)
        layout.addWidget(QLabel("In base a cosa impostare la regola?"))
        opts = [
            ("Temperatura (S02)", "1"),
            ("Luminosità (S03)", "2"),
            ("Gas (S01)", "3"),
            ("Tempo (orario reale)", "4"),
        ]
        scelta = {"v": None}

        def pick(code: str) -> None:
            scelta["v"] = code
            dlg.accept()

        for label, code in opts:
            b = QPushButton(label)
            b.clicked.connect(lambda _c=False, cd=code: pick(cd))
            layout.addWidget(b)
        if dlg.exec() != QDialog.DialogCode.Accepted or scelta["v"] is None:
            return

        sen_id = None
        c_min = None
        c_max = None
        t = scelta["v"]
        if t == "1":
            sen_id = "S02"
            min_txt, ok1 = self._ask_line("Temperatura", "Soglia minima °C (vuoto = ignora):")
            max_txt, ok2 = self._ask_line("Temperatura", "Soglia massima °C (vuoto = ignora):")
            if not (ok1 and ok2):
                return
            c_min = float(min_txt) if min_txt.strip() else None
            c_max = float(max_txt) if max_txt.strip() else None
        elif t == "2":
            sen_id = "S03"
            cond, ok = self._ask_line("Luminosità", "g=giorno / n=notte:")
            if not ok:
                return
            c_min = cond.strip().lower() == "g"
            c_max = None
        elif t == "3":
            sen_id = "S01"
            cond, ok = self._ask_line("Gas", "p=perdita / n=nessuna:")
            if not ok:
                return
            c_min = cond.strip().lower() == "p"
            c_max = None
        elif t == "4":
            sen_id = "TEMPO"
            min_s, ok1 = self._ask_line("Tempo", "Ora inizio (0-23):")
            max_s, ok2 = self._ask_line("Tempo", "Ora fine (0-23):")
            if not (ok1 and ok2):
                return
            try:
                c_min = int(min_s)
                c_max = int(max_s)
            except ValueError:
                _warn(self._window, "Automazione", "Orario non valido.")
                return
        else:
            _warn(self._window, "Automazione", "Scelta non valida.")
            return
        _info(self._window, "Automazione", self._dispositivi.impostaRegola(sen_id, att_id, c_min, c_max))

    def _modifica_regola(self) -> None:
        att_id, ok = self._ask_line("Modifica regola", "ID attuatore:")
        if not ok:
            return
        regola = self._dispositivi.getRegolaPerAttuatore(att_id)
        if regola is None:
            _warn(self._window, "Automazione", "Nessuna regola per questo attuatore.")
            return
        sen = regola["sensore"]
        c_min = regola["condizione_min"]
        c_max = regola["condizione_max"]
        if sen == "TEMPO":
            min_s, ok1 = self._ask_line("Tempo", "Nuova ora inizio (0-23):")
            max_s, ok2 = self._ask_line("Tempo", "Nuova ora fine (0-23):")
            if not (ok1 and ok2):
                return
            try:
                c_min = int(min_s)
                c_max = int(max_s)
            except ValueError:
                _warn(self._window, "Automazione", "Orario non valido.")
                return
        else:
            tipo_sen = sen.getTipoSensore()
            if tipo_sen == "temperatura":
                min_txt, ok1 = self._ask_line("Temperatura", "Nuova soglia min (vuoto=skip):")
                max_txt, ok2 = self._ask_line("Temperatura", "Nuova soglia max (vuoto=skip):")
                if ok1 and min_txt.strip():
                    c_min = float(min_txt)
                if ok2 and max_txt.strip():
                    c_max = float(max_txt)
            elif tipo_sen == "luminosita":
                cond, ok = self._ask_line("Luminosità", "g=giorno / n=notte (vuoto=skip):")
                if ok and cond.strip():
                    c_min = cond.strip().lower() == "g"
                    c_max = None
            elif tipo_sen == "gas":
                cond, ok = self._ask_line("Gas", "p=perdita / n=nessuna (vuoto=skip):")
                if ok and cond.strip():
                    c_min = cond.strip().lower() == "p"
                    c_max = None
        _info(self._window, "Automazione", self._dispositivi.modificaRegola(att_id, c_min, c_max))

    def _elimina_regola(self) -> None:
        att_id, ok = self._ask_line("Elimina regola", "ID attuatore:")
        if ok:
            _info(self._window, "Automazione", self._dispositivi.eliminaRegola(att_id))

    def _esegui_automazione(self) -> None:
        log = self._dispositivi.eseguiAutomazione()
        if not log:
            _info(self._window, "Automazione", "Nessuna regola attiva o nessuna azione eseguita.")
            return
        _result_dialog(self._window, "Risultato automazione", "\n".join(log))

    # --- Allarme, statistiche, backup, temi ---

    def _dialog_allarme(self) -> None:
        anomalia, ok = self._ask_line("Allarme", "Descrizione anomalia:")
        if not ok:
            return
        dlg = QDialog(self._window)
        dlg.setWindowTitle("Allarme")
        layout = QVBoxLayout(dlg)
        layout.addWidget(QLabel("Azione:"))
        b1 = QPushButton("Contatta supporto")
        b2 = QPushButton("Disattiva manualmente")
        layout.addWidget(b1)
        layout.addWidget(b2)

        def go(supporto: bool) -> None:
            dlg.accept()
            _info(self._window, "Allarme", self._dispositivi.gestisciAllarme(anomalia, supporto))

        b1.clicked.connect(lambda: go(True))
        b2.clicked.connect(lambda: go(False))
        dlg.exec()

    def _dialog_statistiche(self) -> None:
        categorie = self._statistiche.elencaCategorie()
        dlg = QDialog(self._window)
        dlg.setWindowTitle("Statistiche log")
        layout = QVBoxLayout(dlg)
        layout.addWidget(QLabel("Categorie: " + ", ".join(categorie)))
        combo = QComboBox()
        combo.addItems(categorie)
        layout.addWidget(combo)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok)
        buttons.accepted.connect(dlg.accept)
        layout.addWidget(buttons)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            cat = combo.currentText()
            _result_dialog(self._window, f"Log — {cat}", self._statistiche.visualizzaDati(cat))

    def _dialog_backup(self) -> None:
        SubMenuDialog(
            self._window,
            "Backup",
            [
                ("Backup manuale", self._backup_manuale),
                (
                    "Info backup automatico",
                    lambda: _info(
                        self._window,
                        "Backup automatico",
                        f"Orario programmato: {GestoreBackup.ORARIO_FINE_GIORNATA}",
                    ),
                ),
            ],
        ).exec()

    def _backup_manuale(self) -> None:
        ok, msg = self._backup.effettuaBackup(True)
        stato = "eseguito" if ok else "non eseguibile"
        _info(self._window, "Backup", f"Backup {stato}: {msg}")

    def _dialog_temi(self) -> None:
        temi = self._temi.elencaTemi()
        if not temi:
            _info(self._window, "Temi", "Nessun tema disponibile.")
            return

        attivo = self._tema_repo.getTemaAttivo()
        dlg = QDialog(self._window)
        dlg.setWindowTitle("Temi interfaccia")
        layout = QVBoxLayout(dlg)
        layout.addWidget(QLabel("Seleziona un tema cliccando il pulsante corrispondente:"))

        def applica(tema) -> None:
            dlg.done(0)
            if not _confirm(
                self._window,
                f"Applicare il tema «{tema.getNome()}» all'interfaccia?",
            ):
                _info(self._window, "Temi", "Modifiche annullate.")
                return
            msg = self._temi.applicaTema(tema.getId())
            self._applica_tema_attivo()
            _info(self._window, "Temi", msg)

        for tema in sorted(temi, key=lambda t: t.getId()):
            etichetta = tema.getNome()
            if attivo and attivo.getId() == tema.getId():
                etichetta += " (attivo)"
            btn = QPushButton(etichetta)
            fg = tema.getColoreCaratteri()
            bg = tema.getColoreSfondo()
            btn.setStyleSheet(
                f"""
                QPushButton {{
                    background-color: {bg};
                    color: {fg};
                    border: 2px solid {fg};
                    padding: 16px;
                    font-size: 15px;
                    border-radius: 8px;
                    min-height: 44px;
                }}
                QPushButton:hover {{
                    border-width: 3px;
                }}
                """
            )
            btn.clicked.connect(lambda _checked=False, t=tema: applica(t))
            layout.addWidget(btn)

        chiudi = QPushButton("Chiudi")
        chiudi.clicked.connect(dlg.reject)
        layout.addWidget(chiudi)
        dlg.resize(420, 80 + len(temi) * 70)
        dlg.exec()

    def _ask_line(
        self, title: str, label: str, password: bool = False
    ) -> tuple[str, bool]:
        dlg = QDialog(self._window)
        dlg.setWindowTitle(title)
        form = QFormLayout(dlg)
        edit = QLineEdit()
        if password:
            edit.setEchoMode(QLineEdit.EchoMode.Password)
        form.addRow(label, edit)
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(dlg.accept)
        buttons.rejected.connect(dlg.reject)
        form.addRow(buttons)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            return edit.text(), True
        return "", False


class SmartHomeWindow(QMainWindow):
    # Finestra con splash, login e menu a pulsanti
    def __init__(self, gui: SmartHomeGui):
        super().__init__()
        self._gui = gui
        self.setWindowTitle("Smart Home")
        self.setMinimumSize(720, 520)

        self._stack = QStackedWidget()
        self.setCentralWidget(self._stack)

        self._loading = self._build_loading_page()
        self._login = self._build_login_page()
        self._menu_host = QWidget()
        self._menu_layout = QVBoxLayout(self._menu_host)

        self._stack.addWidget(self._loading)
        self._stack.addWidget(self._login)
        self._stack.addWidget(self._menu_host)

        self._stack.setCurrentWidget(self._loading)
        QTimer.singleShot(1800, self._go_login)

    def applica_tema(self, colori: dict) -> None:
        # Applica foglio di stile Qt in base ai colori del tema
        fg = colori.get("colore_caratteri", "#ffffff")
        bg = colori.get("colore_sfondo", "#1a1a2e")
        self.setStyleSheet(
            f"""
            QMainWindow, QWidget {{
                background-color: {bg};
                color: {fg};
            }}
            QLabel {{
                color: {fg};
            }}
            QLineEdit, QTextEdit, QComboBox {{
                background-color: {bg};
                color: {fg};
                border: 1px solid {fg};
                padding: 6px;
            }}
            QPushButton {{
                background-color: #3d5a80;
                color: #ffffff;
                border: none;
                padding: 12px 16px;
                font-size: 14px;
                border-radius: 6px;
                min-height: 28px;
            }}
            QPushButton:hover {{
                background-color: #4d6a90;
            }}
            QProgressBar {{
                border: 1px solid {fg};
                border-radius: 4px;
                text-align: center;
                color: {fg};
            }}
            QProgressBar::chunk {{
                background-color: #3d5a80;
            }}
            """
        )

    def _build_loading_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.addStretch()
        title = QLabel("Smart Home")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-size: 32px; font-weight: bold;")
        subtitle = QLabel("Caricamento in corso…")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._progress = QProgressBar()
        self._progress.setRange(0, 0)
        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addWidget(self._progress)
        layout.addStretch()
        return page

    def _build_login_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.addStretch()
        box = QGroupBox("Accesso")
        form = QFormLayout(box)
        self._id_input = QLineEdit()
        self._id_input.setPlaceholderText("es. A01")
        self._pin_input = QLineEdit()
        self._pin_input.setEchoMode(QLineEdit.EchoMode.Password)
        self._pin_input.setPlaceholderText("5 cifre")
        form.addRow("ID utente:", self._id_input)
        form.addRow("PIN:", self._pin_input)
        login_btn = QPushButton("Accedi")
        login_btn.clicked.connect(self._on_login)
        form.addRow(login_btn)
        layout.addWidget(box, alignment=Qt.AlignmentFlag.AlignCenter)
        layout.addStretch()
        return page

    def _go_login(self) -> None:
        self._stack.setCurrentWidget(self._login)
        self._id_input.setFocus()

    def _on_login(self) -> None:
        if self._gui._login(self._id_input.text(), self._pin_input.text()):
            self._build_main_menu()
            self._stack.setCurrentWidget(self._menu_host)

    def _build_main_menu(self) -> None:
        # Menu completo o ridotto in base al ruolo utente
        while self._menu_layout.count():
            item = self._menu_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        utente = self._gui._utente
        ruolo = RUOLI.get(utente.getTipo(), utente.getTipo())
        header = QLabel(f"Benvenuto, {utente.getNome()} — {ruolo}")
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header.setStyleSheet("font-size: 18px; font-weight: bold; margin-bottom: 8px;")
        self._menu_layout.addWidget(header)

        grid = QGridLayout()
        grid.setSpacing(10)
        ospite = self._gui._account.puoSoloVisualizzare(utente)

        if ospite:
            actions = [
                ("Elenco utenti", self._gui._mostra_utenti),
                ("Elenco dispositivi", self._gui._mostra_dispositivi),
            ]
        else:
            actions = [
                ("Gestione account", self._gui._dialog_account),
                ("Gestione dispositivi", self._gui._dialog_dispositivi),
                ("Ricerca", self._gui._dialog_ricerca),
                ("Regole automazione", self._gui._dialog_automazione),
                ("Esegui automazione", self._gui._esegui_automazione),
                ("Allarme manuale", self._gui._dialog_allarme),
                ("Statistiche log", self._gui._dialog_statistiche),
                ("Backup", self._gui._dialog_backup),
                ("Temi interfaccia", self._gui._dialog_temi),
            ]

        cols = 2
        for i, (label, handler) in enumerate(actions):
            btn = QPushButton(label)
            btn.clicked.connect(handler)
            grid.addWidget(btn, i // cols, i % cols)

        self._menu_layout.addLayout(grid)
        esci = QPushButton("Esci")
        esci.clicked.connect(self.close)
        self._menu_layout.addWidget(esci)
        self._menu_layout.addStretch()


# Punto di ingresso GUI usato da main_gui.py
def avvia_gui(
    gestore_account: GestoreAccount,
    gestore_dispositivi: GestoreDispositivi,
    gestore_backup: GestoreBackup,
    gestore_statistiche: GestoreStatistiche,
    gestore_temi: GestoreTemi,
    tema_repo: TemaRepository,
) -> None:
    SmartHomeGui(
        gestore_account,
        gestore_dispositivi,
        gestore_backup,
        gestore_statistiche,
        gestore_temi,
        tema_repo,
    ).avvia()
