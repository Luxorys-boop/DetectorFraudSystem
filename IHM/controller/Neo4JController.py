import requests as req

class Neo4JController:
    link : str 

    NBMuleLimit = 3
    NBCyclesLimit = 6


    def __init__(self, link = "http://localhost:5300"):
        self.link = link
    
    def addTransactionNeo4J(self,
                            idSrcMerchant,
                            idSrcAccount,
                            idSrcCard,
                            idDestMerchant,
                            idDestAccount):
        
        result = req.post(self.link+"/addTransaction",params={
            "idSrcMerchant" : idSrcMerchant,
            "idSrcAccount" : idSrcAccount,
            "idSrcCard" : idSrcCard,
            "idDestMerchant" : idDestMerchant,
            "idDestAccount" : idDestAccount}).json()
        return result
   
    def getAllMerchants(self):
        return req.get(f"{self.link}/all_merchants").json()
    
    def getAllAccounts(self):
        return req.get(f"{self.link}/accounts").json()
    
    def checkMuleMerchant(self, id):
        merchants = self.getAllMerchants()
        merchants = [m['idMerchant'] for m in merchants]

        result = []
        for m in merchants:
            for i in range(1,Neo4JController.NBMuleLimit+1):
                r = req.get(f"{self.link}/checkMuleMerchant", params={"idA" : id, "idB" : m, "nMules" : i}).json()
                result += r['detected']
        return {'mule_merchant' : result}
    
    def checkMuleAccount(self, id):
        accounts = self.getAllAccounts()
        accounts = [m['idAccount'] for m in accounts]

        result = []
        for m in accounts:
            for i in range(1,Neo4JController.NBMuleLimit+1):
                r = req.get(f"{self.link}/checkMuleAccount", params={"idA" : id, "idB" : m, "nMules" : i}).json()
                result += r['detected']
        return {'mule_account' : result}
    
    def checkCyclesMerchant(self, id):
        result = []
        for i in range(3,Neo4JController.NBCyclesLimit+1):
            r = req.get(f"{self.link}/checkCyclesMerchant", params={"id" : id, "nComp" : i}).json()
            result += r['detected']

        return {'cycles_merchant' : result}
    
    def checkCyclesAccount(self, id):
        result = []
        for i in range(3,Neo4JController.NBCyclesLimit+1):
            r = req.get(f"{self.link}/checkCyclesAccount", params={"id" : id, "nComp" : i}).json()
            result += r['detected']

        return {'cycles_account' : result}