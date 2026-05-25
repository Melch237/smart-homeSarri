# Percorsi dei file JSON e dati iniziali del sistema
import json
import os

# Directory base del progetto e cartelle dati
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
BACKUP_DIR = os.path.join(DATA_DIR, "backups")

UTENTI_PATH = os.path.join(DATA_DIR, "utenti.json")
DISPOSITIVI_PATH = os.path.join(DATA_DIR, "dispositivi.json")
REGOLE_PATH = os.path.join(DATA_DIR, "regole.json")
TEMI_PATH = os.path.join(DATA_DIR, "temi.json")
LOG_PATH = os.path.join(DATA_DIR, "log.json")

# I tre sensori fissi del sistema (sempre presenti)
SENSORI_FISSI = [
    {
        "id": "S01",
        "nome": "SensoreGas",
        "stato": True,
        "stanza": "Cucina",
        "tipo": "sensore",
        "tipo_sensore": "gas",
    },
    {
        "id": "S02",
        "nome": "SensoreTemp",
        "stato": True,
        "stanza": "Soggiorno",
        "tipo": "sensore",
        "tipo_sensore": "temperatura",
    },
    {
        "id": "S03",
        "nome": "SensoreLuce",
        "stato": True,
        "stanza": "Terrazza",
        "tipo": "sensore",
        "tipo_sensore": "luminosita",
    },
]

def init_data_files() -> None:
    # Crea le cartelle e i file JSON con i valori predefiniti se mancanti
    os.makedirs(DATA_DIR, exist_ok=True)
    os.makedirs(BACKUP_DIR, exist_ok=True)
    defaults = {
        "utenti.json": [
            {
                "id": "A01",
                "nome": "Admin",
                "pin": 99999,
                "azienda": "SmartHome Srl",
                "tipo": "A",
                "data_creazione": "2025-01-01",
                "ultimo_accesso": "2025-05-01",
            },
        ],
        "dispositivi.json": [
            {
                "id": "A01",
                "nome": "LuceSala",
                "stato": False,
                "stanza": "Sala",
                "tipo": "attuatore",
                "tipo_attuatore": "luci",
                "valore_impostato": None,
            },
            {
                "id": "A02",
                "nome": "FinestreCucina",
                "stato": False,
                "stanza": "Cucina",
                "tipo": "attuatore",
                "tipo_attuatore": "finestre",
                "valore_impostato": None,
            },
                        {
                "id": "A03",
                "nome": "ClimatizzatoreCucina",
                "stato": False,
                "stanza": "Cucina",
                "tipo": "attuatore",
                "tipo_attuatore": "Climatizzatore",
                "valore_impostato": None,
            },
        ],
        "regole.json": [
            {
                "sensore_id": "S01",
                "attuatore_id": "A02",
                "condizione_min": True,
                "condizione_max": None,
            }
        ],
        "temi.json": {
            "tema_attivo": "T01",
            "temi": [
                {
                    "id": "T01",
                    "nome": "Chiaro",
                    "colore_caratteri": "#000000",
                    "colore_sfondo": "#FFFFFF",
                },
                {
                    "id": "T02",
                    "nome": "Scuro",
                    "colore_caratteri": "#FFFFFF",
                    "colore_sfondo": "#1a1a2e",
                },
            ],
        },
        "log.json": [{"categoria": "accessi", "messaggio": "Sistema avviato"}],
    }
    
    for nome, contenuto in defaults.items():
        path = os.path.join(DATA_DIR, nome)
        if not os.path.exists(path):
            with open(path, "w", encoding="utf-8") as f:
                json.dump(contenuto, f, indent=2)
