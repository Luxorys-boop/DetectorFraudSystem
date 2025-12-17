from typing import Dict, Any, List
from strategies.base import FraudDetectionStrategy
from strategies.round_tripping_account import RoundTrippingAccountStrategy
from strategies.round_tripping_merchant import RoundTrippingMerchantStrategy
from strategies.mule_account import MuleAccountStrategy
from strategies.mule_merchant import MuleMerchantStrategy
from config import RECOMMENDATIONS
from config import VERBOSE


class FraudDetector:
    """
    Détecteur de fraude - Pattern Observer
    Reçoit notification du Controller et analyse les patterns détectés par Neo4j
    """

    def __init__(self):
        """Initialise le détecteur avec les stratégies par défaut"""
        self.strategies: Dict[str, FraudDetectionStrategy] = {}
        self._load_default_strategies()

    def _load_default_strategies(self):
        """Charge les 4 stratégies de détection par défaut"""
        strategies = [
            RoundTrippingAccountStrategy(),
            RoundTrippingMerchantStrategy(),
            MuleAccountStrategy(),
            MuleMerchantStrategy()
        ]

        for strategy in strategies:
            self.strategies[strategy.get_strategy_name()] = strategy

    def add_strategy(self, strategy: FraudDetectionStrategy):
        """Ajoute une stratégie de détection personnalisée"""
        self.strategies[strategy.get_strategy_name()] = strategy

    def remove_strategy(self, strategy_name: str):
        """Retire une stratégie de détection"""
        if strategy_name in self.strategies:
            del self.strategies[strategy_name]

    def update(self, neo4j_patterns: Dict[str, Any], mongodbdata: Dict[str, Any]) -> Dict[str, Any]:

        """
        Point d'entrée Observer - appelé par le Controller

        Args:
            neo4j_patterns: Réponse brute de Neo4j (checkMuleAccount, checkCyclesAccount, etc.)
            mongodbdata: Données MongoDB avec transactions et transaction_details

        Returns:
            Verdict de détection avec is_fraud, confidence, details, recommendation
        """
        if VERBOSE :
            print(f"[FraudDetector] Notification reçue - Analyse en cours...")

        # Analyser les données reçues
        result = self.analyze(neo4j_patterns, mongodbdata)

        if VERBOSE :
            print(f"[FraudDetector] Analyse terminée - Fraude: {result['is_fraud']} (confidence: {result['confidence']:.2f})")

        return result

    def analyze(self, neo4j_patterns: Dict[str, Any], mongodbdata: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyse les patterns détectés par Neo4j et retourne le verdict

        Args:
            neo4j_patterns: {
                "mule_account": list[{suspectA, suspectB, mule1, mule2, ...}],
                "mule_merchant": list[{suspectA, suspectB, mule1, mule2, ...}],
                "cycles_account": list[{suspect, complice1, complice2, ...}],
                "cycles_merchant": list[{suspect, complice1, complice2, ...}]
            }
            mongodbdata: {
                "transactions": {...},
                "transaction_details": [{transactionId, amount, transactionDate}, ...]
            }

        Returns:
            {
                "is_fraud": bool,
                "fraud_types": [str],
                "confidence": float,
                "details": {...},
                "recommendation": "block" | "review" | "pass"
            }
        """
        transaction = mongodbdata.get('transactions', {})
        transaction_details = mongodbdata.get('transaction_details', [])

        # Transformer les données Neo4j en format normalisé pour les stratégies
        normalized_patterns = self._normalize_neo4j_patterns(neo4j_patterns)

        if not normalized_patterns:
            # Aucun pattern détecté = légitime
            return self._create_response(False, [], 0.0, {}, "pass")

        # Analyser chaque pattern avec la stratégie appropriée
        fraud_results = []

        for pattern in normalized_patterns:
            pattern_type = pattern.get('type')

            if pattern_type not in self.strategies and VERBOSE:
                print(f"[FraudDetector] Stratégie inconnue: {pattern_type} - ignoré")
                continue

            strategy = self.strategies[pattern_type]

            # Exécuter la détection
            is_fraud, confidence, details = strategy.detect(pattern, transaction_details)

            if is_fraud:
                fraud_results.append({
                    'type': pattern_type,
                    'confidence': confidence,
                    'details': details
                })
                if VERBOSE :
                    print(f"[FraudDetector]   -> {pattern_type}: FRAUDE (confidence={confidence:.2f})")
            else:
                if VERBOSE :
                    print(f"[FraudDetector]   -> {pattern_type}: légitime (confidence={confidence:.2f})")

        # Agréger les résultats
        if not fraud_results:
            return self._create_response(False, [], 0.0, {}, "pass")

        # Prendre la confidence maximale
        max_result = max(fraud_results, key=lambda x: x['confidence'])

        fraud_types = [r['type'] for r in fraud_results]
        max_confidence = max_result['confidence']

        # Combiner les détails
        combined_details = {
            'transaction_id': transaction.get('transactionId'),
            'patterns': {r['type']: r['details'] for r in fraud_results}
        }

        # Déterminer la recommandation
        recommendation = self._get_recommendation(max_confidence)

        return self._create_response(True, fraud_types, max_confidence, combined_details, recommendation)

    def _normalize_neo4j_patterns(self, neo4j_patterns: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Transforme les réponses Neo4j en format normalisé pour les stratégies

        Neo4j renvoie des structures comme:
        - mule_account: list[{suspectA: {idAccount, idCard}, suspectB: {...}, mule1: {...}}]
        - cycles_account: list[{suspect: {idAccount, idCard}, complice1: {...}, complice2: {...}}]

        On transforme en:
        - {type: "mule_account", nodes: [{idAccount, idCard}, ...]}
        """
        normalized = []

        # Traiter les mule accounts
        if 'mule_account' in neo4j_patterns:
            for detection in neo4j_patterns['mule_account']:
                nodes = self._extract_mule_nodes(detection)
                if nodes:
                    normalized.append({
                        'type': 'mule_account',
                        'nodes': nodes,
                        'raw_detection': detection
                    })

        # Traiter les mule merchants
        if 'mule_merchant' in neo4j_patterns:
            for detection in neo4j_patterns['mule_merchant']:
                nodes = self._extract_mule_nodes(detection)
                if nodes:
                    normalized.append({
                        'type': 'mule_merchant',
                        'nodes': nodes,
                        'raw_detection': detection
                    })

        # Traiter les cycles accounts
        if 'cycles_account' in neo4j_patterns:
            for detection in neo4j_patterns['cycles_account']:
                nodes = self._extract_cycle_nodes(detection)
                if nodes:
                    normalized.append({
                        'type': 'round_tripping_account',
                        'nodes': nodes,
                        'raw_detection': detection
                    })

        # Traiter les cycles merchants
        if 'cycles_merchant' in neo4j_patterns:
            for detection in neo4j_patterns['cycles_merchant']:
                nodes = self._extract_cycle_nodes(detection)
                if nodes:
                    normalized.append({
                        'type': 'round_tripping_merchant',
                        'nodes': nodes,
                        'raw_detection': detection
                    })

        return normalized

    def _extract_mule_nodes(self, detection: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Extrait les nœuds d'une détection de mule

        Input: {suspectA: {idAccount, idCard}, suspectB: {...}, mule1: {...}, mule2: {...}}
        Output: [{idAccount, idCard}, {idAccount, idCard}, ...]
        """
        nodes = []

        # Trier les clés pour avoir: suspectA, mule1, mule2, ..., suspectB
        keys = sorted(detection.keys(), key=lambda k: (
            0 if k == 'suspectA' else
            2 if k == 'suspectB' else
            1
        ))

        for key in keys:
            if detection[key]:  # Ignorer les valeurs None/vides
                nodes.append(detection[key])

        return nodes

    def _extract_cycle_nodes(self, detection: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Extrait les nœuds d'une détection de cycle

        Input: {suspect: {idAccount, idCard}, complice1: {...}, complice2: {...}}
        Output: [{idAccount, idCard}, {idAccount, idCard}, ..., {idAccount, idCard}]
               (le dernier nœud est le suspect qui boucle)
        """
        nodes = []

        # Commencer par le suspect
        if 'suspect' in detection and detection['suspect']:
            suspect = detection['suspect']
            nodes.append(suspect)

            # Ajouter les complices dans l'ordre
            i = 1
            while f'complice{i}' in detection:
                if detection[f'complice{i}']:
                    nodes.append(detection[f'complice{i}'])
                i += 1

            # Boucler sur le suspect (cycle fermé)
            nodes.append(suspect)

        return nodes

    def _create_response(self, is_fraud: bool, fraud_types: List[str], confidence: float,
                         details: Dict[str, Any], recommendation: str) -> Dict[str, Any]:
        """Crée le JSON de réponse standardisé"""
        return {
            "is_fraud": is_fraud,
            "fraud_types": fraud_types,
            "confidence": round(confidence, 3),
            "details": details,
            "recommendation": recommendation
        }

    def _get_recommendation(self, confidence: float) -> str:
        """Détermine la recommandation basée sur la confidence"""
        if confidence >= RECOMMENDATIONS['block']:
            return "block"
        elif confidence >= RECOMMENDATIONS['review']:
            return "review"
        else:
            return "pass"