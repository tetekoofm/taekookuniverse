from datetime import date, datetime, timedelta
from urllib.parse import parse_qs, urlparse
from zoneinfo import ZoneInfo
from models import BackgroundMusic, Banner

from zoneinfo import ZoneInfo

TIMEZONE = ZoneInfo("Asia/Seoul")

# TIMEZONE = ZoneInfo("America/New_York")

def get_landing(section):
    landings = {
        "guide": {
            "meta_title": "Fan Support Guide Library | TaeKook Universe",
            "meta_description": "A library of fan guides to support Taehyung and Jung Kook: buying, voting, streaming, Shazam, radio, reporting, donations and brand reputation.",
            "og_description": "Explore The Support Hall: step-by-step fan guides on buying, voting, streaming, Shazam, radio, reporting, donations, and brand reputation for Taehyung and Jung Kook.",
            "eyebrow": "✦ WELCOME TO THE GUIDE LIBRARY ✦",
            "heading": "The Support Hall",
            "description": [
                "A collection of guides created to help fans support Taehyung and Jung Kook.",
                "Choose a guide, learn at your own pace, and contribute in the ways that feel right for you."
            ],
            "card_action": "Open Guide",
            "card_number": "GUIDE",
            "cards": [
                {"url": "/buying", "icon": "💿", "title": "Music Buying", "number": "01", "description": "Learn where and how to purchase music through official platforms and understand chart contributions."},
                {"url": "/voting", "icon": "🗳️", "title": "Fan Voting", "number": "02", "description": "Discover voting platforms, schedules, registration steps, and strategies to help them achieve milestones."},
                {"url": "/streaming", "icon": "🎧", "title": "Music Streaming", "number": "03", "description": "Learn the correct way to stream their music, create effective playlists, and support chart performance."},
                {"url": "/shazam", "icon": "🔎", "title": "Shazam", "number": "04", "description": "Learn how Shazam works and how to maximize song detections."},
                {"url": "/radio", "icon": "🎙️", "title": "Radio Promo", "number": "05", "description": "Increase radio visibility through requests, station information, templates, and best practices."},
                {"url": "/reporting", "icon": "🚨", "title": "Reporting", "number": "06", "description": "Learn how to report harmful content and help protect their online presence."},
                {"url": "/donations", "icon": "❤️", "title": "Donations", "number": "07", "description": "Support fan projects, streaming goals, advertisements, and charity initiatives."},
                {"url": "/brandreputation", "icon": "✨", "title": "Brand Reputation", "number": "08", "description": "Explore Taehyung and Jung Kook's brand reputation rankings, recognition, and global influence."}
            ]
        },

        "features": {
            "meta_title": "TaeKook Features | TaeKook Universe",
            "meta_description": "Explore TaeKook features, upcoming appearances, news coverage, and brand ambassador updates.",
            "og_description": "Stay updated with Taehyung and Jung Kook's upcoming activities, news coverage, and brand ambassador features.",
            "eyebrow": "✦ EXPLORE TAEKOOK ✦",
            "heading": "The Spotlight",
            "description": [
                "Discover the latest features and highlights of Taehyung and Jung Kook.",
                "Explore upcoming activities, news coverage, and their brand ambassador journey."
            ],
            "card_action": "Explore",
            "card_number": "FEATURE",
            "cards": [
                {
                    "url": "/upcoming",
                    "icon": "📅",
                    "title": "Upcoming",
                    "number": "01",
                    "description": "Keep track of upcoming appearances, releases, events, and activities."
                },
                {
                    "url": "/inthenews",
                    "icon": "📰",
                    "title": "In the News",
                    "number": "02",
                    "description": "Explore news articles, interviews, features, and media coverage."
                },
                {
                    "url": "/brandambassador",
                    "icon": "✨",
                    "title": "Brand Ambassador",
                    "number": "03",
                    "description": "Discover their brand partnerships, campaigns, and ambassador activities."
                }
            ]
        },

        'vibe': {
            'meta_title': 'TaeKook Vibe | Discography, Lyrics & TKU Radio',
            'meta_description': 'Explore the music of Taehyung and Jung Kook through their discography, learn the lyrics, and enjoy TKU Radio.',
            'og_description': 'Discover TaeKook music, lyrics, discography and TKU Radio.',
            'eyebrow': '✦ FEEL THE MUSIC ✦',
            'heading': 'The Vibe',
            'description': [
                'Every song tells a story, every lyric carries a feeling, and every melody brings us closer.',
                'Explore the music, learn the words, and tune in to the sounds of TaeKook.'
            ],
            'card_action': 'Explore',
            'card_number': 'VIBE',
            'cards': [
                {
                    'url': '/discography',
                    'icon': '🎵',
                    'title': 'Discography',
                    'number': '01',
                    'description': 'Explore the music and releases of Taehyung and Jung Kook.'
                },
                {
                    'url': '/learnthelyrics',
                    'icon': '📖',
                    'title': 'Learn the Lyrics',
                    'number': '02',
                    'description': 'Discover the meaning behind the lyrics, one song at a time.'
                },
                {
                    'url': '/tkuradio',
                    'icon': '🎧',
                    'title': 'TKU Radio',
                    'number': '03',
                    'description': 'Tune in and enjoy music collections curated by TaeKook Universe.'
                }
            ]
        },
        "projects": {
            "meta_title": "TaeKook Projects & Fan Events | TaeKook Universe",
            "meta_description": "Explore fan projects, celebrations, events, and meaningful initiatives supporting Taehyung and Jung Kook.",
            "og_description": "Discover TaeKook fan projects and events, bringing fans together through celebrations and meaningful initiatives.",
            "eyebrow": "✦ MADE WITH LOVE, UNITED BY TAEKOOK ✦",
            "heading": "The Project Hub",
            "description": [
                "Turning our love for TaeKook into meaningful projects, celebrations, and acts of kindness.",
                "Discover the initiatives, events, and projects that bring our community together."
            ],
            "card_action": "Explore",
            "card_number": "PROJECT",
            "cards": [
                {
                    "url": "/fanprojects",
                    "icon": "💜",
                    "title": "Fan Projects",
                    "number": "01",
                    "description": "Explore fan-led projects, birthday celebrations, advertisements, and initiatives supporting Taehyung and Jung Kook."
                },
                {
                    "url": "/fanevents",
                    "icon": "🎉",
                    "title": "Fan Events",
                    "number": "02",
                    "description": "Discover fan-organized events, celebrations, and opportunities to participate in the TaeKook community."
                }
            ]
        },
        "tkuworld": {
            "meta_title": "Explore TaeKook Universe | TKU World",
            "meta_description": "Explore the TaeKook Universe Theme Park, TK Memories, and Español Hub, celebrating Taehyung and Jung Kook.",
            "og_description": "Step into TKU World and explore experiences, memories, and fan spaces celebrating TaeKook.",
            "eyebrow": "✦ WELCOME TO OUR UNIVERSE ✦",
            "heading": "Explore TKU World",
            "description": [
                "A universe built around the moments, memories, and creativity that bring TaeKook fans together.",
                "Explore our virtual Theme Park, revisit special memories, and discover our connection with TK Mexico."
            ],
            "card_action": "Explore",
            "card_number": "WORLD",
            "cards": [
                {
                    "url": "/themepark",
                    "icon": "🎡",
                    "title": "Theme Park",
                    "number": "01",
                    "description": "Step into the TaeKook Universe Theme Park and explore its themed zones, games, and experiences."
                },
                {
                    "url": "/memories",
                    "icon": "💜",
                    "title": "TK Memories",
                    "number": "02",
                    "description": "Revisit special TaeKook moments and memories collected by our community."
                },
                {
                    "url": "https://taekook.bimoribox.com/",
                    "icon": "🌎",
                    "title": "Español Hub",
                    "number": "03",
                    "description": "Visit the independent Spanish-language hub maintained by TK Mexico."
                }
            ]
        },

        "community": {
            "meta_title": "TaeKook Community | TaeKook Universe",
            "meta_description": "Explore the TaeKook community through fanbases, fan letters, and spaces celebrating diversity and inclusion.",
            "og_description": "Connect with the TaeKook community through fanbases, heartfelt fan letters, and Pride.",
            "eyebrow": "✦ TOGETHER, WE MAKE THIS UNIVERSE ✦",
            "heading": "The Community",
            "description": [
                "A space for the people, connections, and voices that make our TaeKook community special.",
                "Discover fanbases, share heartfelt messages, and celebrate a community built on love and respect."
            ],
            "card_action": "Explore",
            "card_number": "COMMUNITY",
            "cards": [
                {
                    "url": "/fanbases",
                    "icon": "🌍",
                    "title": "Fanbases",
                    "number": "01",
                    "description": "Discover fanbases supporting Taehyung and Jung Kook around the world."
                },
                {
                    "url": "/fanletters",
                    "icon": "💌",
                    "title": "Fan Letters",
                    "number": "02",
                    "description": "Read heartfelt messages and letters shared by fellow fans."
                },
                {
                    "url": "/pride",
                    "icon": "💜",
                    "title": "Pride",
                    "number": "03",
                    "description": "Explore our space celebrating diversity, inclusion, and love."
                }
            ]
        },
    }

    return landings.get(section)
    
