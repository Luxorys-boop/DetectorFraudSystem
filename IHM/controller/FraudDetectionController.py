import requests as req

class FraudDetectionController:

    def __init__(self, link = "http://localhost:5400"):
        self.link = link

    def generateAlerts(self, neoData, mongoData):
        try:
            return req.post(f"{self.link}/process_transaction", json={"neoData" : neoData, "mongoData" : mongoData}).json()
        except:
            cycles_account = []
            cycles_merchant = []
            mule_account = []
            mule_merchant = []
            for a in neoData:
                if a.get("cycles_account", None) != None:
                    cycles_account.append(a)
                elif a.get("cycles_merchant", None) != None:
                    cycles_merchant.append(a)
                elif a.get("mule_account", None) != None:
                    mule_account.append(a)
                elif a.get("mule_merchant", None) != None:
                    mule_merchant.append(a)
            alerts = []
            if cycles_account != []:
                alerts.append({"alertType" : "cycles_account", "is_fraud": True, "confidence": 0.0})
            if cycles_merchant != []:
                alerts.append({"alertType" : "cycles_merchant", "is_fraud": True, "confidence": 0.0})
            if mule_account != []:
                alerts.append({"alertType" : "mule_account", "is_fraud": True, "confidence": 0.0})
            if mule_merchant != []:
                alerts.append({"alertType" : "mule_merchant", "is_fraud": True, "confidence": 0.0})
            return alerts



    
if __name__ == "__main__":
    neoData = []
    mongoData = {}
