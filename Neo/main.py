import requests as req

print(req.post("http://localhost:5300/addTransaction", params={"idSrcMerchant" : "Marine", "idSrcAccount" : "CompteMarine", "idSrcCard" : "CarteMarine", "idDestMerchant" : "Nico", "idDestAccount" : "CompteNico"}).json())
print(req.get("http://localhost:5300/getCardOwner?idCard=CarteMarine").json())

neoData = {}
mongoData = {}

print(req.post("http://localhost:5000/process_transaction", params={"neoData" : neoData, "mongoData" : mongoData}).json())