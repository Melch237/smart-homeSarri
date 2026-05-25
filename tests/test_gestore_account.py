# Test sul controller GestoreAccount (CRUD utenti e login)
import unittest
import os
from Services import GestoreAccount
from Repos import UtenteRepository, LogRepository


class TestGestoreAccount(unittest.TestCase):

    def setUp(self):
        # Arrange: repository su file temporanei, memoria resettata
        self.file_utenti = "test_utenti.json"
        self.file_log = "test_log.json"
        self.utente_repo = UtenteRepository(self.file_utenti)
        self.log_repo = LogRepository(self.file_log)
        self.utente_repo._utenti = {}
        self.log_repo._log = []
        self.gestore = GestoreAccount(self.utente_repo, self.log_repo)

    def tearDown(self):
        # Pulizia: elimina i file di test dal disco
        for f in (self.file_utenti, self.file_log):
            if os.path.exists(f):
                os.remove(f)

    def test_aggiungi_account_successo(self):
        # Caso successo: nuovo account salvato in repository
        risultato = self.gestore.aggiungiAccount("U01", "Mario", 12345, "P")
        self.assertIn("Account creato", risultato)
        self.assertEqual(len(self.utente_repo.tutti()), 1)

    def test_login_successo(self):
        # Caso successo: PIN corretto restituisce utente e messaggio
        self.gestore.aggiungiAccount("U01", "Mario", 12345, "P")
        ok, utente, msg = self.gestore.login("U01", 12345)
        self.assertTrue(ok)
        self.assertIsNotNone(utente)
        self.assertIn("Benvenuto", msg)

    def test_login_pin_errato(self):
        # Caso errore: PIN sbagliato, login rifiutato
        self.gestore.aggiungiAccount("U01", "Mario", 12345, "P")
        ok, utente, msg = self.gestore.login("U01", 99999)
        self.assertFalse(ok)
        self.assertIsNone(utente)

    def test_aggiungi_account_duplicato(self):
        # Caso errore: ID utente già registrato
        self.gestore.aggiungiAccount("U01", "Mario", 12345, "P")
        risultato = self.gestore.aggiungiAccount("U01", "Marco", 11111, "P")
        self.assertIn("già esistente", risultato)

    def test_modifica_account(self):
        # Caso successo: nome aggiornato in repository
        self.gestore.aggiungiAccount("U01", "Mario", 12345, "P")
        risultato = self.gestore.modificaAccount("U01", "Marco")
        self.assertIn("modificato", risultato)
        self.assertEqual(self.utente_repo.trovaPerId("U01").getNome(), "Marco")

    def test_elimina_account(self):
        # Caso successo: utente rimosso dalla repository
        self.gestore.aggiungiAccount("U01", "Mario", 12345, "P")
        risultato = self.gestore.eliminaAccount("U01")
        self.assertIn("eliminato", risultato)
        self.assertEqual(len(self.utente_repo.tutti()), 0)

    def test_ricerca_utente(self):
        # Caso successo: ricerca per nome trova l'utente
        self.gestore.aggiungiAccount("U01", "Mario", 12345, "P")
        risultato = self.gestore.ricercaUtente("Mario")
        self.assertIn("Mario", risultato)


if __name__ == "__main__":
    unittest.main()
