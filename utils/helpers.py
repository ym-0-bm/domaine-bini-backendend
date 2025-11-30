"""
app/utils/helpers.py
Fonctions utilitaires diverses
"""

from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import secrets
import string
import hashlib
import json


def generate_random_string(length: int = 32) -> str:
    """Générer une chaîne aléatoire"""
    return secrets.token_urlsafe(length)


def generate_random_code(length: int = 6, uppercase: bool = True) -> str:
    """Générer un code aléatoire (ex: pour OTP)"""
    chars = string.ascii_uppercase if uppercase else string.ascii_letters
    chars += string.digits
    return ''.join(secrets.choice(chars) for _ in range(length))


def generate_reference_number(prefix: str = "REF") -> str:
    """Générer un numéro de référence unique"""
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    random_part = secrets.token_hex(4).upper()
    return f"{prefix}{timestamp}{random_part}"


def calculate_pagination(total: int, page: int, limit: int) -> Dict[str, int]:
    """Calculer les informations de pagination"""
    total_pages = (total + limit - 1) // limit
    has_next = page < total_pages
    has_prev = page > 1

    return {
        "total": total,
        "page": page,
        "limit": limit,
        "total_pages": total_pages,
        "has_next": has_next,
        "has_prev": has_prev
    }


def format_currency(amount: int, currency: str = "FCFA") -> str:
    """Formater un montant en devise"""
    formatted = f"{amount:,}".replace(",", " ")
    return f"{formatted} {currency}"


def format_phone_number(phone: str) -> str:
    """Formater un numéro de téléphone ivoirien"""
    # Nettoyer le numéro
    cleaned = phone.replace(' ', '').replace('-', '').replace('+', '')

    # Ajouter le préfixe si absent
    if not cleaned.startswith('225'):
        cleaned = '225' + cleaned

    # Formater: +225 XX XX XX XX XX
    if len(cleaned) == 13:
        return f"+{cleaned[:3]} {cleaned[3:5]} {cleaned[5:7]} {cleaned[7:9]} {cleaned[9:11]} {cleaned[11:]}"

    return phone


def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """Tronquer un texte"""
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix


def slugify(text: str) -> str:
    """Convertir un texte en slug"""
    # Convertir en minuscules
    text = text.lower()
    # Remplacer les espaces par des tirets
    text = re.sub(r'\s+', '-', text)
    # Supprimer les caractères spéciaux
    text = re.sub(r'[^a-z0-9-]', '', text)
    # Supprimer les tirets multiples
    text = re.sub(r'-+', '-', text)
    return text.strip('-')


def calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calculer la distance entre deux points GPS (en km)
    Formule de Haversine
    """
    from math import radians, cos, sin, asin, sqrt

    # Convertir en radians
    lon1, lat1, lon2, lat2 = map(radians, [lon1, lat1, lon2, lat2])

    # Formule de Haversine
    dlon = lon2 - lon1
    dlat = lat2 - lat1
    a = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    c = 2 * asin(sqrt(a))

    # Rayon de la Terre en km
    r = 6371

    return c * r


def hash_data(data: str) -> str:
    """Hasher des données avec SHA256"""
    return hashlib.sha256(data.encode()).hexdigest()


def parse_json_safe(json_string: str, default: Any = None) -> Any:
    """Parser du JSON de manière sûre"""
    try:
        return json.loads(json_string)
    except (json.JSONDecodeError, TypeError):
        return default


def merge_dicts(dict1: Dict, dict2: Dict) -> Dict:
    """Fusionner deux dictionnaires"""
    result = dict1.copy()
    result.update(dict2)
    return result


def remove_none_values(data: Dict) -> Dict:
    """Supprimer les valeurs None d'un dictionnaire"""
    return {k: v for k, v in data.items() if v is not None}