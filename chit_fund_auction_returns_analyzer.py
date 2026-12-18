"""Chit Fund Auction Returns Analyzer - stdlib only."""
from dataclasses import dataclass, field

@dataclass
class ChitFund:
    members: int
    monthly_installment: float
    commission_pct: float = 5.0   # foreman commission on chit value

    @property
    def chit_value(self):
        return self.members * self.monthly_installment

    def simulate(self, discounts):
        """discounts: list of winning bid discount % per month (len <= members)."""
        rows = []
        total_dividend = 0.0
        for month, disc_pct in enumerate(discounts, start=1):
            discount = self.chit_value * disc_pct / 100.0
            commission = self.chit_value * self.commission_pct / 100.0
            prize = self.chit_value - discount
            dividend_pool = max(0.0, discount - commission)
            dividend_each = dividend_pool / self.members
            total_dividend += dividend_each
            rows.append({"month": month, "discount_pct": disc_pct, "prize": round(prize, 2),
                         "dividend_each": round(dividend_each, 2),
                         "net_installment": round(self.monthly_installment - dividend_each, 2)})
        return rows, round(total_dividend, 2)

    def member_outcome(self, discounts, prize_month):
        rows, total_dividend = self.simulate(discounts)
        paid = sum(r["net_installment"] for r in rows)
        prize = rows[prize_month - 1]["prize"] if prize_month <= len(rows) else 0
        # Member keeps paying after taking prize; total paid over full term:
        full_paid = paid + self.monthly_installment * (self.members - len(rows))
        gain = prize - full_paid
        years = self.members / 12.0
        # Simple annualised return on average balance approximation.
        avg_balance = full_paid / 2
        annualised = (gain / avg_balance / years * 100) if avg_balance and years else 0
        return {"prize_month": prize_month, "prize": prize, "total_paid_net": round(full_paid, 2),
                "gain": round(gain, 2), "approx_annualised_pct": round(annualised, 2),
                "total_dividend": total_dividend}

def rd_maturity(monthly, annual_rate, months):
    r = annual_rate / 1200.0
    return round(monthly * (((1 + r) ** months - 1) / r) * (1 + r), 2) if r else monthly * months

def demo():
    fund = ChitFund(members=20, monthly_installment=10000)
    discounts = [32, 30, 28, 27, 25, 24, 22, 21, 20, 18, 17, 16, 15, 14, 12, 11, 10, 8, 6, 5]
    rows, total_div = fund.simulate(discounts)
    print(f"Chit value Rs{fund.chit_value:,.0f}, {fund.members} members x Rs{fund.monthly_installment:,.0f}")
    for r in rows[:5] + rows[-2:]:
        print(f"  Month {r['month']:2d}: discount {r['discount_pct']:4.1f}% prize Rs{r['prize']:>9,.0f} "
              f"dividend Rs{r['dividend_each']:>7,.0f} net pay Rs{r['net_installment']:,.0f}")
    print(f"Total dividend per member over term: Rs{total_div:,.0f}")
    for m in (2, 10, 20):
        o = fund.member_outcome(discounts, m)
        print(f"Prize in month {m:2d}: prize Rs{o['prize']:,.0f}, net paid Rs{o['total_paid_net']:,.0f}, "
              f"gain Rs{o['gain']:,.0f} (~{o['approx_annualised_pct']}% p.a. approx)")
    print(f"\nSame Rs10,000/month in RD at 6.5% for 20 months: Rs{rd_maturity(10000, 6.5, 20):,.0f}")
    print("Early prize = cheap loan; late prize = forced saving with dividend.")


# --- Extra utilities (usable when importing this module) ---

def format_inr(amount):
    """Format a number in Indian style, e.g. 1234567 -> Rs12,34,567."""
    sign = "-" if amount < 0 else ""
    whole = str(int(abs(round(amount))))
    if len(whole) <= 3:
        grouped = whole
    else:
        head, tail = whole[:-3], whole[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:])
            head = head[:-2]
        if head:
            parts.insert(0, head)
        grouped = ",".join(parts + [tail])
    return f"{sign}Rs{grouped}"

def pct(part, whole, decimals=1):
    """Safe percentage helper that never divides by zero."""
    if not whole:
        return 0.0
    return round(part / whole * 100, decimals)

def clamp(value, low, high):
    """Keep a value inside an inclusive range."""
    return max(low, min(high, value))

def bar(value, maximum, width=24):
    """Small ASCII bar for terminal reports."""
    if maximum <= 0:
        return ""
    filled = int(clamp(value / maximum, 0, 1) * width)
    return "#" * filled + "-" * (width - filled)

def validate_positive(**values):
    """Raise ValueError listing any non-positive numeric inputs."""
    bad = [name for name, v in values.items() if isinstance(v, (int, float)) and v < 0]
    if bad:
        raise ValueError("Negative values not allowed: " + ", ".join(bad))
    return True

if __name__ == "__main__":
    demo()
