"""
app/utils/validators.py
Validateurs personnalisés
"""

import re
from typing import Optional
from datetime import datetime, date


def validate_phone_number(phone: str) -> bool:
    """
    Valider un numéro de téléphone international
    """
    pattern = r'^\+?[1-9]\d{1,14}$'
    return bool(re.match(pattern, phone))


def validate_ci_phone(phone: str) -> bool:
    """
    Valider un numéro de téléphone ivoirien
    """
    # Format: +225 XX XX XX XX XX ou 225XXXXXXXXXX ou XXXXXXXXXX
    pattern = r'^(\+225|225)?[0-9]{10}$'
    cleaned = phone.replace(' ', '').replace('-', '')
    return bool(re.match(pattern, cleaned))


def validate_email(email: str) -> bool:
    """
    Valider une adresse email
    """
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_password_strength(password: str) -> tuple[bool, str]:
    """
    Valider la force d'un mot de passe
    Retourne (is_valid, message)
    """
    if len(password) < 8:
        return False, "Le mot de passe doit contenir au moins 8 caractères"

    if not re.search(r'[A-Z]', password):
        return False, "Le mot de passe doit contenir au moins une majuscule"

    if not re.search(r'[a-z]', password):
        return False, "Le mot de passe doit contenir au moins une minuscule"

    if not re.search(r'\d', password):
        return False, "Le mot de passe doit contenir au moins un chiffre"

    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        return False, "Le mot de passe doit contenir au moins un caractère spécial"

    return True, "Mot de passe valide"


def validate_date_range(start_date: date, end_date: date) -> bool:
    """
    Valider une plage de dates
    """
    if start_date > end_date:
        return False
    if start_date < date.today():
        return False
    return True


def validate_future_date(check_date: date, min_days_ahead: int = 0) -> bool:
    """
    Valider qu'une date est dans le futur
    """
    min_date = date.today() + timedelta(days=min_days_ahead)
    return check_date >= min_date


def sanitize_string(text: str) -> str:
    """
    Nettoyer une chaîne de caractères
    """
    # Supprimer les caractères dangereux
    text = re.sub(r'[<>]', '', text)
    # Supprimer les espaces multiples
    text = re.sub(r'\s+', ' ', text)
    return text.strip()


def validate_amount(amount: int, min_amount: int = 100, max_amount: int = 10000000) -> bool:
    """
    Valider un montant en FCFA
    """
    return min_amount <= amount <= max_amount