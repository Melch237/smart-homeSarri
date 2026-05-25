# Test unitari sull'entity Utente e sottoclassi
import unittest
from Models import Utente, Proprietario, Ospite


class TestUtente(unittest.TestCase):

    def setUp(self):
        # Arrange: proprietario di esempio per i test comuni
        self.utente = Proprietario("U01", "Mario", 12345)

    def test_id(self):
        # Verifica stato iniziale: id assegnato dal costruttore
        self.assertEqual(self.utente.getId(), "U01")

    def test_nome(self):
        # Verifica stato iniziale: nome assegnato dal costruttore
        self.assertEqual(self.utente.getNome(), "Mario")

    def test_tipo_proprietario(self):
        # Verifica tipo account: codice P per Proprietario
        self.assertEqual(self.utente.getTipo(), "P")

    def test_tipo_ospite(self):
        # Verifica tipo account: codice O per Ospite
        ospite = Ospite("U02", "Luca", 54321)
        self.assertEqual(ospite.getTipo(), "O")

    def test_nome_troppo_corto(self):
        # Verifica errore: nome con meno di 3 caratteri
        with self.assertRaises(ValueError):
            Utente("U03", "ab", 12345, "P")

    def test_pin_non_valido(self):
        # Verifica errore: PIN deve essere a 5 cifre
        with self.assertRaises(ValueError):
            Utente("U03", "Marco", 123, "P")

    def test_to_dict(self):
        # Verifica serializzazione utente verso dizionario JSON
        d = self.utente.toDict()
        self.assertEqual(d["id"], "U01")
        self.assertEqual(d["nome"], "Mario")
        self.assertEqual(d["pin"], 12345)

    def test_from_dict(self):
        # Verifica deserializzazione: ricostruisce Utente da dict
        d = {"id": "U02", "nome": "Luca", "pin": 54321, "tipo": "O"}
        utente = Utente.fromDict(d)
        self.assertEqual(utente.getNome(), "Luca")


if __name__ == "__main__":
    unittest.main()
