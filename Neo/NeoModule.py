from src.NeoInstance import NeoInstance
from dotenv import load_dotenv
import os

load_dotenv()

class NeoModule:

    NEOINSTANCE : NeoInstance = None

    def getInstance() -> NeoInstance:
        if NeoModule.NEOINSTANCE == None:
            NeoModule.NEOINSTANCE = NeoInstance(ip=f"NeoBase:7687", username="neo4j", password="neo4j123")
        return NeoModule.NEOINSTANCE

    def getAllMerchants(self):
        result = NeoModule.getInstance().req("MATCH (n:Merchant) RETURN n")
        return [r['n'] for r in result]
    
    def getAllAccounts(self):
        result = NeoModule.getInstance().req("MATCH (n:Account) RETURN n")
        return [r['n'] for r in result]

    def addTransaction(self, idSrcMerchant, idSrcAccount, idSrcCard, idDestMerchant, idDestAccount):
        query = "MERGE (srcMerchant:Merchant {idMerchant : '" + idSrcMerchant + "'})-[:HAVE_ACCOUNT]-(srcAccount:Account {idAccount : '"+idSrcAccount+"'})\n"
        query += "MERGE (srcAccount)-[:HAVE_CARD]-(srcCard:Card {idCard : '" + idSrcCard + "'})\n"
        query += "MERGE (destMerchant:Merchant {idMerchant : '" + idDestMerchant + "'})-[:HAVE_ACCOUNT]-(destAccount:Account {idAccount : '" + idDestAccount + "'})\n"
        query += "MERGE (srcCard)-[rel:TRANSACTED]-(destAccount)\nSET rel.nbTransacted = COALESCE(rel.nbTransacted, 0) + 1"

        NeoModule.getInstance().req(query)

        return True


    def checkMuleAccount(self, idA, idB, nMules : int, isAccount : bool = False):
        query = ""
        entities = ["a"] + [f"m{i+1}" for i in range(nMules)] + ["b"]
        for i in range(nMules+1):
            query += f"MATCH ({entities[i]}:Account)-[{entities[i]}h:HAVE_CARD]-({entities[i]}c:Card)\n"
            query += f"MATCH ({entities[i]}c)-[{entities[i]}{entities[i+1]}t:TRANSACTED]-({entities[i+1]}:Account)\n"
        
        if isAccount:
            query += f"WHERE a.idAccount = '{idA}' AND b.idAccount = '{idB}'\n"
        else:
            query += "MATCH (am:Merchant)-[amh:HAVE_ACCOUNT]-(a)\n"
            query += "MATCH (bm:Merchant)-[bmh:HAVE_ACCOUNT]-(b)\n"
            for i in range(nMules):
                query += f"MATCH (m{i+1}m:Merchant)-[:HAVE_ACCOUNT]-(m{i+1})\n"
            query += f"WHERE am.idMerchant = '{idA}' AND bm.idMerchant = '{idB}'\n"
        
        query += "RETURN "
        if not isAccount:
            query += "am,"
            for i in range(nMules):
                query += f"m{i+1}m,"
        for e in entities[:-1]:
            query += f"{e},{e}c,"
        query += "b"
        if not isAccount:
            query += ",bm"
        
        queryResult = NeoModule.getInstance().req(query)

        mules = []
        if isAccount:
            for r in queryResult:
                transacs = {}
                transacs["suspectA"] = {"idAccount" : r["a"]["idAccount"], "idCard" : r["ac"]["idCard"]}
                transacs["suspectB"] = {"idAccount" : r["b"]["idAccount"]}
                for i in range(nMules):
                    transacs[f"mule{i+1}"] = {"idAccount" : r[f"m{i+1}"]["idAccount"], "idCard" : r[f"m{i+1}c"]["idCard"]}
                mules.append(transacs)
        else:
            for r in queryResult:
                transacs = {}
                transacs["suspectA"] = {"idMerchant" : r["am"]["idMerchant"], "idAccount" : r["a"]["idAccount"], "idCard" : r["ac"]["idCard"]}
                transacs["suspectB"] = {"idMerchant" : r["bm"]["idMerchant"], "idAccount" : r["b"]["idAccount"]}
                for i in range(nMules):
                    transacs[f"mule{i+1}"] = {"idMerchant" : r[f"m{i+1}m"]["idMerchant"], "idAccount" : r[f"m{i+1}"]["idAccount"], "idCard" : r[f"m{i+1}c"]["idCard"]}
                mules.append(transacs)
        
        return mules


    def checkCycles(self, id, nComp : int, isAccount : bool = False):
        entities = ["a"] + [f"c{i+1}" for i in range(nComp)]
        query = ""

        for i in range(nComp+1):
            query += f"MATCH ({entities[i]}:Account)-[{entities[i]}h:HAVE_CARD]-({entities[i]}c:Card)\n"
            query += f"MATCH ({entities[i]}c)-[{entities[i]}{entities[(i+1)%(nComp+1)]}t:TRANSACTED]-({entities[(i+1)%(nComp+1)]}:Account)\n"

        if isAccount:
            query += f"WHERE a.idAccount = '{id}'\nRETURN "
        else:
            query += "MATCH (am:Merchant)-[amh:HAVE_ACCOUNT]-(a)\n"
            for i in range(nComp):
                query += f"MATCH (c{i+1}m:Merchant)-[:HAVE_ACCOUNT]-(c{i+1})\n"
            query += f"WHERE am.idMerchant = '{id}'\nRETURN am,"
            for i in range(nComp):
                query += f"c{i+1}m,"
        
        for e in entities:
            query += f"{e},{e}c,"

        query = query[:-1]

        queryResult = NeoModule.getInstance().req(query)

        cycles = []
        if isAccount:
            for r in queryResult:
                transacs = {}
                transacs["suspect"] = {"idAccount" : r['a']['idAccount'], "idCard" : r['ac']['idCard']}
                for i in range(nComp):
                    transacs[f"complice{i+1}"] = {"idAccount" : r[f"c{i+1}"]['idAccount'], "idCard" : r[f"c{i+1}c"]['idCard']}
                cycles.append(transacs)
        else:
            for r in queryResult:
                transacs = {}
                transacs["suspect"] = {"idMerchant" : r['am']['idMerchant'], "idAccount" : r['a']['idAccount'], "idCard" : r['ac']['idCard']}
                for i in range(nComp):
                    transacs[f"complice{i+1}"] = {"idMerchant" : r[f"c{i+1}m"]['idMerchant'], "idAccount" : r[f"c{i+1}"]['idAccount'], "idCard" : r[f"c{i+1}c"]['idCard']}
                cycles.append(transacs)

        return cycles


    def getCardOwner(self, idCard):
        query = f"MATCH (a:Account)-[:HAVE_CARD]-(c:Card)\nWHERE c.idCard = '{idCard}'\nRETURN a"

        queryResult = NeoModule.getInstance().req(query)

        if len(queryResult) == 0:
            return {"idCard" : idCard, "idAccount" : None}
        
        return {"idCard" : idCard, "idAccount" : queryResult[0]['a']['idAccount']}


    def getAccountOwner(self, idAccount):
        query = f"MATCH (m:Merchant)-[:HAVE_ACCOUNT]-(a:Account)\nWHERE a.idAccount = '{idAccount}'\nRETURN m"
        
        queryResult = NeoModule.getInstance().req(query)

        if len(queryResult) == 0:
            return {"idAccount" : idAccount, "idMerchant" : None}
        
        return {"idAccount" : idAccount, "idMerchant" : queryResult[0]['m']['idMerchant']}
        