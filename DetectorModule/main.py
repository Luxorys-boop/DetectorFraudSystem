from joblib.externals.loky.backend.resource_tracker import VERBOSE

from detector import FraudDetector

# Simuler le Controller
class MockController:
    """Simulation du Controller pour tester le FraudDetector"""
    VERBOSE = True
    def __init__(self):
        # Créer le détecteur
        self.fraud_detector = FraudDetector()

    def process_transaction(self, neo4j_patterns: dict, mongodbdata: dict):
        """
        Simule le traitement d'une transaction
        1. Persiste dans MongoDB
        2. Query Neo4j pourneo4jdata_FP patterns (checkMuleAccount, checkCyclesAccount, etc.)
        3. Notifie le détecteur (Observer)
        """
        if VERBOSE :
            print("\n[Controller] Nouvelle transaction reçue")
            print(f"[Controller] Transaction ID: {mongodbdata['transactions']['transactionId']}")


        # Notifier le détecteur (pattern Observer)
        verdict = self.fraud_detector.update(neo4j_patterns, mongodbdata)

        # Agir selon le verdict
        self._handle_verdict(mongodbdata['transactions']['transactionId'], verdict)

        return verdict

    def _handle_verdict(self, transaction_id: str, verdict: dict):
        """Traite le verdict du détecteur"""
        if VERBOSE :
            print(f"\n[Controller] Verdict reçu pour {transaction_id}:")
            print(f"  - Fraude: {verdict['is_fraud']}")
            print(f"  - Confidence: {verdict['confidence']:.2%}")
            print(f"  - Recommandation: {verdict['recommendation'].upper()}")

            if verdict['is_fraud']:
                print(f"  - Types de fraude: {', '.join(verdict['fraud_types'])}")

                if verdict['recommendation'] == 'block':
                    print(f"[Controller] ⛔ Transaction BLOQUÉE")
                elif verdict['recommendation'] == 'review':
                    print(f"[Controller] ⚠️  Transaction en RÉVISION")


