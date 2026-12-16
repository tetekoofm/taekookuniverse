
import pandas as pd

from app import app
from extensions import db
from models import (
    BackgroundMusic, Banner, BrandAmbassador, BuyingGuide,
    Celebration, Discography, FanEvent, FanLetter, Fanbase,
    Highlights, InTheNews, Lyrics, Memory, MusicVideo,
    FanProject, Radio, RecentUpdate, Recap, Recipe, TKURadio,
    Upcoming, Vote,
)


# --------------------------------------------------
# GENERAL HELPERS
# --------------------------------------------------

def is_blank(value):
    if value is None:
        return True

    try:
        return bool(pd.isna(value))
    except (TypeError, ValueError):
        return False


def clean_str(value):
    if is_blank(value):
        return None

    value = str(value).strip()
    return value if value else None


def required(value, sheet, excel_row, column):
    value = clean_str(value)

    if value is None:
        raise ValueError(
            f"{sheet} - Excel row {excel_row}: "
            f"'{column}' is required but is empty."
        )

    return value


def clean_int(value, sheet=None, excel_row=None, column=None, default=None):
    if is_blank(value):
        return default

    try:
        number = float(value)

        if not number.is_integer():
            raise ValueError

        return int(number)

    except (ValueError, TypeError):
        raise ValueError(
            f"{sheet} - Excel row {excel_row}: "
            f"'{column}' must be a valid whole number. "
            f"Received: {value!r}"
        )


def clean_bool(value, sheet=None, excel_row=None, column=None, default=False):
    if is_blank(value):
        return default

    if isinstance(value, bool):
        return value

    value = str(value).strip().upper()

    true_values = {"TRUE", "YES", "1", "Y"}
    false_values = {"FALSE", "NO", "0", "N"}

    if value in true_values:
        return True

    if value in false_values:
        return False

    raise ValueError(
        f"{sheet} - Excel row {excel_row}: "
        f"'{column}' must be TRUE or FALSE. "
        f"Received: {value!r}"
    )


def clean_date(value, sheet=None, excel_row=None, column=None, as_str=False):
    if is_blank(value):
        return None

    parsed = pd.to_datetime(value, errors="coerce")

    if pd.isna(parsed):
        raise ValueError(
            f"{sheet} - Excel row {excel_row}: "
            f"'{column}' contains an invalid date: {value!r}"
        )

    if as_str:
        return parsed.strftime("%Y-%m-%d")

    return parsed.date()


def required_date(value, sheet, excel_row, column, as_str=False):
    result = clean_date(
        value,
        sheet=sheet,
        excel_row=excel_row,
        column=column,
        as_str=as_str,
    )

    if result is None:
        raise ValueError(
            f"{sheet} - Excel row {excel_row}: "
            f"'{column}' is required but is empty."
        )

    return result


def read_sheet(excel_file, sheet_name):
    try:
        df = pd.read_excel(excel_file, sheet_name=sheet_name)
    except ValueError as exc:
        raise ValueError(
            f"Could not find worksheet '{sheet_name}' in {excel_file}."
        ) from exc

    df.columns = df.columns.astype(str).str.strip()

    # Ignore completely empty spreadsheet rows.
    # Partially completed rows are NOT ignored.
    df = df.dropna(how="all")

    return df


def excel_rows(df):
    for index, row in df.iterrows():
        # Excel row 1 contains the column headings.
        yield index + 2, row


def check_duplicate(seen, key, sheet, excel_row, description):
    if key in seen:
        raise ValueError(
            f"{sheet} - Excel row {excel_row}: "
            f"duplicate {description}: {key!r}"
        )

    seen.add(key)


# --------------------------------------------------
# TKU RADIO
# --------------------------------------------------

def import_tkradio(excel_file):
    sheet = "TKURadio"
    df = read_sheet(excel_file, sheet)
    seen = set()

    for excel_row, row in excel_rows(df):
        song_id = clean_int(
            row.get("song_id"), sheet, excel_row, "song_id"
        )
        if song_id is None:
            raise ValueError(
                f"{sheet} - Excel row {excel_row}: "
                "'song_id' is required."
            )

        song_title = required(
            row.get("song_title"), sheet, excel_row, "song_title"
        )
        youtube_id = required(
            row.get("youtube_id"), sheet, excel_row, "youtube_id"
        )

        check_duplicate(
            seen, song_id, sheet, excel_row, "song_id"
        )

        db.session.add(
            TKURadio(
                song_id=song_id,
                song_title=song_title,
                youtube_url=clean_str(row.get("youtube_url")),
                youtube_id=youtube_id,
                artist=clean_str(row.get("artist")),
                album=clean_str(row.get("album")),
                playlist_group=clean_str(row.get("playlist_group")),
                track_type=clean_str(row.get("track_type")),
                cover_image=clean_str(row.get("cover_image")),
                description=clean_str(row.get("description")),
                published=clean_bool(
                    row.get("published"),
                    sheet, excel_row, "published", default=True
                ),
                notes=clean_str(row.get("notes")),
            )
        )

    print("TKU Radio rows loaded.")


