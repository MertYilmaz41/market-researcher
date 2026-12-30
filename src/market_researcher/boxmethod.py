"""Box Method: estimated units = reviews x M; revenue = what those units leave after Steam."""

from . import config
from .models import BoxEstimate, Game


def estimate(game: Game) -> BoxEstimate:
    """Revenue is after VAT, refunds and Steam's share (#48). Discounts, the publisher's share, withholding
    and income tax are not taken off: nothing public says how much."""
    rest = 1 - sum(p.share for p in game.language_prices)
    before_tax = rest * game.base_price * (1 - config.OTHER_TAX_SHARE) + sum(
        p.share * p.usd / (1 + config.LANGUAGE_VAT[p.language]) for p in game.language_prices)

    def payout(units: int) -> float:
        net_sales = units * before_tax * (1 - config.REFUND_SHARE)
        paid, start = 0.0, 0.0
        for end, cut in config.STEAM_CUTS:  # each share applies to its own part of the sales
            paid += max(0.0, min(net_sales, end) - start) * (1 - cut)
            start = end
        return paid

    low, mid, high = (game.reviews * m for m in (config.BOX_LOW, config.BOX_MID, config.BOX_HIGH))
    return BoxEstimate(units_low=low, units_mid=mid, units_high=high,
                       revenue_low=payout(low), revenue_mid=payout(mid), revenue_high=payout(high))
