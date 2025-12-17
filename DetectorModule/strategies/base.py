from abc import ABC, abstractmethod
from typing import Dict, Any, Tuple


class FraudDetectionStrategy(ABC):
    """Interface pour les stratégies de détection de fraude"""

    @abstractmethod
    def detect(self, pattern_data: Dict[str, Any], transaction_details: list) -> Tuple[bool, float, Dict[str, Any]]:
        """
        Analyse un pattern et retourne le résultat de détection

        Args:
            pattern_data: Données du pattern Neo4j
            transaction_details: Détails des transactions MongoDB

        Returns:
            Tuple (is_fraud, confidence, details)
        """
        pass

    @abstractmethod
    def get_strategy_name(self) -> str:
        """Retourne le nom de la stratégie"""
        pass