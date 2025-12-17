import requests as req
import datetime as dt
import json

class MongoDBController:
    link : str

    def __init__(self, link = "http://localhost:8000/"):
        self.link = link


    #Check existence methods
    def check_card_exists(self, card_id)-> bool:
        response = req.get(self.link+f"cards/{card_id}").json()
        if response.get("success") == 1:
            return True
        return False

    def check_account_exists(self, account_id)-> bool:
        response = req.get(self.link+f"accounts/{account_id}").json()
        if response.get("success") == 1:
            return True
        return False

    def check_merchant_exists(self, merchant_id)-> bool:
        response = req.get(self.link+f"merchants/{merchant_id}").json()
        if response.get("success") == 1:
            return True
        return False

    #Get methods
    def get_alerts(self)-> list:
        result = req.get(self.link+"alerts").json()
        if result.get("success") == 1:
            return result.get("data")
        return ["truc"]

    def get_account(self,account_id):
        return req.get(self.link+f"accounts/{account_id}").json().get("data").get("accountNumber")

    def get_account_from_card_id(self, card_id):
        try:
            return req.get(self.link+f"cards/{card_id}").json().get("data").get("bankAccountNumber")
        except:
            return False

    def get_merchant_from_account_number(self,account_number):
        mon_bytes = req.get(self.link+f"accounts/{account_number}").content
        mon_bytes_decoded = json.loads(mon_bytes)
        if mon_bytes_decoded['data'] is None:
            return False
        return mon_bytes_decoded.get("data").get("ownerId")


    #Create methods
    def create_transaction(self,
                       transactionId : str,
                       sourceCardId : str,
                       destBankAccountId : str,
                       amount : float,
                       country : str,
                       currency : str,
                       transactionDate : dt.date,
                       latitude : float,
                       longitude : float
                       )-> dict :
        new_transaction = {
        "transactionId": transactionId,
        "sourceCardNumber": sourceCardId,
        "destBankAccountNumber": destBankAccountId,
        "amount": amount,
        "currency": currency,
        "transactionDate": transactionDate,
        "latitude": latitude,
        "longitude": longitude,
        "country": country
            }
        response = req.post(self.link+"transactions", json=new_transaction).json()
        return response

    def create_card(self,
                cardNumber : str,
                cardHolderName : str,
                bankAccountNumber : str,
                expirationDate : str,
                cvv : str,
                creditLimit : float,
                availableCredit : float,
                issuedAt : str):
        new_card = {
            "cardNumber": cardNumber,
            "cardHolderName": cardHolderName,
            "bankAccountNumber": bankAccountNumber,
            "expirationDate": expirationDate,
            "cvv": cvv,
            "creditLimit": creditLimit,
            "availableCredit": availableCredit,
            "issuedAt": issuedAt
        }
        response = req.post(self.link+"cards", json=new_card).json()
        return response

    def create_account(self,
                       accountNumber: str,
                       ownerId: str,
                       balance: float,
                       accountType: str = "",
                       currency: str = "",
                       openedAt: str = ""):
        new_account = {
            "accountNumber": accountNumber,
            "accountType": accountType,
            "ownerId": ownerId,
            "balance": balance,
            "currency": currency,
            "openedAt": openedAt
        }
        response = req.post(self.link+"accounts", json=new_account).json()
        return response

    def create_merchant(self,
                        merchantId: str,
                        ownerFirstName: str,
                        ownerLastName: str = "",
                        ownerEmail: str = "",
                        ownerPhone: str = "",
                        street: str = "",
                        city: str = "",
                        state: str = "",
                        zipCode: str = "",
                        country: str = "",
                        dateOfBirth: str = "",
                        dateOfCreation: str = ""):
        new_merchant = {
            "merchantId": merchantId,
            "ownerFirstName": ownerFirstName,
            "ownerLastName": ownerLastName,
            "ownerEmail": ownerEmail,
            "ownerPhone": ownerPhone,
            "street": street,
            "city": city,
            "state": state,
            "zipCode": zipCode,
            "country": country,
            "dateOfBirth": dateOfBirth,
            "dateOfCreation": dateOfCreation
        }
        response = req.post(self.link+"merchants", json=new_merchant).json()
        return response

    def create_alert(self,
                     alertType: str,
                     detectedTimestamp: str,
                     flaggedTransactions : list[str]
                     ):
        flaggedTransactions = [flaggedTransactions]
        new_alert = {
            "alertType": alertType,
            "detectedTimestamp": detectedTimestamp,
            "flaggedTransactions": flaggedTransactions
        }
        response = req.post(self.link+"alerts", json=new_alert).json()
        return response


    def get_transaction_from_card(self, cardId, sourceAccount, destAccount):
        transactions = req.get(f"{self.link}all_transactions").json()['data']
        result = []
        for t in transactions:
            result.append(t)
            if t['sourceCardNumber'] == cardId or t['destBankAccountNumber'] == sourceAccount or t['destBankAccountNumber'] == destAccount:
                result.append(t)
        return result

if __name__ == "__main__":
    mongo = MongoDBController()
    mongo.get_alerts()