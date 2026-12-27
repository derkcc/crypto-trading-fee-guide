#!/usr/bin/env python3
"""
Zero-dependency CLI calculator for Binance & OKX real trading fees,
Convert hidden OTC spread comparison, and 15-day rolling Binance Alpha Points.

Usage examples:
  python3 calc_fees.py --margin 1000 --leverage 10 --trades-per-month 15
  python3 calc_fees.py --alpha-balance 1500 --alpha-daily-buy 2060
"""

from __future__ import annotations
import argparse
import math

BINANCE_CODE = "BNBTOMOON"      # 20% Spot rebate + 25% Futures reduction
BINANCE_WALLET_CODE = "QPEL92IO" # 10% Binance Web3 Wallet fee discount
OKX_CODE = "2916321491"         # 20% OKX Spot & Derivatives discount
OKX_WALLET_CODE = "DEREKCK"      # OKX Web3 Wallet fee discount


def calc_annual_futures_and_spot(
    margin_usd: float,
    leverage: float,
    trades_per_month: int,
    usd_cny: float = 7.20,
) -> dict[str, float]:
    notional_one_way = margin_usd * leverage
    round_trip_notional = notional_one_way * 2.0
    monthly_notional = round_trip_notional * trades_per_month
    annual_notional = monthly_notional * 12.0

    # Standard VIP 0 / LV 1 Taker: 0.05% Perps, 0.10% Spot
    perp_bare_annual = annual_notional * 0.0005
    perp_binance_annual = perp_bare_annual * (1.0 - 0.25)  # 25% off w/ BNBTOMOON
    perp_okx_annual = perp_bare_annual * (1.0 - 0.20)      # 20% off w/ 2916321491

    spot_bare_annual = (margin_usd * 2.0 * trades_per_month * 12.0) * 0.0010
    spot_binance_bnb_annual = spot_bare_annual * 0.80 * 0.75  # 20% code + 25% BNB
    spot_okx_maker_annual = (margin_usd * 2.0 * trades_per_month * 12.0) * 0.0008 * 0.80

    return {
        "round_trip_notional": round_trip_notional,
        "annual_notional": annual_notional,
        "perp_bare_annual": perp_bare_annual,
        "perp_binance_saved": perp_bare_annual - perp_binance_annual,
        "perp_binance_saved_cny": (perp_bare_annual - perp_binance_annual) * usd_cny,
        "perp_okx_saved": perp_bare_annual - perp_okx_annual,
        "perp_okx_saved_cny": (perp_bare_annual - perp_okx_annual) * usd_cny,
        "spot_bare_annual": spot_bare_annual,
        "spot_binance_saved": spot_bare_annual - spot_binance_bnb_annual,
        "spot_okx_maker_saved": spot_bare_annual - spot_okx_maker_annual,
    }


def calc_alpha_points(
    balance_usd: float,
    daily_buy_usd: float,
    multiplier: int = 1,
    days: int = 15,
    claimed_deduction: int = 0,
    wear_pct: float = 0.08,
) -> dict[str, float | int]:
    if balance_usd >= 100_000:
        bal_pts = 4
    elif balance_usd >= 10_000:
        bal_pts = 3
    elif balance_usd >= 1_000:
        bal_pts = 2
    elif balance_usd >= 100:
        bal_pts = 1
    else:
        bal_pts = 0

    eff_buy = daily_buy_usd * max(1, multiplier)
    vol_pts = int(math.floor(math.log2(eff_buy))) if eff_buy >= 2.0 else 0
    next_tier_eff = 2 if vol_pts == 0 else (2 ** (vol_pts + 1))
    next_tier_actual = next_tier_eff / max(1, multiplier)

    daily_total = bal_pts + vol_pts
    net_15d = max(0, daily_total * days - claimed_deduction)
    wear_std = daily_buy_usd * (wear_pct / 100.0) * days
    wear_discounted = wear_std * 0.82

    return {
        "bal_pts": bal_pts,
        "vol_pts": vol_pts,
        "daily_total": daily_total,
        "net_15d": net_15d,
        "next_tier_actual": next_tier_actual,
        "wear_std": wear_std,
        "wear_discounted": wear_discounted,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Binance & OKX Trading Fee + Alpha Points Calculator")
    parser.add_argument("--margin", type=float, default=1000.0, help="Margin / capital per trade in USDT")
    parser.add_argument("--leverage", type=float, default=10.0, help="Futures leverage (1-125)")
    parser.add_argument("--trades-per-month", type=int, default=15, help="Round-trip trades per month")
    parser.add_argument("--alpha-balance", type=float, default=0.0, help="Optional: Alpha eligible balance (USD)")
    parser.add_argument("--alpha-daily-buy", type=float, default=0.0, help="Optional: Daily Alpha token buy (USD)")
    parser.add_argument("--alpha-multiplier", type=int, default=1, choices=[1, 2, 4], help="Campaign multiplier")
    args = parser.parse_args()

    res = calc_annual_futures_and_spot(args.margin, args.leverage, args.trades_per_month)
    print("=" * 68)
    print("  Binance & OKX Annual Trading Fee Audit (VIP 0 / Regular Tier)")
    print("=" * 68)
    print(f"  Setup: ${args.margin:,.2f} margin x {args.leverage:g}x leverage | {args.trades_per_month} round-trips/mo")
    print(f"  Annual Leveraged Volume : ${res['annual_notional']:,.2f}")
    print(f"  0%-Rebate Bare Perp Fee : ${res['perp_bare_annual']:,.2f} / year")
    print("-" * 68)
    print(f"  [Binance Code {BINANCE_CODE}] 25% Perp + 20% Spot Off:")
    print(f"    -> Perp Fee Saved/Yr  : +${res['perp_binance_saved']:,.2f} (~¥{res['perp_binance_saved_cny']:,.0f})")
    print(f"    -> Spot Fee Saved/Yr  : +${res['spot_binance_saved']:,.2f} (w/ BNB 25% deduction)")
    print(f"  [OKX Code {OKX_CODE}] 20% Auto Rebate:")
    print(f"    -> Perp Fee Saved/Yr  : +${res['perp_okx_saved']:,.2f} (~¥{res['perp_okx_saved_cny']:,.0f})")
    print(f"    -> Spot Maker Saved   : +${res['spot_okx_maker_saved']:,.2f}")
    print(f"  [Web3 Wallets for Existing Accounts] Binance: {BINANCE_WALLET_CODE} | OKX: {OKX_WALLET_CODE}")

    if args.alpha_balance > 0 or args.alpha_daily_buy > 0:
        ap = calc_alpha_points(args.alpha_balance, args.alpha_daily_buy, args.alpha_multiplier)
        print("-" * 68)
        print("  [Binance Alpha 15-Day Rolling Points Simulation]")
        print(f"    -> Daily Output       : {ap['daily_total']} pts/day (Balance {ap['bal_pts']} + Volume {ap['vol_pts']})")
        print(f"    -> 15-Day Net Total   : {ap['net_15d']} pts")
        print(f"    -> Next +1 Pt Step At : ${ap['next_tier_actual']:,.2f} daily buy")
        print(f"    -> 15-Day Est. Wear   : ${ap['wear_std']:.2f} bare -> ${ap['wear_discounted']:.2f} w/ fee rebates")
    print("=" * 68)


if __name__ == "__main__":
    main()
