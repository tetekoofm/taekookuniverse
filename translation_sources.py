
from models import RecentUpdate


def get_home_translation_sources():
    """Collect English source strings for the Home Recent Updates section."""

    sources = {
        "home.recent_updates.kicker": "✦ FRESH FROM THE UNIVERSE",
        "home.recent_updates.heading": "Recently Added to TKU",
        "home.recent_updates.description": "Discover what's new across TaeKook Universe.",
        "home.recent_updates.explore": "Explore",

        # Home Hero
        "home.hero.eyebrow": "✦ OUR SAFE PLACE",
        "home.hero.welcome": "Welcome",
        "home.hero.to_the": "to the",
        "home.hero.description": "A fanpage celebrating Kim Taehyung and Jeon Jung Kook, and everything that makes their story unforgettable. Follow their incredible journey from debut to today!",
        "home.hero.enter": "Enter The Universe ✦",
        "home.hero.discography": "Explore TK Discography",
        "home.hero.meet_tae": "Meet Tae",
        "home.hero.meet_koo": "Meet Koo",

        # Home Celebrations
        "home.celebration.tomorrow": "✦ TOMORROW IN THE UNIVERSE ✦",
        "home.celebration.today": "✦ TODAY'S CELEBRATION ✦",
        "home.celebration.countdown_label": "The celebration begins in",
        "home.celebration.days": "DAYS",
        "home.celebration.hours": "HOURS",
        "home.celebration.minutes": "MINUTES",
        "home.celebration.seconds": "SECONDS",
        "home.celebration.ends_label": "Celebration ends in",

        # Picture of the Day
        "home.potd.kicker": "✦ TODAY'S FEATURE",
        "home.potd.heading": "Picture of the Day",
        "home.potd.description": "One moment. One memory.",
        "home.potd.alt": "TaeKook Universe Picture of the Day",

        # Universe Navigator
        "home.navigator.kicker": "✦ DISCOVER",
        "home.navigator.heading": "Your Favorite Corner",
        "home.navigator.description": "Choose your path through the universe.",

        "home.navigator.funtime.title": "FunTime",
        "home.navigator.funtime.description": "Play games, take on challenges and explore the fun side of TKU.",

        "home.navigator.rhythm.title": "Rhythm of TaeKook",
        "home.navigator.rhythm.description": "Music, playlists, performances and their sonic universe.",

        "home.navigator.kitchen.title": "Kookie's Golden Kitchen",
        "home.navigator.kitchen.description": "Discover delicious moments and explore the fun world of food with Kookie.",

        "home.navigator.ambassadorship.title": "Ambassadorship",
        "home.navigator.ambassadorship.description": "The brands, campaigns and worlds they represent.",

        "home.navigator.projects.title": "Projects",
        "home.navigator.projects.description": "Fan projects and celebrations created with love.",

        "home.navigator.postbox.title": "TaeKook Postbox",
        "home.navigator.postbox.description": "A little corner for heartfelt messages and love from the fan community.",

        # Home Closing CTA
        "home.closing.kicker": "✦ ALWAYS UNITED",
        "home.closing.title_first": "Two Stars.",
        "home.closing.title_second": "One Universe.",
        "home.closing.description": "Find meaningful ways to support TaeKook, from streaming and voting to music, fan initiatives and more.",
        "home.closing.button": "Enter the Guide ↗",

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


def get_navigation_translation_sources():
    """Collect English source strings for shared navigation and footer."""

    return {
        "nav.home": "Home",
        "nav.features": "Features",
        "nav.upcoming": "Upcoming",
        "nav.in_the_news": "In The News",
        "nav.ambassadorship": "Ambassadorship",
        "nav.recaps": "Recaps",
        "nav.vibe": "Vibe",
        "nav.discography": "Discography",
        "nav.learn_lyrics": "Learn The Lyrics",
        "nav.tku_radio": "TKU Radio",
        "nav.guide": "Guide",
        "nav.buying": "Buying",
        "nav.voting": "Voting",
        "nav.streaming": "Streaming",
        "nav.shazam": "Shazam",
        "nav.radio": "Radio",
        "nav.reporting": "Reporting",
        "nav.donations": "Donations",
        "nav.brand_reputation": "Brand Reputation",
        "nav.projects": "Projects",
        "nav.fan_projects": "Fan Projects",
        "nav.fan_events": "Fan Events",
        "nav.tku_world": "TKU World",
        "nav.theme_park": "Theme Park",
        "nav.tk_memories": "TK Memories",
        "nav.community": "Community",
        "nav.fanbases": "Fanbases",
        "nav.fan_letters": "Fan Letters",
        "nav.pride": "Pride",
        "nav.install_app": "Install TaeKook Universe",
        "nav.support_kofi": "Support on Ko-fi",
        "nav.choose_language": "Choose website language",
        "nav.website_languages": "Website languages",
        "footer.meet_tae": "🐻 Meet Tae 🐯",
        "footer.meet_koo": "🐰 Meet Koo 🐰",
        "footer.contact": "Contact Us",
        "footer.terms": "Terms and Conditions",
        "footer.copyright": "© 2025 - 2026 TaeKook Universe. All rights reserved.",
    }