# --------------------------------------------------
# BACKGROUND MUSIC
# --------------------------------------------------

def import_background_music(excel_file):
    sheet = "Background Music"
    df = read_sheet(excel_file, sheet)
    seen = set()

    for excel_row, row in excel_rows(df):
        page_name = required(
            row.get("page_name"), sheet, excel_row, "page_name"
        )

        check_duplicate(
            seen, page_name, sheet, excel_row, "page_name"
        )

        db.session.add(
            BackgroundMusic(
                page_name=page_name,
                song_name=clean_str(row.get("song_name")),
                file_name=clean_str(row.get("file_name")),
            )
        )

    print("Background Music rows loaded.")


# --------------------------------------------------
# LYRICS
# --------------------------------------------------

def import_lyrics(excel_file):
    sheet = "Lyrics"
    df = read_sheet(excel_file, sheet)

    for excel_row, row in excel_rows(df):
        song = required(row.get("Song"), sheet, excel_row, "Song")
        artist = clean_str(row.get("Artist"))

        db.session.add(
            Lyrics(
                artist=artist,
                cover=clean_str(row.get("Cover")),
                song=song,
                album=clean_str(row.get("Album")),
                lyrics=clean_str(row.get("Lyrics")),
                romanization=clean_str(row.get("Romanization")),
                translation=clean_str(row.get("Translation")),
                vocabulary=clean_str(row.get("Vocabulary")),
            )
        )

    print("Lyrics rows loaded.")


# --------------------------------------------------
# RECIPES
# --------------------------------------------------

def import_recipes(excel_file):
    sheet = "Recipes"
    df = read_sheet(excel_file, sheet)
    seen = set()

    for excel_row, row in excel_rows(df):
        recipe_name = required(
            row.get("recipe_name"), sheet, excel_row, "recipe_name"
        )
        category = required(
            row.get("category"), sheet, excel_row, "category"
        )

        check_duplicate(
            seen, recipe_name, sheet, excel_row, "recipe_name"
        )

        db.session.add(
            Recipe(
                recipe_name=recipe_name,
                category=category,
                difficulty=clean_str(row.get("difficulty")),
                cook_time=clean_str(row.get("cook_time")),
                date=clean_date(
                    row.get("date"), sheet, excel_row, "date"
                ),
                image=clean_str(row.get("image")),
                video=clean_str(row.get("video")),
                description=clean_str(row.get("description")),
                ingredients=clean_str(row.get("ingredients")),
                steps=clean_str(row.get("steps")),
                jk_corner=clean_str(row.get("jk_corner")),
                memory=clean_str(row.get("memory")),
                notes=clean_str(row.get("notes")),
                cultural_notes=clean_str(row.get("cultural_notes")),
                published=clean_bool(
                    row.get("published"),
                    sheet, excel_row, "published", default=False
                ),
            )
        )

    print("Recipe rows loaded.")


# --------------------------------------------------
# UPCOMING EVENTS
# --------------------------------------------------

def import_dated_events(excel_file, sheet_name, model_cls, label):
    df = read_sheet(excel_file, sheet_name)
    seen = set()

    for excel_row, row in excel_rows(df):
        event_date = required_date(
            row.get("date"), sheet_name, excel_row, "date", as_str=True
        )
        artist = required(
            row.get("artist"), sheet_name, excel_row, "artist"
        )
        title = required(
            row.get("title"), sheet_name, excel_row, "title"
        )

        key = (event_date, artist, title)
        check_duplicate(
            seen, key, sheet_name, excel_row, "date/artist/title"
        )

        db.session.add(
            model_cls(
                date=event_date,
                artist=artist,
                title=title,
                folder=clean_str(row.get("folder")),
                image=clean_str(row.get("image")),
                description=clean_str(row.get("description")),
            )
        )

    print(f"{label} rows loaded.")


# --------------------------------------------------
# RECAPS
# --------------------------------------------------

