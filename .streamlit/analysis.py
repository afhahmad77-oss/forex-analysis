def compute_surprise(actual_str, forecast_str):
    """Return surprise score: positive = higher than expected."""
    try:
        a = float(actual_str.replace("%", "").replace(",", ""))
        f = float(forecast_str.replace("%", "").replace(",", ""))
        return round(a - f, 2)
    except (ValueError, TypeError):
        return None


def compute_rate_gap(fed_rate=4.25, ecb_rate=2.50):
    """Fed minus ECB rate gap."""
    return round(fed_rate - ecb_rate, 2)


def compute_inflation_gap(usd_cpi=3.7, eur_hicp=3.7):
    """USD CPI minus EUR HICP."""
    return round(usd_cpi - eur_hicp, 2)


def generate_scenario(cpi_forecast=2.9):
    """Generate CPI scenarios for EUR/USD direction."""
    return {
        "above": {"condition": f"> {cpi_forecast}%", "direction": "↓ EUR/USD (USD قوي)", "color": "red"},
        "equal":  {"condition": f"= {cpi_forecast}%", "direction": "→ بې بدلون", "color": "gray"},
        "below":  {"condition": f"< {cpi_forecast}%", "direction": "↑ EUR/USD (USD کمزوری)", "color": "green"},
    }
