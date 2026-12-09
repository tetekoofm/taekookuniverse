from datetime import date, datetime, timedelta
from urllib.parse import parse_qs, urlparse
from zoneinfo import ZoneInfo
from models import BackgroundMusic, Banner

EASTERN_TZ = ZoneInfo("America/New_York")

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
        now = datetime.now(EASTERN_TZ)
    elif now.tzinfo is None:
        now = now.replace(tzinfo=EASTERN_TZ)
    else:
        now = now.astimezone(EASTERN_TZ)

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
            tzinfo=EASTERN_TZ,
        )
    elif today == celebration_date:
        status = "celebration"
        target_dt = datetime.combine(
            celebration_date + timedelta(days=1),
            datetime.min.time(),
            tzinfo=EASTERN_TZ,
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