def import_recaps(excel_file):
    sheet = "Recap"
    df = read_sheet(excel_file, sheet)
    seen = set()

    for excel_row, row in excel_rows(df):
        recap_date = required_date(
            row.get("date"), sheet, excel_row, "date", as_str=True
        )
        title = required(
            row.get("title"), sheet, excel_row, "title"
        )
        video = required(
            row.get("filename"), sheet, excel_row, "filename"
        )

        key = (recap_date, title)
        check_duplicate(seen, key, sheet, excel_row, "date/title")

        db.session.add(
            Recap(
                date=recap_date,
                title=title,
                caption=clean_str(row.get("caption")),
                video=video,
            )
        )

    print("Recap rows loaded.")


# --------------------------------------------------
# MEMORIES
# --------------------------------------------------

def import_memories(excel_file):
    sheet = "Memory"
    df = read_sheet(excel_file, sheet)
    seen = set()

    for excel_row, row in excel_rows(df):
        mem_date = required_date(
            row.get("date"), sheet, excel_row, "date", as_str=True
        )
        artist = required(
            row.get("artist"), sheet, excel_row, "artist"
        )
        title = required(
            row.get("title"), sheet, excel_row, "title"
        )
        description = required(
            row.get("description"), sheet, excel_row, "description"
        )

        key = (mem_date, artist, title)
        check_duplicate(seen, key, sheet, excel_row, "date/artist/title")

        db.session.add(
            Memory(
                date=mem_date,
                artist=artist,
                title=title,
                description=description,
                image=clean_str(row.get("image")),
            )
        )

    print("Memory rows loaded.")


# --------------------------------------------------
# IN THE NEWS
# --------------------------------------------------

def import_in_the_news(excel_file):
    sheet = "In The News"
    df = read_sheet(excel_file, sheet)
    seen = set()

    for excel_row, row in excel_rows(df):
        news_date = required_date(
            row.get("date"), sheet, excel_row, "date", as_str=True
        )
        artist = required(
            row.get("artist"), sheet, excel_row, "artist"
        )
        title = required(
            row.get("title"), sheet, excel_row, "title"
        )
        image = required(
            row.get("image"), sheet, excel_row, "image"
        )

        key = (news_date, artist, title)
        check_duplicate(seen, key, sheet, excel_row, "date/artist/title")

        db.session.add(
            InTheNews(
                date=news_date,
                artist=artist,
                title=title,
                image=image,
                description=clean_str(row.get("description")),
                link=clean_str(row.get("link")),
            )
        )

    print("In The News rows loaded.")


# --------------------------------------------------
# DISCOGRAPHY
# --------------------------------------------------

def import_discography(excel_file):
    sheet = "Discography"
    df = read_sheet(excel_file, sheet)

    for excel_row, row in excel_rows(df):
        artist = required(
            row.get("artist"), sheet, excel_row, "artist"
        )
        image = required(
            row.get("image"), sheet, excel_row, "image"
        )
        album_name = required(
            row.get("album_name"), sheet, excel_row, "album_name"
        )
        song_name = required(
            row.get("song_name"), sheet, excel_row, "song_name"
        )
        release_date = required_date(
            row.get("release_date"), sheet, excel_row, "release_date"
        )
        duration = required(
            row.get("duration"), sheet, excel_row, "duration"
        )
        popular = clean_bool(
            row.get("popular"), sheet, excel_row, "popular", default=False
        )

        db.session.add(
            Discography(
                artist=artist,
                image=image,
                album_name=album_name,
                song_name=song_name,
                release_date=release_date,
                duration=duration,
                popular=popular,
                spotify_url=clean_str(row.get("spotify_url")),
                apple_music_url=clean_str(row.get("apple_music_url")),
                youtube_url=clean_str(row.get("youtube_url")),
                shazam_url=clean_str(row.get("shazam_url")),
                pandora_url=clean_str(row.get("pandora_url")),
                tidal_url=clean_str(row.get("tidal_url")),
            )
        )

    print("Discography rows loaded.")


# --------------------------------------------------
# MUSIC VIDEOS
# --------------------------------------------------

