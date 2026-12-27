#!/usr/bin/env python3
"""
Zero-dependency CLI calculator for Binance & OKX real trading fees,
Convert hidden OTC spread comparison, Cash-and-Carry funding breakeven days,
and 15-day rolling Binance Alpha Points.

Usage examples:
  python3 calc_fees.py --margin 1000 --leverage 10 --trades-per-month 15
  python3 calc_fees.py --swap-usdt 1000 --spot-mid 95000 --convert-quote 95285
  python3 calc_fees.py --hedge-usdt 10000 --funding-8h-pct 0.01
  python3 calc_fees.py --alpha-balance 1500 --alpha-daily-buy 2060
"""

from __future__ import annotations
import argparse
import math

BINANCE_CODE = "BNBTOMOON"       # 20% Spot rebate + 25% Futures reduction
BINANCE_WALLET_CODE = "QPEL92IO" # 10% Binance Web3 Wallet fee discount
OKX_CODE = "2916321491"          # 20% OKX Spot & Derivatives discount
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


def calc_convert_vs_spot(
    swap_usdt: float,
    spot_mid_price: float,
    convert_buy_quote: float,
) -> dict[str, float]:
    """Compare '0-fee' Convert embedded OTC buy spread against Spot order-book fees."""
    spread_pct = ((convert_buy_quote - spot_mid_price) / spot_mid_price) * 100.0
    coins_at_mid = swap_usdt / spot_mid_price
    coins_via_convert = swap_usdt / convert_buy_quote
    convert_implicit_cost_usdt = (coins_at_mid - coins_via_convert) * spot_mid_price

    spot_bare_fee = swap_usdt * 0.0010        # 0.100% VIP 0 bare
    spot_okx_maker_fee = swap_usdt * 0.00064  # 0.080% * 0.80 (20% rebate)
    spot_binance_opt_fee = swap_usdt * 0.0006 # 0.100% * 0.80 * 0.75 (20% rebate + 25% BNB)

    return {
        "spread_pct": spread_pct,
        "convert_implicit_cost_usdt": convert_implicit_cost_usdt,
        "spot_bare_fee": spot_bare_fee,
        "spot_okx_maker_fee": spot_okx_maker_fee,
        "spot_binance_opt_fee": spot_binance_opt_fee,
        "extra_paid_vs_binance_spot": convert_implicit_cost_usdt - spot_binance_opt_fee,
    }


