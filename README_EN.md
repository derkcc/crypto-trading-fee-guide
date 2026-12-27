# Binance & OKX Fee Rebate Codes, Real Fee Comparison & CLI Calculator (2027 Verified)

[中文完整指南 →](./README.md)

Traders who open exchange accounts directly without an auto-rebate invite code pay **100% bare headline commissions** on every fill. With `$1,000` margin at `10×` leverage (`$20,000` round-trip notional per trade), 15 round-trip trades per month cost **`$1,800/year`** (or **`$3,600/year`** at 1 trade/day) in standard `0.05%` taker fees alone.

Applying an official automatic kickback code during web registration locks in **20%–25% system-settled fee reductions** directly inside your exchange billing ledger—no manual Telegram middlemen required.

---

## 1. Direct Official Sign-Up Links & Maximum Auto-Rebate Codes (1-Step Activation)

> **Important Attribution Tip:** Always complete your 30-second email sign-up **in your mobile/desktop browser first** (confirming the referral code badge appears on the registration form) *before* logging into the iOS or Android App. Jumping straight to the App Store before registering often drops referral attribution.

### Exchange Main Account Codes (Spot + Futures Automatic Fee Reduction)

| Exchange | Official Referral Code | Verified Automatic Benefit | Direct Official Registration Link |
| :--- | :--- | :--- | :--- |
| **Binance** | **`BNBTOMOON`** | **20% Spot Fee Rebate + 25% Futures Fee Reduction** (stacks with 25% BNB Spot discount down to `0.06%`) | [Register on Binance w/ BNBTOMOON ↗](https://binance.com/register?ref=BNBTOMOON) |
| **OKX** | **`2916321491`** | **20% Automatic Spot, Perpetuals & Options Fee Discount** + Welcome Mystery Box | [Register on OKX w/ 2916321491 ↗](https://okx.com/join/2916321491) |

### Existing Users: Independent Web3 Wallet Fee-Discount Codes (Works on Old KYC Accounts)

Even if your Binance or OKX main exchange account was registered years ago without a code, **on-chain Web3 Wallets maintain separate referral bindings** that existing verified users can activate in 15 seconds:

| On-Chain Wallet | Wallet Code | Benefit for Existing & New Users | Direct Binding Link |
| :--- | :--- | :--- | :--- |
| **Binance Web3 Wallet** | **`QPEL92IO`** | **10% Off** on-chain wallet swap & Alpha trading service fees | [Bind QPEL92IO in Binance Wallet ↗](https://web3.binance.com/referral?ref=QPEL92IO) |
| **OKX Web3 Wallet** | **`DEREKCK`** | Eligible fee savings on OKX DEX aggregator & Meme swaps | [Bind DEREKCK in OKX Web3 Wallet ↗](https://web3.okx.com/join/DEREKCK) |

---

## 2. Binance vs. OKX Base & Discounted Fee Comparison (VIP 0 / Regular Tier)

| Market & Role | Exchange | Bare Headline Rate | Effective Rate w/ Code (+ BNB) | Cost per $10,000 Fill | Annual Savings (15 Round-Trips/Mo @ $10k) |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **Spot Maker** | **OKX** | `0.080%` | **`0.064%`** (`2916321491` -20%) | `$6.40` | **`$576 / yr`** |
| **Spot Taker** | **OKX** | `0.100%` | **`0.080%`** (`2916321491` -20%) | `$8.00` | **`$720 / yr`** |
| **Spot Maker / Taker** | **Binance** | `0.100%` | **`0.080%`** (`BNBTOMOON` -20%)<br>**`0.060%`** (+ 25% BNB deduction) | `$8.00`<br>**`$6.00`** | **`$720 – $1,440 / yr`** |
| **USDT Perps Maker** | **Binance / OKX** | `0.020%` | Binance **`0.015%`** (-25%)<br>OKX **`0.016%`** (-20%) | **`$1.50 – $1.60`** | **`$144 – $180 / yr`** |
| **USDT Perps Taker** | **Binance / OKX** | `0.050%` | Binance **`0.0375%`** (`BNBTOMOON` -25%)<br>OKX **`0.040%`** (`2916321491` -20%) | **`$3.75`**<br>`$4.00` | **`$360 – $450 / yr`** |

*(Regional schedules such as EEA or US entities differ; US residents must use separate locally compliant platforms rather than Binance.com. Rebates apply to eligible order-book commissions, not Convert OTC spreads, funding payments or blockchain withdrawal gas.)*

---

## 3. Open-Source Python CLI Fee & Alpha Points Calculator

Run [calc_fees.py](./calc_fees.py) locally with Python 3 (zero external dependencies) to compare bare commissions vs. discounted Spot/Futures fees and calculate 15-day rolling Binance Alpha Points tiers:

```bash
python3 calc_fees.py --margin 1000 --leverage 10 --trades-per-month 15
python3 calc_fees.py --alpha-balance 1500 --alpha-daily-buy 2060
```

Interactive browser versions (live Binance funding-rate arbitrage breakeven, `$50K+` liquidation feed, Convert hidden-spread checker) are also freely available at [Market Depth Lab](https://marketdepthlab.com/).
