"""
Configuration des seuils de détection de fraude

Les seuils sont calibrés pour équilibrer la détection de fraudes (true positives)
et minimiser les faux positifs (transactions légitimes bloquées par erreur).
"""

VERBOSE = False

# Seuils pour chaque type de fraude
THRESHOLDS = {
    "round_tripping_account": {
        # Temps maximum pour un cycle complet (en minutes)
        "max_time_window_minutes": 60,

        # Montant minimum pour être considéré suspect
        "min_amount": 5000,

        # Variation maximale des montants (0.15 = 15%)
        # Plus les montants sont similaires, plus c'est suspect
        "max_amount_variation": 0.15,

        # Longueur minimale du cycle
        "min_cycle_length": 2,

        # Seuil de confidence pour déterminer une fraude
        "confidence_threshold": 0.7
    },

    "round_tripping_merchant": {
        # Mêmes critères que round_tripping_account mais au niveau marchands
        "max_time_window_minutes": 60,
        "min_amount": 5000,
        "max_amount_variation": 0.15,
        "min_cycle_length": 2,
        "confidence_threshold": 0.7
    },

    "mule_account": {
        # Délai maximum de redistribution (en minutes)
        # Les mules redistribuent rapidement pour éviter la détection
        "max_redistribution_delay_minutes": 30,

        # Ratio minimum du montant conservé
        # Les mules gardent peu de commission (80% minimum)
        "min_amount_ratio": 0.80,

        # Ratio maximum du montant conservé
        # Si trop parfait (98%+), c'est très suspect
        "max_amount_ratio": 0.98,

        # Nombre minimum de comptes intermédiaires
        "min_hops": 2,

        # Seuil de confidence
        "confidence_threshold": 0.6
    },

    "mule_merchant": {
        # Mêmes critères que mule_account mais au niveau marchands
        "max_redistribution_delay_minutes": 30,
        "min_amount_ratio": 0.80,
        "max_amount_ratio": 0.98,
        "min_hops": 2,
        "confidence_threshold": 0.6
    }
}

# Seuils pour les recommandations d'action
RECOMMENDATIONS = {
    # Bloquer la transaction si confidence >= 0.8 (80%)
    "block": 0.8,

    # Mettre en révision manuelle si 0.5 <= confidence < 0.8
    "review": 0.5,

    # Laisser passer si confidence < 0.5
    # (pas de clé "pass", c'est implicite)
}

# Configuration des poids pour le calcul de confidence
# (utilisé par les stratégies pour pondérer les critères)
CONFIDENCE_WEIGHTS = {
    "round_tripping": {
        "cycle_length": 0.30,  # 30%
        "time_window": 0.25,  # 25%
        "amount": 0.25,  # 25%
        "amount_variation": 0.20  # 20%
    },
    "mule": {
        "num_mules": 0.30,  # 30%
        "redistribution_speed": 0.35,  # 35%
        "amount_ratio": 0.35  # 35%
    }
}