def extract_youtube_id(url):
    if not url:
        return None

    if "youtu.be" in url:
        return url.split("/")[-1].split("?")[0]

    if "youtube.com" in url:
        if "v=" in url:
            return url.split("v=")[1].split("&")[0]

        if "/embed/" in url:
            return url.split("/embed/")[1].split("?")[0]

        if "/shorts/" in url:
            return url.split("/shorts/")[1].split("?")[0]

        query = parse_qs(urlparse(url).query)
        return query.get("v", [None])[0]

    return None


def get_page_music(page_name):
    music = BackgroundMusic.query.filter_by(page_name=page_name).first()

    return (
        music.file_name if music else "default.mp3",
        music.song_name if music else "Default Song",
    )


def get_banners(subpage):
    return Banner.query.filter_by(subpage=subpage, active=True).all()


def get_ordinal(number):
    if 10 <= number % 100 <= 20:
        suffix = "TH"
    else:
        suffix = {
            1: "ST",
            2: "ND",
            3: "RD",
        }.get(number % 10, "TH")

    return f"{number}{suffix}"


def _resolve_annual_date(month, day, year):
    try:
        return date(year, month, day)
    except ValueError:
        if month == 2 and day == 29:
            return date(year, 2, 28)
        raise


def get_celebration_display(celebration, now=None):
    """
    Return celebration data when the celebration is either:
    - tomorrow (countdown)
    - today (celebration)

    All celebration timing is based on US Eastern Time.
    Return None on all other days.
    """
    if not celebration:
        return None

    if now is None:
        now = datetime.now(TIMEZONE)
    elif now.tzinfo is None:
        now = now.replace(tzinfo=TIMEZONE)
    else:
        now = now.astimezone(TIMEZONE)

    today = now.date()

    celebration_date = _resolve_annual_date(
        celebration.date.month,
        celebration.date.day,
        today.year,
    )

    if celebration_date < today:
        celebration_date = _resolve_annual_date(
            celebration.date.month,
            celebration.date.day,
            today.year + 1,
        )

    day_before = celebration_date - timedelta(days=1)

    years = celebration_date.year - celebration.date.year
    ordinal = get_ordinal(years)
    celebration_type = (celebration.type or "").lower()

    title = celebration.title
    title_first = None
    title_second = None

    if celebration_type == "birthday":
        title = celebration.title.replace(
            "Happy Birthday,",
            f"Happy {ordinal} Birthday,",
        ).upper()

        if "," in title:
            title_first, title_second = title.rsplit(",", 1)
            title_first = f"{title_first},"
            title_second = title_second.strip()
        else:
            title_first = title
            title_second = ""

        if title_second and not title_second.endswith("!"):
            title_second += "!"

    elif celebration_type == "anniversary":
        title = f"✦ HAPPY {ordinal} ANNIVERSARY, TETEKOOFM! ✦"

    if today == day_before:
        status = "countdown"
        target_dt = datetime.combine(
            celebration_date,
            datetime.min.time(),
            tzinfo=TIMEZONE,
        )
    elif today == celebration_date:
        status = "celebration"
        target_dt = datetime.combine(
            celebration_date + timedelta(days=1),
            datetime.min.time(),
            tzinfo=TIMEZONE,
        )
    else:
        return None

    return {
        "status": status,
        "title": title,
        "title_first": title_first,
        "title_second": title_second,
        "message": celebration.message,
        "image_key": celebration.image,
        "confetti": celebration.confetti,
        "type": celebration.type,
        "target": target_dt.isoformat(),
    }