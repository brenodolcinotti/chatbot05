import requests
from typing import Any, Text, Dict, List
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher

API_KEY = "846837c56f2a41fbc8cdd92a"

class ActionConverterMoeda(Action):

    def name(self) -> Text:
        return "action_converter_moeda"

    @staticmethod
    def normalizar_moeda(moeda):
        mapa = {
            "real": "BRL",
            "reais": "BRL",
            "dolar": "USD",
            "dolares": "USD",
            "dólar": "USD",
            "euro": "EUR",
            "euros": "EUR"
        }
        return mapa.get(moeda.lower(), moeda.upper())

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:

        valor = tracker.get_slot("valor")
        moeda_origem = tracker.get_slot("moeda_origem")
        moeda_destino = tracker.get_slot("moeda_destino")

        if not valor:
            dispatcher.utter_message(text="Qual o valor que você deseja converter?")
            return []

        if not moeda_origem:
            dispatcher.utter_message(text="Qual a moeda de origem?")
            return []

        if not moeda_destino:
            dispatcher.utter_message(text="Qual a moeda de destino?")
            return []

        try:
            moeda_origem = self.normalizar_moeda(moeda_origem)
            moeda_destino = self.normalizar_moeda(moeda_destino)

            url = f"https://v6.exchangerate-api.com/v6/{API_KEY}/latest/{moeda_origem}"
            response = requests.get(url)
            data = response.json()

            if data["result"] != "success":
                dispatcher.utter_message(text="Erro ao consultar a API.")
                return []

            taxa = data["conversion_rates"][moeda_destino]
            resultado = float(valor) * taxa

            dispatcher.utter_message(
                text=f"{valor} {moeda_origem} = {resultado:.2f} {moeda_destino}"
            )

        except Exception as e:
            dispatcher.utter_message(text="Erro ao fazer a conversão.")
            print(e)

        return []