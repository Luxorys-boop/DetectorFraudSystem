from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
import pymongo as pyon
from bson import json_util
import json
import os
import uvicorn
app = FastAPI()

mongoIP = os.getenv("MONGO_HOST")
if mongoIP is None:
    mongoIP = "MongoBase"

# MongoDB connection
client = pyon.MongoClient(f"mongodb://admin:password@{mongoIP}:27017/")
db = client['mydb']

# Pydantic models for request validation
class Merchant(BaseModel):
    merchantId: str
    ownerFirstName: str
    ownerLastName: str
    ownerEmail: str 
    ownerPhone: str
    street: str
    city: str
    state: str
    zipCode: str
    country: str
    dateOfBirth: str
    dateOfCreation: str

class Account(BaseModel):
    accountNumber: str
    accountType: str
    ownerId: str
    balance: float
    currency: str
    openedAt: str

class Card(BaseModel):
    cardNumber: str
    cardHolderName: str
    bankAccountNumber: str
    expirationDate: str
    cvv: str
    creditLimit: float
    availableCredit: float
    issuedAt: str

class Transaction(BaseModel):
    transactionId: str
    sourceCardNumber: str
    destBankAccountNumber: str
    amount: float
    currency: str
    transactionDate: str
    latitude: float
    longitude: float
    country: str

class Alert(BaseModel):
    alertType: str
    detectedTimestamp: str
    flaggedTransactions: List[str]

# Helper function to convert MongoDB documents to JSON
def mongo_to_json(data):
    return json.loads(json_util.dumps(data))

# GET endpoints
@app.get("/merchants/{merchant_id}")
def get_merchant(merchant_id: str):
    try:
        result = db.merchants.find_one({"merchantId": merchant_id})
        if not result:
            return {"success": 0, "error": "Merchant not found", "data": None}
        return {"success": 1, "error": None, "data": mongo_to_json(result)}
    except Exception as e:
        return {"success": 0, "error": str(e), "data": None}

@app.get("/accounts/{account_number}")
def get_account(account_number: str):
    try:
        result = db.accounts.find_one({"accountNumber": account_number})
        if not result:
            return {"success": 0, "error": "Account not found", "data": None}
        return {"success": 1, "error": None, "data": mongo_to_json(result)}
    except Exception as e:
        return {"success": 0, "error": str(e), "data": None}

@app.get("/cards/{card_number}")
def get_card(card_number: str):
    try:
        result = db.creditCards.find_one({"cardNumber": card_number})
        if not result:
            return {"success": 0, "error": "Card not found", "data": None}
        return {"success": 1, "error": None, "data": mongo_to_json(result)}
    except Exception as e:
        return {"success": 0, "error": str(e), "data": None}

@app.get("/transactions")
def get_transactions(sourceCardNumber: str, destBankAccountNumber: str):
    try:
        results = list(db.transactions.find({
            "sourceCardNumber": sourceCardNumber,
            "destBankAccountNumber": destBankAccountNumber
        }))
        return {"success": 1, "error": None, "data": mongo_to_json(results)}
    except Exception as e:
        return {"success": 0, "error": str(e), "data": None}

@app.get("/all_transactions")
def get_all_transactions():
    try:
        results = list(db.transactions.find())
        return {"success": 1, "error": None, "data": mongo_to_json(results)}
    except Exception as e:
        return {"success": 0, "error": str(e), "data": None}

@app.get("/alerts")
def get_alerts():
    try:
        results = list(db.alerts.find())
        return {"success": 1, "error": None, "data": mongo_to_json(results)}
    except Exception as e:
        return {"success": 0, "error": str(e), "data": None}