# DONNÉES DE TEST AVEC VRAIES STRUCTURES NEO4J
if __name__ == "__main__":
    controller = MockController()

    # ========================================================================
    # TEST 1: MULE ACCOUNT - FALSE POSITIVE (Légitime)
    # ========================================================================
    print("=" * 80)
    print("TEST 1: MULE ACCOUNT - FALSE POSITIVE (Transaction légitime)")
    print("=" * 80)

    # Scénario : Paiement via processeur de paiement légitime
    # 1 seul intermédiaire, délai raisonnable, 60% conservé (frais normaux)
    mongodbdata_CASE_MULE_FP = {
        "transactions": {
            "transactionId": "tx_legit_001",
            "sourceCardNumber": "card_user_1",
            "destBankAccountNumber": "account_merchant_1",
            "amount": 600,
            "currency": "EUR",
            "transactionDate": "2025-12-06T14:30:00Z"
        },
        "transaction_details": [
            {
                "transactionId": "tx_legit_001_step1",
                "amount": 1000,
                "transactionDate": "2025-12-06T10:00:00Z"  # 4h30 de délai
            },
            {
                "transactionId": "tx_legit_001_step2",
                "amount": 800,
                "transactionDate": "2025-12-06T12:00:00Z"
            },
            {
                "transactionId": "tx_legit_001_step3",
                "amount": 600,
                "transactionDate": "2025-12-06T14:30:00Z"
            }
        ]
    }

    # Structure RÉELLE renvoyée par Neo4j /checkMuleAccount
    neo4jdata_FP = {
        "mule_account": [
            {
                "suspectA": {
                    "idAccount": "account_user_1",
                    "idCard": "card_user_1"
                },
                "mule1": {
                    "idAccount": "account_payment_processor",
                    "idCard": "card_processor"
                },
                "suspectB": {
                    "idAccount": "account_merchant_1",
                    "idCard": "card_merchant_1"
                }
            }
        ]
    }

    # ========================================================================
    # TEST 2: MULE ACCOUNT - TRUE POSITIVE (Fraude détectée)
    # ========================================================================
    print("\n" + "=" * 80)
    print("TEST 2: MULE ACCOUNT - TRUE POSITIVE (Fraude confirmée)")
    print("=" * 80)

    # Scénario : 10 000€ transite par 3 comptes mules en 15 minutes
    # 98% du montant initial est conservé (très suspect)
    mongodbdata_CASE_MULE_TP = {
        "transactions": {
            "transactionId": "tx_mule_001",
            "sourceCardNumber": "card_suspect_1",
            "destBankAccountNumber": "account_final_1",
            "amount": 9800,
            "currency": "EUR",
            "transactionDate": "2025-12-06T10:15:00Z"
        },
        "transaction_details": [
            {
                "transactionId": "tx_mule_001_step1",
                "amount": 10000,
                "transactionDate": "2025-12-06T10:00:00Z"
            },
            {
                "transactionId": "tx_mule_001_step2",
                "amount": 9950,
                "transactionDate": "2025-12-06T10:05:00Z"
            },
            {
                "transactionId": "tx_mule_001_step3",
                "amount": 9900,
                "transactionDate": "2025-12-06T10:10:00Z"
            },
            {
                "transactionId": "tx_mule_001_step4",
                "amount": 9800,
                "transactionDate": "2025-12-06T10:15:00Z"
            }
        ]
    }

    # Structure RÉELLE renvoyée par Neo4j /checkMuleAccount
    neo4jdata_TP = {
        "mule_account": [
            {
                "suspectA": {
                    "idAccount": "707f1f77bcf86cd799439011",
                    "idCard": "807f1f77bcf86cd799439021"
                },
                "mule1": {
                    "idAccount": "707f1f77bcf86cd799439012",
                    "idCard": "807f1f77bcf86cd799439022"
                },
                "mule2": {
                    "idAccount": "707f1f77bcf86cd799439013",
                    "idCard": "807f1f77bcf86cd799439023"
                },
                "mule3": {
                    "idAccount": "707f1f77bcf86cd799439014",
                    "idCard": "807f1f77bcf86cd799439024"
                },
                "suspectB": {
                    "idAccount": "707f1f77bcf86cd799439015",
                    "idCard": "807f1f77bcf86cd799439025"
                }
            }
        ]
    }

    # ========================================================================
    # TEST 3: ROUND-TRIPPING ACCOUNT - TRUE POSITIVE
    # ========================================================================
    print("\n" + "=" * 80)
    print("TEST 3: ROUND-TRIPPING ACCOUNT - TRUE POSITIVE (Fraude confirmée)")
    print("=" * 80)

    mongodbdata_ROUND_TRIP_TP = {
        "transactions": {
            "transactionId": "tx_cycle_001",
            "sourceCardNumber": "card_A",
            "destBankAccountNumber": "account_A",
            "amount": 48500,
            "currency": "EUR",
            "transactionDate": "2025-12-06T15:45:00Z"
        },
        "transaction_details": [
            {
                "transactionId": "tx_cycle_001_step1",
                "amount": 50000,
                "transactionDate": "2025-12-06T15:00:00Z"
            },
            {
                "transactionId": "tx_cycle_001_step2",
                "amount": 49500,
                "transactionDate": "2025-12-06T15:15:00Z"
            },
            {
                "transactionId": "tx_cycle_001_step3",
                "amount": 49000,
                "transactionDate": "2025-12-06T15:30:00Z"
            },
            {
                "transactionId": "tx_cycle_001_step4",
                "amount": 48500,
                "transactionDate": "2025-12-06T15:45:00Z"
            }
        ]
    }

    # Structure RÉELLE renvoyée par Neo4j /checkCyclesAccount
    neo4jdata_ROUND_TRIP_TP = {
        "cycles_account": [
            {
                "suspect": {
                    "idAccount": "account_A",
                    "idCard": "card_A"
                },
                "complice1": {
                    "idAccount": "account_B",
                    "idCard": "card_B"
                },
                "complice2": {
                    "idAccount": "account_C",
                    "idCard": "card_C"
                }
            }
        ]
    }

    # ========================================================================
    # TEST 4: ROUND-TRIPPING MERCHANT - TRUE POSITIVE
    # ========================================================================
    print("\n" + "=" * 80)
    print("TEST 4: ROUND-TRIPPING MERCHANT - TRUE POSITIVE")
    print("=" * 80)

    mongodbdata_MERCHANT_TP = {
        "transactions": {
            "transactionId": "tx_merchant_cycle_001",
            "sourceCardNumber": "card_merchant_A",
            "destBankAccountNumber": "account_merchant_A",
            "amount": 29000,
            "currency": "EUR",
            "transactionDate": "2025-12-06T16:40:00Z"
        },
        "transaction_details": [
            {
                "transactionId": "tx_merchant_001",
                "amount": 30000,
                "transactionDate": "2025-12-06T16:00:00Z"
            },
            {
                "transactionId": "tx_merchant_002",
                "amount": 29500,
                "transactionDate": "2025-12-06T16:20:00Z"
            },
            {
                "transactionId": "tx_merchant_003",
                "amount": 29000,
                "transactionDate": "2025-12-06T16:40:00Z"
            }
        ]
    }

    # Structure RÉELLE renvoyée par Neo4j /checkCyclesMerchant
    neo4jdata_MERCHANT_TP = {
        "cycles_merchant": [
            {
                "suspect": {
                    "idMerchant": "merchant_A",
                    "idAccount": "account_merchant_A",
                    "idCard": "card_merchant_A"
                },
                "complice1": {
                    "idMerchant": "merchant_B",
                    "idAccount": "account_merchant_B",
                    "idCard": "card_merchant_B"
                }
            }
        ]
    }

    # ========================================================================
    # TEST 5: TRANSACTION LÉGITIME (aucun pattern détecté)
    # ========================================================================
    print("\n" + "=" * 80)
    print("TEST 5: TRANSACTION LÉGITIME (aucun pattern)")
    print("=" * 80)

    mongodbdata_LEGIT = {
        "transactions": {
            "transactionId": "tx_normal_001",
            "sourceCardNumber": "card_customer_1",
            "destBankAccountNumber": "account_store_1",
            "amount": 150,
            "currency": "EUR",
            "transactionDate": "2025-12-06T16:00:00Z"
        },
        "transaction_details": [
            {
                "transactionId": "tx_normal_001",
                "amount": 150,
                "transactionDate": "2025-12-06T16:00:00Z"
            }
        ]
    }

    # Neo4j ne renvoie AUCUN pattern
    neo4jdata_LEGIT = {}

    # ========================================================================
    # EXÉCUTION DES TESTS
    # ========================================================================

    verdict_1 = controller.process_transaction(neo4jdata_FP, mongodbdata_CASE_MULE_FP)
    print(f"\n✅ Résultat Test 1: {'PASS' if not verdict_1['is_fraud'] else 'FAIL'}")

    verdict_2 = controller.process_transaction(neo4jdata_TP, mongodbdata_CASE_MULE_TP)
    print(f"\n✅ Résultat Test 2: {'PASS' if verdict_2['is_fraud'] else 'FAIL'}")

    verdict_3 = controller.process_transaction(neo4jdata_ROUND_TRIP_TP, mongodbdata_ROUND_TRIP_TP)
    print(f"\n✅ Résultat Test 3: {'PASS' if verdict_3['is_fraud'] else 'FAIL'}")

    verdict_4 = controller.process_transaction(neo4jdata_MERCHANT_TP, mongodbdata_MERCHANT_TP)
    print(f"\n✅ Résultat Test 4: {'PASS' if verdict_4['is_fraud'] else 'FAIL'}")

    verdict_5 = controller.process_transaction(neo4jdata_LEGIT, mongodbdata_LEGIT)
    print(f"\n✅ Résultat Test 5: {'PASS' if not verdict_5['is_fraud'] else 'FAIL'}")

    # ========================================================================
    # RÉSUMÉ
    # ========================================================================
    print("\n" + "=" * 80)
    print("RÉSUMÉ DES TESTS")
    print("=" * 80)
    print(f"Test 1 (Mule FP - Légitime): {'✅ PASS' if not verdict_1['is_fraud'] else '❌ FAIL'}")
    print(f"Test 2 (Mule TP - Fraude): {'✅ PASS' if verdict_2['is_fraud'] else '❌ FAIL'}")
    print(f"Test 3 (Round-Trip Account - Fraude): {'✅ PASS' if verdict_3['is_fraud'] else '❌ FAIL'}")
    print(f"Test 4 (Round-Trip Merchant - Fraude): {'✅ PASS' if verdict_4['is_fraud'] else '❌ FAIL'}")
    print(f"Test 5 (Légitime - Aucun pattern): {'✅ PASS' if not verdict_5['is_fraud'] else '❌ FAIL'}")