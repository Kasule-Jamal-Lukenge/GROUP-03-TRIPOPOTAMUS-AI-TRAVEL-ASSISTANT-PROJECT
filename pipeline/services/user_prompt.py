from typing import List
from pipeline.models import TravelPackage


def prompt_user_choice(
    within: List[TravelPackage],
    over: List[TravelPackage],
    budget: float,
) -> TravelPackage | None:
    """
    If no packages are within budget, inform the user and exit.
    Otherwise, let them pick within-budget or over-budget packages.
    """

    # ── No packages within budget ──────────────────────────────────────────
    if not within:
        print("\n❌ Oops! Sorry, there are no packages within your budget.")
        cheapest = min(over, key=lambda p: p.total_cost) if over else None
        if cheapest:
            print(f"   The cheapest available package is the [{cheapest.tier.upper()}] at ${cheapest.total_cost:.0f}.")
            print(f"   You would need to increase your budget by ${cheapest.total_cost - budget:.0f} to afford it.")
        return None

    # ── Packages exist within budget ───────────────────────────────────────
    print("\nWould you like to:")
    print("  1. Choose from the recommended packages (within your budget)")
    print("  2. Explore a package outside your budget")

    while True:
        choice = input("\nEnter 1 or 2: ").strip()
        if choice in ("1", "2"):
            break
        print("  Please enter 1 or 2.")

    if choice == "2":
        if not over:
            print("\n  All available packages are within your budget — lucky you!")
            pool = within
        else:
            print("\n⚠️  Heads up! These packages exceed your budget.")
            print("   You may need to increase your budget to book one of these.\n")
            pool = over
    else:
        pool = within

    print(f"Available tiers: {', '.join(p.tier for p in pool)}")
    tier_map = {p.tier: p for p in pool}

    while True:
        tier = input("Enter tier (cheap / medium / luxury): ").strip().lower()
        if tier in tier_map:
            return tier_map[tier]
        print(f"  Please choose one of: {', '.join(tier_map.keys())}")