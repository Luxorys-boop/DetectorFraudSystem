from datetime import datetime
from typing import List, Dict, Any


def parse_datetime(date_string: str) -> datetime:
    """
    Parse une chaîne de date ISO format

    Args:
        date_string: Date au format ISO (ex: "2025-11-17T10:30:00Z")

    Returns:
        Objet datetime
    """
    # Gérer le format avec Z (timezone UTC)
    if date_string.endswith('Z'):
        date_string = date_string.replace('Z', '+00:00')

    try:
        return datetime.fromisoformat(date_string)
    except Exception as e:
        print(f"[Analyzers] Erreur parsing date '{date_string}': {e}")
        return datetime.now()


def calculate_time_window(transaction_details: List[Dict[str, Any]]) -> float:
    """
    Calcule la fenêtre temporelle entre la première et dernière transaction

    Args:
        transaction_details: Liste des transactions avec transactionDate

    Returns:
        Durée en minutes (float)
    """
    if not transaction_details or len(transaction_details) < 2:
        return 0.0

    timestamps = []
    for tx in transaction_details:
        if 'transactionDate' in tx:
            ts = parse_datetime(tx['transactionDate'])
            timestamps.append(ts)

    if len(timestamps) < 2:
        return 0.0

    earliest = min(timestamps)
    latest = max(timestamps)
    time_delta = latest - earliest

    return time_delta.total_seconds() / 60.0  # Convertir en minutes


def calculate_total_amount(transaction_details: List[Dict[str, Any]]) -> float:
    """
    Calcule le montant total de toutes les transactions

    Args:
        transaction_details: Liste des transactions avec amount

    Returns:
        Somme totale (float)
    """
    total = 0.0
    for tx in transaction_details:
        if 'amount' in tx:
            total += tx['amount']
    return total


def calculate_amount_variation(transaction_details: List[Dict[str, Any]]) -> float:
    """
    Calcule la variation des montants (coefficient de variation)
    Plus le coefficient est bas, plus les montants sont similaires

    Args:
        transaction_details: Liste des transactions avec amount

    Returns:
        Coefficient de variation (0 = identiques, 1+ = très variables)
    """
    amounts = []
    for tx in transaction_details:
        if 'amount' in tx:
            amounts.append(tx['amount'])

    if not amounts or len(amounts) < 2:
        return 0.0

    # Calculer moyenne
    mean = sum(amounts) / len(amounts)

    if mean == 0:
        return 0.0

    # Calculer écart-type
    variance = sum((x - mean) ** 2 for x in amounts) / len(amounts)
    std_dev = variance ** 0.5

    # Coefficient de variation = écart-type / moyenne
    return std_dev / mean


def extract_cycle_info(nodes: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Extrait les informations d'un cycle depuis les nœuds Neo4j

    Args:
        nodes: Liste de nœuds Neo4j (Account, Merchant, Card)

    Returns:
        Dict avec cycle_path et cycle_length
    """
    cycle_path = []

    for node in nodes:
        node_id = None

        # Chercher l'identifiant dans le nœud
        if 'idAccount' in node:
            node_id = f"Account_{node['idAccount']}"
        elif 'idMerchant' in node:
            node_id = f"Merchant_{node['idMerchant']}"
        elif 'idCard' in node:
            node_id = f"Card_{node['idCard']}"

        if node_id:
            cycle_path.append(node_id)

    return {
        "cycle_path": cycle_path,
        "cycle_length": len(cycle_path)
    }


def calculate_redistribution_ratio(transaction_details: List[Dict[str, Any]]) -> float:
    """
    Calcule le ratio de redistribution pour les comptes mules
    (montant final sorti / montant initial entré)

    Args:
        transaction_details: Liste ordonnée chronologiquement

    Returns:
        Ratio (float), ex: 0.9 = 90% du montant redistribué
    """
    if not transaction_details or len(transaction_details) < 2:
        return 0.0

    # Premier montant = entrant
    first_tx = transaction_details[0]
    amount_in = first_tx.get('amount', 0)

    # Dernier montant = sortant
    last_tx = transaction_details[-1]
    amount_out = last_tx.get('amount', 0)

    if amount_in == 0:
        return 0.0

    return amount_out / amount_in


def calculate_average_amount(transaction_details: List[Dict[str, Any]]) -> float:
    """
    Calcule le montant moyen des transactions

    Args:
        transaction_details: Liste des transactions

    Returns:
        Montant moyen (float)
    """
    if not transaction_details:
        return 0.0

    total = calculate_total_amount(transaction_details)
    return total / len(transaction_details)


def get_transaction_count(transaction_details: List[Dict[str, Any]]) -> int:
    """
    Compte le nombre de transactions

    Args:
        transaction_details: Liste des transactions

    Returns:
        Nombre de transactions (int)
    """
    return len(transaction_details) if transaction_details else 0
