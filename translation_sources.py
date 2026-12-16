
from models import RecentUpdate


def get_home_translation_sources():
    """Collect English source strings for the Home Recent Updates section."""

    sources = {
        "home.recent_updates.kicker": "✦ FRESH FROM THE UNIVERSE",
        "home.recent_updates.heading": "Recently Added to TKU",
        "home.recent_updates.description": "Discover what's new across TaeKook Universe.",
        "home.recent_updates.explore": "Explore",
    }

    recent_updates = RecentUpdate.query.filter_by(
        active=True
    ).all()

    for update in recent_updates:
        prefix = f"recent_update.{update.id}"

        sources[f"{prefix}.category"] = update.category
        sources[f"{prefix}.title"] = update.title
        sources[f"{prefix}.description"] = update.description

    return sources
