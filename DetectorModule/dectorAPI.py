from flask import Flask, request

from detector import FraudDetector

app = Flask("DetectorAPI")

@app.route("/process_transaction", methods=["POST"])
def process_transaction():
    data = request.get_json()
    neo_data = data.get("neoData")
    mongo_data = data.get("mongoData")


    if neo_data is None:
        return {"error" : "Neo data not provided"}
    if mongo_data is None:
        return {"error" : "mongo data not provided"}

    verdicts = []
    fraud_detector = FraudDetector()
    for pattern in neo_data:
        verdicts.append(fraud_detector.update(pattern, mongo_data))

    return verdicts

if __name__  == "__main__":
    app.run()