# POST endpoints
@app.post("/merchants")
def add_merchant(merchant: Merchant):
    try:
        # Check if merchant already exists
        existing = db.merchants.find_one({"merchantId": merchant.merchantId})
        if existing:
            return {"success": 0, "error": "Merchant already exists", "merchantId": merchant.merchantId}
        
        doc = {
            "merchantId": merchant.merchantId,
            "ownerFirstName": merchant.ownerFirstName,
            "ownerLastName": merchant.ownerLastName,
            "ownerEmail": merchant.ownerEmail,
            "ownerPhone": merchant.ownerPhone,
            "ownerAddress": {
                "street": merchant.street,
                "city": merchant.city,
                "state": merchant.state,
                "zipCode": merchant.zipCode,
                "country": merchant.country
            },
            "dateOfBirth": merchant.dateOfBirth,
            "dateOfCreation": merchant.dateOfCreation
        }
        db.merchants.insert_one(doc)
        return {"success": 1, "error": None, "merchantId": merchant.merchantId}
    except Exception as e:
        return {"success": 0, "error": str(e), "merchantId": merchant.merchantId}

@app.post("/accounts")
def add_account(account: Account):
    try:
        existing = db.accounts.find_one({"accountNumber": account.accountNumber})
        if existing:
            return {"success": 0, "error": "Account already exists", "accountNumber": account.accountNumber}
        
        doc = {
            "accountNumber": account.accountNumber,
            "accountType": account.accountType,
            "ownerId": account.ownerId,
            "balance": account.balance,
            "currency": account.currency,
            "openedAt": account.openedAt
        }
        db.accounts.insert_one(doc)
        return {"success": 1, "error": None, "accountNumber": account.accountNumber}
    except Exception as e:
        return {"success": 0, "error": str(e), "accountNumber": account.accountNumber}

@app.post("/cards")
def add_card(card: Card):
    try:
        existing = db.creditCards.find_one({"cardNumber": card.cardNumber})
        if existing:
            return {"success": 0, "error": "Card already exists", "cardNumber": card.cardNumber}
        
        doc = {
            "cardNumber": card.cardNumber,
            "cardHolderName": card.cardHolderName,
            "bankAccountNumber": card.bankAccountNumber,
            "expirationDate": card.expirationDate,
            "cvv": card.cvv,
            "creditLimit": card.creditLimit,
            "availableCredit": card.availableCredit,
            "issuedAt": card.issuedAt
        }
        db.creditCards.insert_one(doc)
        return {"success": 1, "error": None, "cardNumber": card.cardNumber}
    except Exception as e:
        return {"success": 0, "error": str(e), "cardNumber": card.cardNumber}

@app.post("/transactions")
def add_transaction(transaction: Transaction):
    try:
        existing = db.transactions.find_one({"transactionId": transaction.transactionId})
        if existing:
            return {"success": 0, "error": "Transaction already exists", "transactionId": transaction.transactionId}
        
        doc = {
            "transactionId": transaction.transactionId,
            "sourceCardNumber": transaction.sourceCardNumber,
            "destBankAccountNumber": transaction.destBankAccountNumber,
            "amount": transaction.amount,
            "currency": transaction.currency,
            "transactionDate": transaction.transactionDate,
            "location": {
                "coordinates": {
                    "latitude": transaction.latitude,
                    "longitude": transaction.longitude,
                },
                "country": transaction.country
            }
        }
        db.transactions.insert_one(doc)
        return {"success": 1, "error": None, "transactionId": transaction.transactionId}
    except Exception as e:
        return {"success": 0, "error": str(e), "transactionId": transaction.transactionId}

@app.post("/alerts")
def add_alert(alert: Alert):
    try:
        doc = {
            "alertType": alert.alertType,
            "detectedTimestamp": alert.detectedTimestamp,
            "flaggedTransactions": alert.flaggedTransactions
        }
        db.alerts.insert_one(doc)
        return {"success": 1, "error": None}
    except Exception as e:
        return {"success": 0, "error": str(e)}

@app.get("/health")
def health_check():
    try:
        # Test database connection
        db.command('ping')
        return {"success": 1, "error": None, "status": "healthy", "database": db.name}
    except Exception as e:
        return {"success": 0, "error": str(e), "status": "unhealthy", "database": None}
    
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)