def calc_cash_and_carry_breakeven(
    hedge_usdt: float,
    funding_8h_pct: float,
    intervals_per_day: int = 3,
) -> dict[str, float]:
    """
    4-leg delta-neutral hedge (Buy Spot + Short 1x USDT Perp -> Sell Spot + Close Perp).
    Computes total round-trip commission drag and required positive funding intervals to break even.
    """
    # 4-leg round-trip percentage cost on 1x notional hedge_usdt
    bare_taker_pct = (0.10 * 2) + (0.05 * 2)                 # 0.300%
    binance_disc_taker_pct = (0.060 * 2) + (0.0375 * 2)      # 0.195% (Spot 20%+BNB, Perp 25% off)
    binance_disc_maker_pct = (0.060 * 2) + (0.0150 * 2)      # 0.150%
    okx_disc_maker_pct = (0.064 * 2) + (0.0160 * 2)          # 0.160% (OKX 20% off Maker)

    eff_rate = max(abs(funding_8h_pct), 1e-6)
    apr_pct = funding_8h_pct * intervals_per_day * 365.0

    def settlements_and_days(cost_pct: float) -> tuple[int, float]:
        n = math.ceil(round(cost_pct / eff_rate, 9))
        return n, n / float(intervals_per_day)

    bare_n, bare_days = settlements_and_days(bare_taker_pct)
    bn_taker_n, bn_taker_days = settlements_and_days(binance_disc_taker_pct)
    bn_maker_n, bn_maker_days = settlements_and_days(binance_disc_maker_pct)
    okx_maker_n, okx_maker_days = settlements_and_days(okx_disc_maker_pct)

    return {
        "apr_pct": apr_pct,
        "bare_cost_usd": hedge_usdt * (bare_taker_pct / 100.0),
        "bare_settlements": bare_n,
        "bare_days": bare_days,
        "bn_taker_cost_usd": hedge_usdt * (binance_disc_taker_pct / 100.0),
        "bn_taker_settlements": bn_taker_n,
        "bn_taker_days": bn_taker_days,
        "bn_maker_cost_usd": hedge_usdt * (binance_disc_maker_pct / 100.0),
        "bn_maker_settlements": bn_maker_n,
        "bn_maker_days": bn_maker_days,
        "okx_maker_cost_usd": hedge_usdt * (okx_disc_maker_pct / 100.0),
        "okx_maker_settlements": okx_maker_n,
        "okx_maker_days": okx_maker_days,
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
    parser = argparse.ArgumentParser(description="Binance & OKX Trading Cost, Convert Spread & Funding Breakeven CLI")
    parser.add_argument("--margin", type=float, default=1000.0, help="Margin / capital per trade in USDT")
    parser.add_argument("--leverage", type=float, default=10.0, help="Futures leverage (1-125)")
    parser.add_argument("--trades-per-month", type=int, default=15, help="Round-trip trades per month")
    parser.add_argument("--swap-usdt", type=float, default=0.0, help="Optional: USDT size to test Convert vs Spot")
    parser.add_argument("--spot-mid", type=float, default=95000.0, help="Spot order-book mid price")
    parser.add_argument("--convert-quote", type=float, default=95285.0, help="Convert instant buy quote price")
    parser.add_argument("--hedge-usdt", type=float, default=0.0, help="Optional: Notional USDT for 1x Cash-and-Carry")
    parser.add_argument("--funding-8h-pct", type=float, default=0.01, help="8-hour funding rate in percent (e.g. 0.01 = 0.01%%)")
    parser.add_argument("--alpha-balance", type=float, default=0.0, help="Optional: Alpha eligible balance (USD)")
    parser.add_argument("--alpha-daily-buy", type=float, default=0.0, help="Optional: Daily Alpha token buy (USD)")
    parser.add_argument("--alpha-multiplier", type=int, default=1, choices=[1, 2, 4], help="Campaign multiplier")
    args = parser.parse_args()

    res = calc_annual_futures_and_spot(args.margin, args.leverage, args.trades_per_month)
    print("=" * 70)
    print("  Binance & OKX Annual Trading Fee Audit (VIP 0 / Regular Tier)")
    print("=" * 70)
    print(f"  Setup: ${args.margin:,.2f} margin x {args.leverage:g}x leverage | {args.trades_per_month} round-trips/mo")
    print(f"  Annual Leveraged Volume : ${res['annual_notional']:,.2f}")
    print(f"  0%-Rebate Bare Perp Fee : ${res['perp_bare_annual']:,.2f} / year")
    print("-" * 70)
    print(f"  [Binance Code {BINANCE_CODE}] 25% Perp + 20% Spot Off:")
    print(f"    -> Perp Fee Saved/Yr  : +${res['perp_binance_saved']:,.2f} (~¥{res['perp_binance_saved_cny']:,.0f})")
    print(f"    -> Spot Fee Saved/Yr  : +${res['spot_binance_saved']:,.2f} (w/ BNB 25% deduction)")
    print(f"  [OKX Code {OKX_CODE}] 20% Auto Rebate:")
    print(f"    -> Perp Fee Saved/Yr  : +${res['perp_okx_saved']:,.2f} (~¥{res['perp_okx_saved_cny']:,.0f})")
    print(f"    -> Spot Maker Saved   : +${res['spot_okx_maker_saved']:,.2f}")
    print(f"  [Web3 Wallets for Existing Accounts] Binance: {BINANCE_WALLET_CODE} | OKX: {OKX_WALLET_CODE}")

    if args.swap_usdt > 0:
        cv = calc_convert_vs_spot(args.swap_usdt, args.spot_mid, args.convert_quote)
        print("-" * 70)
        print(f"  [Convert '0-Fee' OTC Quote vs. Spot Order Book on ${args.swap_usdt:,.2f}]")
        print(f"    -> Embedded OTC Spread : {cv['spread_pct']:.3f}% (Mid ${args.spot_mid:,.2f} vs Quote ${args.convert_quote:,.2f})")
        print(f"    -> Convert Hidden Cost : ${cv['convert_implicit_cost_usdt']:.2f}")
        print(f"    -> Bare Spot (0.100%)  : ${cv['spot_bare_fee']:.2f}")
        print(f"    -> OKX Maker (0.064%)  : ${cv['spot_okx_maker_fee']:.2f}")
        print(f"    -> Binance Opt (0.060%): ${cv['spot_binance_opt_fee']:.2f} (Convert overpays +${cv['extra_paid_vs_binance_spot']:.2f})")

    if args.hedge_usdt > 0:
        cc = calc_cash_and_carry_breakeven(args.hedge_usdt, args.funding_8h_pct)
        print("-" * 70)
        print(f"  [Cash-and-Carry Breakeven: Buy Spot + 1x Perp Short on ${args.hedge_usdt:,.2f}]")
        print(f"    -> 8h Funding Rate     : {args.funding_8h_pct:.4f}% (~{cc['apr_pct']:.2f}% annualized)")
        print(f"    -> Bare Taker (0.300%) : ${cc['bare_cost_usd']:.2f} drag -> {cc['bare_settlements']} settlements ({cc['bare_days']:.1f} days)")
        print(f"    -> Binance Taker Disc. : ${cc['bn_taker_cost_usd']:.2f} drag -> {cc['bn_taker_settlements']} settlements ({cc['bn_taker_days']:.1f} days)")
        print(f"    -> Binance Maker Disc. : ${cc['bn_maker_cost_usd']:.2f} drag -> {cc['bn_maker_settlements']} settlements ({cc['bn_maker_days']:.1f} days)")
        print(f"    -> OKX Maker Disc.     : ${cc['okx_maker_cost_usd']:.2f} drag -> {cc['okx_maker_settlements']} settlements ({cc['okx_maker_days']:.1f} days)")

    if args.alpha_balance > 0 or args.alpha_daily_buy > 0:
        ap = calc_alpha_points(args.alpha_balance, args.alpha_daily_buy, args.alpha_multiplier)
        print("-" * 70)
        print("  [Binance Alpha 15-Day Rolling Points Simulation]")
        print(f"    -> Daily Output       : {ap['daily_total']} pts/day (Balance {ap['bal_pts']} + Volume {ap['vol_pts']})")
        print(f"    -> 15-Day Net Total   : {ap['net_15d']} pts")
        print(f"    -> Next +1 Pt Step At : ${ap['next_tier_actual']:,.2f} daily buy")
        print(f"    -> 15-Day Est. Wear   : ${ap['wear_std']:.2f} bare -> ${ap['wear_discounted']:.2f} w/ fee rebates")
    print("=" * 70)


if __name__ == "__main__":
    main()
