from flask import Flask, request
from src.NeoModule import NeoModule

app = Flask("NeoAPI")

@app.route("/addTransaction", methods=['POST'])
def addTransaction():
    idSrcMerchant = request.args.get("idSrcMerchant", None)
    idSrcAccount = request.args.get("idSrcAccount", None)
    idSrcCard = request.args.get("idSrcCard", None)
    idDestMerchant = request.args.get("idDestMerchant", None)
    idDestAccount = request.args.get("idDestAccount", None)

    if idSrcMerchant is None:
        return {"error" : "bad arguments"}
    if idSrcAccount is None:
        return {"error" : "bad arguments"}
    if idSrcCard is None:
        return {"error" : "bad arguments"}
    if idDestMerchant is None:
        return {"error" : "bad arguments"}
    if idDestAccount is None:
        return {"error" : "bad arguments"}
    
    neo = NeoModule()
    success = neo.addTransaction(idSrcMerchant=idSrcMerchant, idSrcAccount=idSrcAccount, idSrcCard=idSrcCard, idDestMerchant=idDestMerchant, idDestAccount=idDestAccount)

    if success:
        return {"success" : True}
    return {"success" : False}

@app.route("/checkMuleAccount", methods = ['GET'])
def checkMuleAccount():
    idA = request.args.get("idA", None)
    idB = request.args.get("idB", None)
    nMules = int(request.args.get("nMules", 1))
    

    if idA is None or idB is None:
        return {"error" : "bad arguments"}

    neo = NeoModule()
    result = neo.checkMuleAccount(idA=idA, idB=idB, nMules=nMules, isAccount=True)
    
    return {"detected" : result}


@app.route("/checkCyclesAccount", methods = ['GET'])
def checkCyclesAccount():
    id = request.args.get("id", None)
    nComp = request.args.get("nComp", None)

    if id is None or nComp is None:
        return {"error" : "bad arguments"}

    nComp = int(nComp)

    neo = NeoModule()
    result = neo.checkCycles(id=id, nComp=nComp, isAccount=True)

    return {"detected" : result}

@app.route("/checkMuleMerchant", methods = ['GET'])
def checkMuleMerchant():
    idA = request.args.get("idA", None)
    idB = request.args.get("idB", None)
    nMules = request.args.get("nMules", 1)
    nMules = int(nMules)

    if idA is None or idB is None:
        return {"error" : "bad arguments"}

    neo = NeoModule()
    result = neo.checkMuleAccount(idA=idA, idB=idB, nMules=nMules, isAccount=False)
    
    return {"detected" : result}

@app.route("/checkCyclesMerchant", methods = ['GET'])
def checkCyclesMerchant():
    id = request.args.get("id", None)
    nComp = request.args.get("nComp", None)
    nComp = int(nComp)

    if id is None or nComp is None:
        return {"error" : "bad arguments"}

    nComp = int(nComp)

    neo = NeoModule()
    result = neo.checkCycles(id=id, nComp=nComp, isAccount=False)

    return {"detected" : result}

@app.route("/getCardOwner", methods = ['GET'])
def getCardOwner():
    idCard = request.args.get("idCard", None)

    if idCard is None:
        return {"error" : "bad arguments"}
    
    neo = NeoModule()
    result = neo.getCardOwner(idCard)

    return result

@app.route("/getAccountOwner", methods = ['GET'])
def getAccountOwner():
    idAccount = request.args.get("idAccount", None)

    if idAccount is None:
        return {"error" : "bad arguments"}
    
    neo = NeoModule()
    result = neo.getAccountOwner(idAccount)

    return result

@app.get("/all_merchants")
def getAllMerchants():
    neo = NeoModule()
    return neo.getAllMerchants()

@app.get("/accounts")
def getAllAccounts():
    neo = NeoModule()
    return neo.getAllAccounts()

if __name__ == "__main__":
    app.run("0.0.0.0", 5301)

# waitress : waitress-serve --host=0.0.0.0 --port=5300 NeoAPI:app