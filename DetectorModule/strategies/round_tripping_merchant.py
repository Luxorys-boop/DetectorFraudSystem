from strategies.base import FraudDetectionStrategy
from utils.analyzers import calculate_time_window, calculate_total_amount, calculate_amount_variation, \
    extract_cycle_info
from config import THRESHOLDS
from typing import Dict, Any, Tuple


class RoundTrippingMerchantStrategy(FraudDetectionStrategy):
    """Détecte les cycles de transactions au niveau des marchands"""

    def get_strategy_name(self) -> str:
        return "round_tripping_merchant"

    def detect(self, pattern_data: Dict[str, Any], transaction_details: list) -> Tuple[bool, float, Dict[str, Any]]:
        """
        Même logique que RoundTrippingAccount mais au niveau Merchant
        """
        config = THRESHOLDS[self.get_strategy_name()]

        nodes = pattern_data.get('nodes', [])
        cycle_info = extract_cycle_info(nodes)

        #time_window = calculate_time_window(transaction_details)
        total_amount = calculate_total_amount(transaction_details)
        amount_variation = calculate_amount_variation(transaction_details)

        confidence = 0.0
        reasons = []

        if cycle_info['cycle_length'] >= config['min_cycle_length']:
            confidence += 0.3
            reasons.append(f"Cycle de {cycle_info['cycle_length']} marchands/comptes détecté")

        #if 0 < time_window <= config['max_time_window_minutes']:
        #    confidence += 0.25
        #    reasons.append(f"Fenêtre temporelle courte: {time_window:.1f} min")

        if total_amount >= config['min_amount']:
            confidence += 0.25
            reasons.append(f"Montant total élevé: {total_amount:.2f}")

        if amount_variation <= config['max_amount_variation']:
            confidence += 0.20
            reasons.append(f"Montants structurés (variation: {amount_variation:.2%})")

        is_fraud = confidence >= config['confidence_threshold']

        details = {
            "cycle_path": cycle_info['cycle_path'],
            "cycle_length": cycle_info['cycle_length'],
            #"time_window_minutes": round(time_window, 2),
            "total_amount": round(total_amount, 2),
            "amount_variation": round(amount_variation, 3),
            "reasons": reasons
        }

        return is_fraud, confidence, details

