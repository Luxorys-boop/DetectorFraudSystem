import datetime as dt
import requests as req

from gui.gui_v2 import FraudDetectionUI
from .MongoDBController import MongoDBController
from .Neo4JController import Neo4JController
from .FraudDetectionController import FraudDetectionController


class MainController:
    mongo: MongoDBController
    neo4j: Neo4JController
    fraud_detect: FraudDetectionController
    ui: FraudDetectionUI

    def __init__(self):
        self.mongo = MongoDBController()
        self.neo4j = Neo4JController()
        self.fraud_detect = FraudDetectionController()
        self.ui = FraudDetectionUI(self)

    def add_transaction(self,
                        transactionId: int,
                        sourceCardId: int,
                        destBankAccountId: int,
                        amount: int,
                        currency: str,
                        transactionDate: dt.date,
                        latitude: float,
                        longitude: float,
                        country: str
                        ) -> bool:

        successMongo = self.mongo.create_transaction(
            transactionId,
            sourceCardId,
            destBankAccountId,
            amount,
            country,
            currency,
            transactionDate,
            latitude,
            longitude

        )
        if not successMongo['success'] == 1:
            print(successMongo)
            raise Exception("Mongo pas biennnnn")

        # adding to neo4j
        source_account_number = self.mongo.get_account_from_card_id(sourceCardId)
        source_merchant_id = self.mongo.get_merchant_from_account_number(source_account_number)
        dest_merchant_id = self.mongo.get_merchant_from_account_number(destBankAccountId)

        successNeo4j = self.neo4j.addTransactionNeo4J(
            idSrcMerchant=source_merchant_id,
            idSrcAccount=source_account_number,
            idSrcCard=sourceCardId,
            idDestMerchant=dest_merchant_id,
            idDestAccount=destBankAccountId
        )
        if not successNeo4j['success']:
            raise Exception("Neo4j pas bien")

        cyclesMerchant = self.neo4j.checkCyclesAccount(source_account_number)
        muleMerchant = self.neo4j.checkMuleAccount(source_account_number)
        neoData = [cyclesMerchant, muleMerchant]

        mongoData = {"mongoData": {
            "transactions": {
                "transactionId": transactionId,
                "sourceCardNumber": sourceCardId,
                "destBankAccountNumber": destBankAccountId,
                "amount": amount,
                "currency": currency,
                "transactionDate": transactionDate
            },
            "transaction_details": self.mongo.get_transaction_from_card(sourceCardId, source_account_number,
                                                                        destBankAccountId)
            }
        }
        alerts = self.fraud_detect.generateAlerts(neoData, mongoData)
        print(alerts)

        for a in alerts:
            if not a.get('is_fraud', False):
                continue

            # Si fraud_types existe, créer une alerte pour chaque type
            if 'fraud_types' in a and a['fraud_types']:
                for fraud_type in a['fraud_types']:
                    self.mongo.create_alert(fraud_type, "maintenant", transactionId)
            # Sinon utiliser alertType si disponible
            elif 'alertType' in a:
                self.mongo.create_alert(a['alertType'], "maintenant", transactionId)
        return 0

    def get_alerts(self) -> list:
        return self.mongo.get_alerts()

    # helper functions to check existence
    def check_card_exists(self, card_id) -> bool:
        return self.mongo.check_card_exists(card_id)

    def check_account_exists(self, account_id) -> bool:
        return self.mongo.check_account_exists(account_id)

    def check_merchant_exists(self, merchant_id) -> bool:
        return self.mongo.check_merchant_exists(merchant_id)

    def create_card(self,
                    cardNumber: str,
                    cardHolderName: str,
                    bankAccountNumber: str,
                    expirationDate: str,
                    cvv: str,
                    creditLimit: float,
                    availableCredit: float,
                    issuedAt: str) -> bool:

        self.mongo.create_card(
            cardNumber,
            cardHolderName,
            bankAccountNumber,
            expirationDate,
            cvv,
            creditLimit,
            availableCredit,
            issuedAt
        )

    def create_account(self,
                       accountNumber: str,
                       accountType: str,
                       ownerId: str,
                       balance: float,
                       currency: str,
                       openedAt: str) -> bool:

        self.mongo.create_account(
            accountNumber,
            accountType,
            ownerId,
            balance,
            currency,
            openedAt
        )

    def create_merchant(self,
                        merchantId: str,
                        ownerFirstName: str,
                        ownerLastName: str,
                        ownerEmail: str,
                        ownerPhone: str,
                        street: str,
                        city: str,
                        state: str,
                        zipCode: str,
                        country: str,
                        dateOfBirth: str,
                        dateOfCreation: str) -> bool:

        self.mongo.create_merchant(
            merchantId,
            ownerFirstName,
            ownerLastName,
            ownerEmail,
            ownerPhone,
            street,
            city,
            state,
            zipCode,
            country,
            dateOfBirth,
            dateOfCreation
        )