def import_music_videos(excel_file):
    sheet = "MusicVideo"
    df = read_sheet(excel_file, sheet)
    seen = set()

    for excel_row, row in excel_rows(df):
        artist = required(
            row.get("artist"), sheet, excel_row, "artist"
        )
        video_name = required(
            row.get("video_name"), sheet, excel_row, "video_name"
        )
        youtube_url = required(
            row.get("youtube_url"), sheet, excel_row, "youtube_url"
        )

        key = (artist, video_name, youtube_url)
        check_duplicate(seen, key, sheet, excel_row, "music video")

        db.session.add(
            MusicVideo(
                artist=artist,
                video_name=video_name,
                youtube_url=youtube_url,
            )
        )

    print("Music Video rows loaded.")


# --------------------------------------------------
# VOTING APPS
# --------------------------------------------------

def import_votes(excel_file):
    sheet = "Vote"
    df = read_sheet(excel_file, sheet)
    seen = set()

    for excel_row, row in excel_rows(df):
        app_name = required(
            row.get("app_name"), sheet, excel_row, "app_name"
        )
        app_logo = required(
            row.get("app_logo"), sheet, excel_row, "app_logo"
        )

        check_duplicate(seen, app_name, sheet, excel_row, "app_name")

        db.session.add(
            Vote(
                app_logo=app_logo,
                app_name=app_name,
                android_link=clean_str(row.get("android_link")),
                ios_link=clean_str(row.get("ios_link")),
                web_link=clean_str(row.get("web_link")),
            )
        )

    print("Vote rows loaded.")


# --------------------------------------------------
# RADIO STATIONS
# --------------------------------------------------

def import_radio_stations(excel_file):
    sheet = "Radio"
    df = read_sheet(excel_file, sheet)
    seen = set()

    for excel_row, row in excel_rows(df):
        station_name = required(
            row.get("station_name"), sheet, excel_row, "station_name"
        )
        location = required(
            row.get("location"), sheet, excel_row, "location"
        )
        station_link = required(
            row.get("station_link"), sheet, excel_row, "station_link"
        )

        check_duplicate(
            seen, station_name, sheet, excel_row, "station_name"
        )

        db.session.add(
            Radio(
                station_name=station_name,
                location=location,
                station_link=station_link,
                station_logo=clean_str(row.get("station_logo")),
                request_link=clean_str(row.get("request_link")),
                description=clean_str(row.get("description")),
            )
        )

    print("Radio rows loaded.")


# --------------------------------------------------
# FANBASES
# --------------------------------------------------

def import_fanbases(excel_file):
    sheet = "Fanbase"
    df = read_sheet(excel_file, sheet)
    seen = set()

    for excel_row, row in excel_rows(df):
        fb_name = required(
            row.get("fb_name"), sheet, excel_row, "fb_name"
        )
        location = clean_str(row.get("location"))

        key = (fb_name, location)
        check_duplicate(seen, key, sheet, excel_row, "fanbase/location")

        db.session.add(
            Fanbase(
                logo=clean_str(row.get("logo")),
                fb_name=fb_name,
                location=location,
                focus=clean_str(row.get("focus")),
                description=clean_str(row.get("description")),
                x=clean_str(row.get("x")),
                instagram=clean_str(row.get("instagram")),
                tiktok=clean_str(row.get("tiktok")),
                facebook=clean_str(row.get("facebook")),
                bluesky=clean_str(row.get("bluesky")),
                threads=clean_str(row.get("threads")),
                spotify=clean_str(row.get("spotify")),
                applemusic=clean_str(row.get("applemusic")),
            )
        )

    print("Fanbase rows loaded.")


# --------------------------------------------------
# FAN PROJECTS
# --------------------------------------------------

def import_fanprojects(excel_file):
    sheet = "FanProject"
    df = read_sheet(excel_file, sheet)
    seen = set()

    for excel_row, row in excel_rows(df):
        title = required(
            row.get("title"), sheet, excel_row, "title"
        )
        project_date = required_date(
            row.get("date"), sheet, excel_row, "date", as_str=True
        )

        key = (title, project_date)
        check_duplicate(seen, key, sheet, excel_row, "title/date")

        raw_links = clean_str(row.get("update_links"))
        update_links = (
            ",".join(
                url.strip()
                for url in raw_links.split(",")
                if url.strip()
            )
            if raw_links
            else None
        )

        db.session.add(
            FanProject(
                title=title,
                date=project_date,
                location=clean_str(row.get("location")),
                image=clean_str(row.get("image")),
                description=clean_str(row.get("description")),
                project_type=clean_str(row.get("project_type")),
                status=clean_str(row.get("status")),
                event_start_date=clean_date(
                    row.get("event_start_date"),
                    sheet, excel_row, "event_start_date"
                ),
                event_end_date=clean_date(
                    row.get("event_end_date"),
                    sheet, excel_row, "event_end_date"
                ),
                donation_url=clean_str(row.get("donation_url")),
                update_links=update_links,
            )
        )

    print("FanProject rows loaded.")


