# ------------------ Risk Engine ------------------

def risk_score(prediction: int, probability: float):
    """
    Returns structured AI risk evaluation.
    Safely handles edge cases and invalid inputs.
    """

    try:
        # Safe type conversion
        prediction = int(prediction)
        probability = float(probability)

        # Clamp probability between 0 and 1
        probability = max(0.0, min(1.0, probability))

        # ------------------ Risk Logic ------------------

        if prediction == 1:
            if probability >= 0.85:
                return "HIGH RISK"
            elif probability >= 0.65:
                return "MEDIUM RISK"
            elif probability >= 0.40:
                return "LOW RISK"
            else:
                return "VERY LOW RISK"

        else:
            return "NO RISK"

    except Exception:
        return "UNKNOWN RISK"