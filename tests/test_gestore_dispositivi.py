# Test sul controller GestoreDispositivi (flusso e side effect su repository)
import unittest
import os
from Services import GestoreDispositivi, GestoreAutomazione
from Repos import DispositivoRepository, LogRepository, RegolaRepository


class TestGestoreDispositivi(unittest.TestCase):

    def setUp(self):
        # Arrange: file JSON fittizi e repository vuoti, isolati dai dati reali
        self.file_disp = "test_dispositivi.json"
        self.file_log = "test_log_disp.json"
        self.file_regole = "test_regole.json"
        self.disp_repo = DispositivoRepository(self.file_disp)
        self.log_repo = LogRepository(self.file_log)
        self.disp_repo._dispositivi = {}
        self.disp_repo._garantisci_sensori_fissi()
        self.log_repo._log = []
        self.regola_repo = RegolaRepository(self.file_regole, self.disp_repo)
        self.regola_repo._regole = []
        self.automazione = GestoreAutomazione(self.regola_repo)
        self.gestore = GestoreDispositivi(self.disp_repo, self.log_repo, self.automazione)

    def tearDown(self):
        # Pulizia: rimuove i file JSON creati durante i test
        for f in (self.file_disp, self.file_log, self.file_regole):
            if os.path.exists(f):
                os.remove(f)

    def test_sensori_fissi_presenti(self):
        # Verifica integrità: i tre sensori fissi sono sempre caricati
        sensori = self.disp_repo.sensori()
        self.assertEqual(len(sensori), 3)
        tipi = {s.getTipoSensore() for s in sensori}
        self.assertEqual(tipi, {"gas", "temperatura", "luminosita"})

    def test_aggiungi_attuatore(self):
        # Caso successo: attuatore aggiunto in repository
        risultato = self.gestore.aggiungiAttuatore(
            "A10", "LuceSala", 0.0, "Sala", "illuminazione"
        )
        self.assertIn("aggiunto", risultato.lower())
        self.assertEqual(len(self.disp_repo.attuatori()), 1)

    def test_aggiungi_attuatore_duplicato(self):
        # Caso errore: ID già presente blocca l'inserimento
        self.gestore.aggiungiAttuatore("A10", "LuceSala", 0.0, "Sala", "illuminazione")
        risultato = self.gestore.aggiungiAttuatore(
            "A10", "AltraLuce", 0.0, "Cucina", "comfort"
        )
        self.assertIn("già esistente", risultato)

    def test_regola_automazione(self):
        # Caso successo: regola collega sensore S01 ad attuatore A10
        self.gestore.aggiungiAttuatore("A10", "Allarme", 0.0, "Cucina", "sicurezza")
        risultato = self.gestore.impostaRegola("S01", "A10", True, None)
        self.assertIn("Regola impostata", risultato)
        regola = self.automazione.getRegolaPerAttuatore("A10")
        self.assertIsNotNone(regola)
        self.assertEqual(regola["sensore"].getId(), "S01")


if __name__ == "__main__":
    unittest.main()