# --------------------------------------------------
# FAN EVENTS
# --------------------------------------------------

def import_fanevents(excel_file):
    sheet = "FanEvent"
    df = read_sheet(excel_file, sheet)
    seen = set()

    for excel_row, row in excel_rows(df):
        event_date = required_date(
            row.get("date"), sheet, excel_row, "date", as_str=True
        )
        title = required(
            row.get("title"), sheet, excel_row, "title"
        )
        image = required(
            row.get("image"), sheet, excel_row, "image"
        )
        description = required(
            row.get("description"), sheet, excel_row, "description"
        )

        key = (event_date, title)
        check_duplicate(seen, key, sheet, excel_row, "date/title")

        db.session.add(
            FanEvent(
                date=event_date,
                title=title,
                image=image,
                description=description,
                trending_tags=clean_str(row.get("trending_tags")),
                trending_position=clean_str(row.get("trending_position")),
            )
        )

    print("FanEvent rows loaded.")


# --------------------------------------------------
# BRAND AMBASSADORS
# --------------------------------------------------

def import_brand_ambassadors(excel_file):
    sheet = "BrandAmbassador"
    df = read_sheet(excel_file, sheet)
    seen = set()

    for excel_row, row in excel_rows(df):
        brand_name = required(
            row.get("brand_name"), sheet, excel_row, "brand_name"
        )
        artist = required(
            row.get("artist"), sheet, excel_row, "artist"
        )
        year = clean_int(
            row.get("year"), sheet, excel_row, "year"
        )

        key = (brand_name, artist, year)
        check_duplicate(
            seen, key, sheet, excel_row, "brand/artist/year"
        )

        db.session.add(
            BrandAmbassador(
                artist=artist,
                brand_name=brand_name,
                folder=clean_str(row.get("folder")),
                image=clean_str(row.get("image")),
                link=clean_str(row.get("link")),
                year=year,
            )
        )

    print("Brand Ambassador rows loaded.")


# --------------------------------------------------
# BANNERS
# --------------------------------------------------

def import_banners(excel_file):
    sheet = "Banner"
    df = read_sheet(excel_file, sheet)
    seen = set()

    for excel_row, row in excel_rows(df):
        subpage = required(
            row.get("subpage"), sheet, excel_row, "subpage"
        )
        title = required(
            row.get("title"), sheet, excel_row, "title"
        )

        key = (subpage, title)
        check_duplicate(seen, key, sheet, excel_row, "subpage/title")

        db.session.add(
            Banner(
                subpage=subpage,
                title=title,
                link=clean_str(row.get("link")),
                date_added=clean_date(
                    row.get("date_added"),
                    sheet, excel_row, "date_added"
                ),
                active=clean_bool(
                    row.get("active"),
                    sheet, excel_row, "active", default=True
                ),
            )
        )

    print("Banner rows loaded.")


# --------------------------------------------------
# FAN LETTERS
# --------------------------------------------------

def import_fan_letters(excel_file):
    sheet = "FanLetters"
    df = read_sheet(excel_file, sheet)
    seen = set()

    for excel_row, row in excel_rows(df):
        fanname = clean_str(row.get("fanname"))
        image = clean_str(row.get("image"))
        description = clean_str(row.get("description"))

        if not fanname and not image:
            raise ValueError(
                f"{sheet} - Excel row {excel_row}: "
                "Either 'fanname' or 'image' must be provided."
            )

        key = (fanname, image)
        check_duplicate(seen, key, sheet, excel_row, "fan letter")

        db.session.add(
            FanLetter(
                fanname=fanname,
                image=image,
                description=description,
            )
        )

    print("Fan Letter rows loaded.")


# --------------------------------------------------
# CELEBRATIONS
# --------------------------------------------------

def import_celebrations(excel_file):
    sheet = "Celebrations"
    df = read_sheet(excel_file, sheet)
    seen = set()

    for excel_row, row in excel_rows(df):
        cel_date = required_date(
            row.get("Date"), sheet, excel_row, "Date"
        )
        cel_type = required(
            row.get("Type"), sheet, excel_row, "Type"
        )
        title = required(
            row.get("Title"), sheet, excel_row, "Title"
        )
        message = required(
            row.get("Message"), sheet, excel_row, "Message"
        )

        key = (cel_date, cel_type)
        check_duplicate(seen, key, sheet, excel_row, "date/type")

        db.session.add(
            Celebration(
                date=cel_date,
                type=cel_type,
                title=title,
                message=message,
                image=clean_str(row.get("Image")),
                confetti=clean_bool(
                    row.get("Confetti"),
                    sheet, excel_row, "Confetti", default=False
                ),
            )
        )

    print("Celebration rows loaded.")

