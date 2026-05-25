# Test unitari sulle entity Sensore e Attuatore
import unittest
from Models.dispositivo import Sensore, Attuatore


class TestDispositivo(unittest.TestCase):

    def setUp(self):
        # Arrange: oggetti puliti ricreati prima di ogni test
        self.sensore = Sensore("S01", "SensoreGas", "Cucina", "gas")
        self.attuatore = Attuatore(
            "A01", "LuceSala", False, 0.0, "Sala", "illuminazione"
        )

    def test_nome_sensore(self):
        # Verifica stato iniziale: nome assegnato dal costruttore
        self.assertEqual(self.sensore.getNome(), "SensoreGas")

    def test_tipo_sensore(self):
        # Verifica stato iniziale: tipo sensore corretto
        self.assertEqual(self.sensore.getTipoSensore(), "gas")

    def test_attuatore_stato(self):
        # Verifica mutazione: attiva() imposta stato ON
        self.attuatore.attiva()
        self.assertTrue(self.attuatore.getStato())

    def test_tipo_attuatore_invalido(self):
        # Verifica errore: tipo non in TIPI_VALIDI solleva ValueError
        with self.assertRaises(ValueError):
            Attuatore("A02", "Luce", False, 0.0, "Sala", "luci")

    def test_tipo_sensore_invalido(self):
        # Verifica errore: tipo sensore non ammesso
        with self.assertRaises(ValueError):
            Sensore("S99", "Sensore", "Cucina", "umidita")

    def test_set_stato_tipo_errato(self):
        # Verifica errore: setStato accetta solo bool
        with self.assertRaises(TypeError):
            self.attuatore.setStato("on")

    def test_to_dict_sensore(self):
        # Verifica serializzazione sensore verso dizionario JSON
        d = self.sensore.toDict()
        self.assertEqual(d["id"], "S01")
        self.assertEqual(d["tipo"], "sensore")
        self.assertEqual(d["tipo_sensore"], "gas")

    def test_to_dict_attuatore(self):
        # Verifica serializzazione attuatore verso dizionario JSON
        d = self.attuatore.toDict()
        self.assertEqual(d["id"], "A01")
        self.assertEqual(d["tipo"], "attuatore")
        self.assertEqual(d["tipo_attuatore"], "illuminazione")

    def test_from_dict_attuatore(self):
        # Verifica deserializzazione: ricostruisce Attuatore da dict
        d = {
            "id": "A02",
            "nome": "Sirena",
            "stato": True,
            "stanza": "Ingresso",
            "tipo_attuatore": "sicurezza",
            "intensita": 1.5,
        }
        attuatore = Attuatore.fromDict(d)
        self.assertEqual(attuatore.getId(), "A02")
        self.assertTrue(attuatore.getStato())
        self.assertEqual(attuatore.getTipoAttuatore(), "sicurezza")

    def test_allerta_gas(self):
        # Verifica segnala_allerta: messaggio contiene prefisso Allarme
        self.sensore.rileva()
        allerta = self.attuatore.segnala_allerta("Perdita gas")
        self.assertIn("Allarme", allerta)


if __name__ == "__main__":
    unittest.main()
