# Modello tema grafico (colori testo e sfondo)
class Tema:
    def __init__(self, id: str, nome: str, colore_caratteri: str, colore_sfondo: str):
        self._id = id
        self._nome = nome
        self._colore_caratteri = colore_caratteri
        self._colore_sfondo = colore_sfondo

    def getId(self) -> str:
        return self._id

    def getNome(self) -> str:
        return self._nome

    def getColoreCaratteri(self) -> str:
        return self._colore_caratteri

    def getColoreSfondo(self) -> str:
        return self._colore_sfondo

    def applica(self) -> dict:
        # Restituisce i colori da usare nell'interfaccia
        return {
            "colore_caratteri": self._colore_caratteri,
            "colore_sfondo": self._colore_sfondo,
        }

    def salva_modifica(self) -> dict:
        return self.applica()

    def toDict(self) -> dict:
        return {
            "id": self._id,
            "nome": self._nome,
            "colore_caratteri": self._colore_caratteri,
            "colore_sfondo": self._colore_sfondo,
        }

    @classmethod
    def fromDict(cls, d: dict) -> "Tema":
        # Ricostruisce un Tema da dizionario
        return cls(d["id"], d["nome"], d["colore_caratteri"], d["colore_sfondo"])

    def __str__(self) -> str:
        return f"{self._nome} (testo: {self._colore_caratteri}, sfondo: {self._colore_sfondo})"