def import_recent_updates(excel_file):
    sheet = "RecentUpdates"
    df = read_sheet(excel_file, sheet)
    seen = set()

    for excel_row, row in excel_rows(df):
        title = required(
            row.get("title"), sheet, excel_row, "title"
        )
        category = required(
            row.get("category"), sheet, excel_row, "category"
        )
        description = required(
            row.get("description"), sheet, excel_row, "description"
        )
        url = required(
            row.get("url"), sheet, excel_row, "url"
        )
        date_added = required_date(
            row.get("date_added"), sheet, excel_row, "date_added"
        )

        key = (title, date_added)
        check_duplicate(
            seen, key, sheet, excel_row, "title/date_added"
        )

        db.session.add(
            RecentUpdate(
                title=title,
                category=category,
                description=description,
                image=clean_str(row.get("image")),
                url=url,
                date_added=date_added,
                active=clean_bool(
                    row.get("active"),
                    sheet, excel_row, "active", default=True
                ),
            )
        )

    print("Recent Updates rows loaded.")

# --------------------------------------------------
# BUYING GUIDES
# --------------------------------------------------

def import_buying_guides(excel_file):
    sheet = "Buying Guide"
    df = read_sheet(excel_file, sheet)
    seen = set()

    for excel_row, row in excel_rows(df):
        artist = required(
            row.get("artist"), sheet, excel_row, "artist"
        )
        release_title = required(
            row.get("release_title"), sheet, excel_row, "release_title"
        )
        store_name = required(
            row.get("store_name"), sheet, excel_row, "store_name"
        )
        product_name = required(
            row.get("product_name"), sheet, excel_row, "product_name"
        )
        url = required(
            row.get("url"), sheet, excel_row, "url"
        )
        region = clean_str(row.get("region"))

        key = (artist, release_title, store_name, product_name, region)
        check_duplicate(
            seen, key, sheet, excel_row, "buying guide entry"
        )

        db.session.add(
            BuyingGuide(
                artist=artist,
                release_title=release_title,
                release_type=clean_str(row.get("release_type")),
                release_date=clean_date(
                    row.get("release_date"),
                    sheet, excel_row, "release_date"
                ),
                preorder_date=clean_date(
                    row.get("preorder_date"),
                    sheet, excel_row, "preorder_date"
                ),
                cover_image=clean_str(row.get("cover_image")),
                store_name=store_name,
                product_name=product_name,
                purchase_format=clean_str(row.get("purchase_format")),
                region=region,
                url=url,
                display_order=clean_int(
                    row.get("display_order"),
                    sheet, excel_row, "display_order", default=1
                ),
                active=clean_bool(
                    row.get("active"),
                    sheet, excel_row, "active", default=True
                ),
            )
        )

    print("Buying Guide rows loaded.")


# --------------------------------------------------
# RUN ALL IMPORTS
# --------------------------------------------------

def insert_data_from_excel(excel_file="taekook_universe.xlsx"):
    with app.app_context():
        try:
            import_tkradio(excel_file)
            import_background_music(excel_file)
            import_lyrics(excel_file)
            import_recipes(excel_file)

            import_dated_events(
                excel_file, "Upcoming", Upcoming, "Upcoming Events"
            )

            import_recaps(excel_file)
            import_memories(excel_file)
            import_in_the_news(excel_file)
            import_discography(excel_file)
            import_music_videos(excel_file)
            import_votes(excel_file)
            import_radio_stations(excel_file)
            import_fanbases(excel_file)
            import_fanprojects(excel_file)
            import_fanevents(excel_file)
            import_brand_ambassadors(excel_file)
            import_banners(excel_file)
            import_fan_letters(excel_file)
            import_celebrations(excel_file)
            import_recent_updates(excel_file)
            import_buying_guides(excel_file)

            # Voting Guide to be added

            db.session.commit()
            print("\nAll Excel data imported successfully!")

        except Exception:
            db.session.rollback()
            print(
                "\nImport failed. All changes from this import "
                "have been rolled back."
            )
            raise


if __name__ == "__main__":
    insert_data_from_excel()
