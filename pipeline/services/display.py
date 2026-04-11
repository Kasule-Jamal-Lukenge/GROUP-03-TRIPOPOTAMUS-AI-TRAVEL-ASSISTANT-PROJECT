from typing import List
from pipeline.models import TravelPackage


def display_package(pkg: TravelPackage, budget: float) -> None:
    tag = "✅ Within budget" if pkg.within_budget else f"⚠️  Over budget by ${pkg.total_cost - budget:.0f}"
    print(f"\n  [{pkg.tier.upper()}]  Total: ${pkg.total_cost:.0f}  —  {tag}")
    print(f"  Hotel    : {pkg.hotel.hotel_name} — ${pkg.hotel.price_per_night}/night ({pkg.hotel.location})")
    print(f"  Activities:")
    for a in pkg.activities:
        price_str = "free" if a.price == 0 else f"${a.price:.0f}"
        print(f"    · {a.activity_name} ({price_str}, {a.duration_hours}h)")


def display_all_packages(
    within: List[TravelPackage],
    over: List[TravelPackage],
    budget: float,
) -> None:
    print("\n" + "=" * 60)
    print("  TRAVEL PACKAGES")
    print("=" * 60)

    print("\n── Recommended (within your budget) ──")
    if within:
        for pkg in within:
            display_package(pkg, budget)
    else:
        print("  No packages fall within your budget.")

    print("\n── Out of budget ──")
    if over:
        for pkg in over:
            display_package(pkg, budget)
    else:
        print("  All packages are within your budget.")

    print("\n" + "=" * 60)