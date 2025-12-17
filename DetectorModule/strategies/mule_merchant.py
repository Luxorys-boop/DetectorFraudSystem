from strategies.base import FraudDetectionStrategy
from utils.analyzers import calculate_time_window, calculate_redistribution_ratio, extract_cycle_info
from config import THRESHOLDS
from typing import Dict, Any, Tuple


class MuleMerchantStrategy(FraudDetectionStrategy):
    """Détecte les mules au niveau des marchands"""

    def get_strategy_name(self) -> str:
        return "mule_merchant"

    def detect(self, pattern_data: Dict[str, Any], transaction_details: list) -> Tuple[bool, float, Dict[str, Any]]:
        """
        Même logique que MuleAccount mais au niveau Merchant
        """
        config = THRESHOLDS[self.get_strategy_name()]

        nodes = pattern_data.get('nodes', [])
        path_info = extract_cycle_info(nodes)

        #time_window = calculate_time_window(transaction_details)
        redistribution_ratio = calculate_redistribution_ratio(transaction_details)

        confidence = 0.0
        reasons = []

        num_mules = path_info['cycle_length'] - 2
        if num_mules >= config['min_hops']:
            confidence += 0.3
            reasons.append(f"{num_mules} compte(s) mule(s) détecté(s)")

        #if 0 < time_window <= config['max_redistribution_delay_minutes']:
        #    confidence += 0.35
        #    reasons.append(f"Redistribution rapide: {time_window:.1f} min")

        if config['min_amount_ratio'] <= redistribution_ratio <= config['max_amount_ratio']:
            confidence += 0.35
            reasons.append(f"Montant conservé: {redistribution_ratio:.1%}")

        is_fraud = confidence >= config['confidence_threshold']

        details = {
            "mule_path": path_info['cycle_path'],
            "num_mules": num_mules,
            #"time_window_minutes": round(time_window, 2),
            "redistribution_ratio": round(redistribution_ratio, 3),
            "reasons": reasons
        }

        return is_fraud, confidence, details
