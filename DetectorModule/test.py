import json

import requests

API_URL = "http://127.0.0.1:5400/process_transaction"

def send_request(neo_data_list: list, mongo_data: dict):
    global API_URL
    """Envoie une requête POST à l'API"""
    try:
        response = requests.post(
            API_URL,
            json={
                "neoData": neo_data_list,
                "mongoData": mongo_data
            }
        )
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": f"Erreur de connexion: {str(e)}"}
    except json.JSONDecodeError:
        return {"error": "Réponse JSON invalide"}


if __name__ == "__main__":
    # Liste avec DEUX patterns
    neo_data_test2 = [
        {
            "mule_account": [
                {
                    "suspectA": {
                        "idAccount": "acc_suspect_002",
                        "idCard": "card_suspect_002"
                    },
                    "mule1": {
                        "idAccount": "acc_mule_004",
                        "idCard": "card_mule_004"
                    },
                    "suspectB": {
                        "idAccount": "acc_dest_002",
                        "idCard": "card_dest_002"
                    }
                }
            ]
        },
        {
            "cycles_account": [
                {
                    "suspect": {
                        "idAccount": "acc_suspect_002",
                        "idCard": "card_suspect_002"
                    },
                    "complice1": {
                        "idAccount": "acc_complice_1",
                        "idCard": "card_complice_1"
                    },
                    "complice2": {
                        "idAccount": "acc_complice_2",
                        "idCard": "card_complice_2"
                    }
                }
            ]
        }
    ]

    mongo_data_test2 = {
        "transactions": {
            "transactionId": "tx_double_pattern_001",
            "sourceCardNumber": "card_suspect_002",
            "destBankAccountNumber": "acc_suspect_002",
            "amount": 47500,
            "currency": "EUR",
            "transactionDate": "2025-12-08T11:30:00Z"
        },
        "transaction_details": [
            {
                "transactionId": "tx_double_s1",
                "amount": 50000,
                "transactionDate": "2025-12-08T11:00:00Z"
            },
            {
                "transactionId": "tx_double_s2",
                "amount": 49000,
                "transactionDate": "2025-12-08T11:10:00Z"
            },
            {
                "transactionId": "tx_double_s3",
                "amount": 48000,
                "transactionDate": "2025-12-08T11:20:00Z"
            },
            {
                "transactionId": "tx_double_s4",
                "amount": 47500,
                "transactionDate": "2025-12-08T11:30:00Z"
            }
        ]
    }
    response2 = send_request(neo_data_test2, mongo_data_test2)