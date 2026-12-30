"""Box Method: estimated units = reviews x M, gross = units x price."""

from . import config
from .models import BoxEstimate, Game


def estimate(
    reviews: int,
    price: float,
    low: int = config.BOX_LOW,
    mid: int = config.BOX_MID,
    high: int = config.BOX_HIGH,
) -> BoxEstimate:
    units = [reviews * m for m in (low, mid, high)]
    return BoxEstimate(
        units_low=units[0],
        units_mid=units[1],
        units_high=units[2],
        gross_low=units[0] * price,
        gross_mid=units[1] * price,
        gross_high=units[2] * price,
    )


def after_steam(game: Game) -> tuple[float, float, float]:
    """(low, mid, high): what is left of the gross after VAT, refunds and Steam's share. Discounts, the
    publisher's share, withholding and income tax are not taken off: nothing public says how much."""
    rest = 1 - sum(p.share for p in game.language_prices)
    before_tax = rest * game.base_price * (1 - config.OTHER_TAX_SHARE) + sum(
        p.share * p.usd / (1 + config.LANGUAGE_VAT[p.language]) for p in game.language_prices)

    def payout(multiplier: int) -> float:
        revenue = game.reviews * multiplier * before_tax * (1 - config.REFUND_SHARE)
        paid, start = 0.0, 0.0
        for end, cut in config.STEAM_CUTS:  # each share applies to its own part of the revenue
            paid += max(0.0, min(revenue, end) - start) * (1 - cut)
            start = end
        return paid

    return payout(config.BOX_LOW), payout(config.BOX_MID), payout(config.BOX_HIGH)
