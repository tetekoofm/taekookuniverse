from datetime import datetime
import pandas as pd

from app import app
from models import (
    BackgroundMusic, Banner, BrandAmbassador, BuyingGuide,
    Celebration, Discography, Event, FanLetter, Fanbase,
    Highlights, InTheNews, Lyrics, Memory, MusicVideo,
    Project, Promotion, Radio, Recap, Recipe,
    TKURadio, Upcoming, Vote, VotingGuide, db)

def clean_str(value, default=None):
    if value is None or pd.isna(value):
        return default
    text = str(value).strip()
    return text if text != "" else default


def clean_date(value, fmt=None, as_str=False, str_fmt="%Y-%m-%d"):
    if value is None or pd.isna(value):
        return None
    parsed = pd.to_datetime(value, format=fmt, errors="coerce")
    if pd.isna(parsed):
        return None
    if as_str:
        return parsed.strftime(str_fmt)
    return parsed.date()


def clean_int(value, default=None):
    if value is None or pd.isna(value):
        return default
    try:
        return int(float(value))
    except (ValueError, TypeError):
        return default


def clean_bool(value, default=False):
    if value is None or pd.isna(value):
        return default
    if isinstance(value, bool):
        return value
    return str(value).strip().upper() in {"TRUE", "YES", "1", "Y"}


def read_sheet(excel_file, sheet_name):
    df = pd.read_excel(excel_file, sheet_name=sheet_name)
    df.columns = df.columns.str.strip()
    return df


def import_tkradio(excel_file):
    df = read_sheet(excel_file, "TKURadio")
    for _, row in df.iterrows():
        yt_id = clean_str(row.get("youtube_id"))
        if not yt_id or TKURadio.query.filter_by(youtube_id=yt_id).first():
            continue

        db.session.add(
            TKURadio(
                song_id=clean_str(row.get("song_id"), ""),
                song_title=clean_str(row.get("song_title"), ""),
                youtube_url=clean_str(row.get("youtube_url"), ""),
                youtube_id=yt_id,
                artist=clean_str(row.get("artist"), ""),
                album=clean_str(row.get("album"), ""),
                playlist_group=clean_str(row.get("playlist_group"), ""),
                track_type=clean_str(row.get("track_type"), ""),
                cover_image=clean_str(row.get("cover_image"), ""),
                published=True,
                notes=clean_str(row.get("notes"), ""),
            )
        )
    db.session.commit()
    print("TKU Radio songs updated from Excel!")


def import_background_music(excel_file):
    df = read_sheet(excel_file, "Background Music")
    for _, row in df.iterrows():
        page_name = clean_str(row.get("page_name"))
        if not page_name or BackgroundMusic.query.filter_by(page_name=page_name).first():
            continue

        db.session.add(
            BackgroundMusic(
                page_name=page_name,
                song_name=clean_str(row.get("song_name")),
                file_name=clean_str(row.get("file_name")),
            )
        )
    db.session.commit()
    print("Background Music updated from Excel!")


def import_lyrics(excel_file):
    df = read_sheet(excel_file, "Lyrics")
    for _, row in df.iterrows():
        song = clean_str(row.get("Song"))
        artist = clean_str(row.get("Artist"))
        if not song or Lyrics.query.filter_by(song=song, artist=artist).first():
            continue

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
    db.session.commit()
    print("Lyrics updated from Excel!")


def import_recipes(excel_file):
    df = read_sheet(excel_file, "Recipes")
    for _, row in df.iterrows():
        recipe_name = clean_str(row.get("recipe_name"))
        if not recipe_name or Recipe.query.filter_by(recipe_name=recipe_name).first():
            continue

        db.session.add(
            Recipe(
                recipe_name=recipe_name,
                category=clean_str(row.get("category")),
                difficulty=clean_str(row.get("difficulty")),
                cook_time=clean_str(row.get("cook_time")),
                date=clean_date(row.get("date"), fmt="%m/%d/%Y"),
                image=clean_str(row.get("image")),
                video=clean_str(row.get("video")),
                description=clean_str(row.get("description")),
                ingredients=clean_str(row.get("ingredients")),
                steps=clean_str(row.get("steps")),
                jk_corner=clean_str(row.get("jk_corner")),
                memory=clean_str(row.get("memory")),
                notes=clean_str(row.get("notes")),
                cultural_notes=clean_str(row.get("cultural_notes")),
                published=clean_bool(row.get("published"), default=False),
            )
        )
    db.session.commit()
    print("Recipes updated from Excel!")


def import_dated_events(excel_file, sheet_name, model_cls, label):
    df = read_sheet(excel_file, sheet_name)
    for _, row in df.iterrows():
        event_date = clean_date(row.get("date"), as_str=True)
        artist = clean_str(row.get("artist"))
        title = clean_str(row.get("title"))
        if not event_date or not title:
            continue

        if model_cls.query.filter_by(date=event_date, artist=artist, title=title).first():
            continue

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
    db.session.commit()
    print(f"{label} updated from Excel!")


def import_recaps(excel_file):
    df = read_sheet(excel_file, "Recap")
    for _, row in df.iterrows():
        recap_date = clean_date(row.get("date"), as_str=True)
        title = clean_str(row.get("title"))
        if not recap_date or not title:
            continue

        if Recap.query.filter_by(date=recap_date, title=title).first():
            continue

        db.session.add(
            Recap(
                date=recap_date,
                title=title,
                caption=clean_str(row.get("caption")),
                video=clean_str(row.get("filename")),
            )
        )
    db.session.commit()
    print("Recap videos updated from Excel!")


def import_memories(excel_file):
    df = read_sheet(excel_file, "Memory")
    for _, row in df.iterrows():
        mem_date = clean_date(row.get("date"), as_str=True)
        artist = clean_str(row.get("artist"))
        title = clean_str(row.get("title"))
        if not mem_date or not title:
            continue

        if Memory.query.filter_by(date=mem_date, artist=artist, title=title).first():
            continue

        db.session.add(
            Memory(
                date=mem_date,
                artist=artist,
                title=title,
                description=clean_str(row.get("description")),
                image=clean_str(row.get("image")),
            )
        )
    db.session.commit()
    print("Memories updated from Excel!")


def import_in_the_news(excel_file):
    df = read_sheet(excel_file, "In The News")
    for _, row in df.iterrows():
        news_date = clean_date(row.get("date"), as_str=True)
        artist = clean_str(row.get("artist"))
        title = clean_str(row.get("title"))
        if not news_date or not title:
            continue

        if InTheNews.query.filter_by(date=news_date, artist=artist, title=title).first():
            continue

        db.session.add(
            InTheNews(
                date=news_date,
                artist=artist,
                title=title,
                image=clean_str(row.get("image")),
                description=clean_str(row.get("description")),
                link=clean_str(row.get("link")),
            )
        )
    db.session.commit()
    print("InTheNews updated from Excel!")


def import_discography(excel_file):
    df = read_sheet(excel_file, "Discography")
    for _, row in df.iterrows():
        artist = clean_str(row.get("artist"))
        album_name = clean_str(row.get("album_name"))
        song_name = clean_str(row.get("song_name"))
        popular = clean_int(row.get("popular"), default=0)

        if Discography.query.filter_by(
            artist=artist,
            album_name=album_name,
            song_name=song_name,
            popular=popular,
        ).first():
            continue

        duration_val = row.get("duration")
        duration_str = "" if duration_val is None or pd.isna(duration_val) else str(duration_val).strip()

        db.session.add(
            Discography(
                artist=artist,
                image=clean_str(row.get("image")),
                album_name=album_name,
                song_name=song_name,
                release_date=clean_date(row.get("release_date")),
                duration=duration_str,
                popular=popular,
                spotify_url=clean_str(row.get("spotify_url")),
                apple_music_url=clean_str(row.get("apple_music_url")),
                youtube_url=clean_str(row.get("youtube_url")),
                shazam_url=clean_str(row.get("shazam_url")),
                pandora_url=clean_str(row.get("pandora_url")),
                tidal_url=clean_str(row.get("tidal_url")),
            )
        )
    db.session.commit()
    print("Discography updated from Excel!")


def import_music_videos(excel_file):
    df = read_sheet(excel_file, "MusicVideo")
    for _, row in df.iterrows():
        artist = clean_str(row.get("artist"))
        video_name = clean_str(row.get("video_name"))
        youtube_url = clean_str(row.get("youtube_url"))

        if MusicVideo.query.filter_by(
            artist=artist,
            video_name=video_name,
            youtube_url=youtube_url,
        ).first():
            continue

        db.session.add(
            MusicVideo(
                artist=artist,
                video_name=video_name,
                youtube_url=youtube_url,
            )
        )
    db.session.commit()
    print("Music Videos updated from Excel!")


def import_votes(excel_file):
    df = read_sheet(excel_file, "Vote")
    for _, row in df.iterrows():
        app_name = clean_str(row.get("app_name"))
        if not app_name or Vote.query.filter_by(app_name=app_name).first():
            continue

        db.session.add(
            Vote(
                app_logo=clean_str(row.get("app_logo")),
                app_name=app_name,
                android_link=clean_str(row.get("android_link")),
                ios_link=clean_str(row.get("ios_link")),
                web_link=clean_str(row.get("web_link")),
            )
        )
    db.session.commit()
    print("Vote data updated from Excel!")


def import_radio_stations(excel_file):
    df = read_sheet(excel_file, "Radio")
    for _, row in df.iterrows():
        station_name = clean_str(row.get("station_name"))
        if not station_name or Radio.query.filter_by(station_name=station_name).first():
            continue

        db.session.add(
            Radio(
                station_name=station_name,
                location=clean_str(row.get("location")),
                station_logo=clean_str(row.get("station_logo")),
                station_link=clean_str(row.get("station_link")),
                request_link=clean_str(row.get("request_link")),
                description=clean_str(row.get("description")),
            )
        )
    db.session.commit()
    print("Radio stations data updated from Excel!")


def import_fanbases(excel_file):
    df = read_sheet(excel_file, "Fanbase")
    for _, row in df.iterrows():
        fb_name = clean_str(row.get("fb_name"))
        location = clean_str(row.get("location"))
        if not fb_name or Fanbase.query.filter_by(fb_name=fb_name, location=location).first():
            continue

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
    db.session.commit()
    print("Fanbases data updated from Excel!")


def import_projects(excel_file):
    df = read_sheet(excel_file, "Project")
    for _, row in df.iterrows():
        title = clean_str(row.get("title"))
        project_date = clean_date(row.get("date"), as_str=True)
        if not title or not project_date:
            continue

        raw_links = clean_str(row.get("update_links"))
        update_links = (
            ",".join(url.strip() for url in raw_links.split(",") if url.strip())
            if raw_links
            else None
        )

        project_data = {
            "title": title,
            "date": project_date,
            "location": clean_str(row.get("location")),
            "image": clean_str(row.get("image")),
            "description": clean_str(row.get("description")),
            "project_type": clean_str(row.get("project_type")),
            "status": clean_str(row.get("status")),
            "event_start_date": clean_date(row.get("event_start_date")),
            "event_end_date": clean_date(row.get("event_end_date")),
            "donation_url": clean_str(row.get("donation_url")),
            "update_links": update_links,
        }

        existing = Project.query.filter_by(title=title, date=project_date).first()
        if existing:
            for key, value in project_data.items():
                setattr(existing, key, value)
        else:
            db.session.add(Project(**project_data))

    db.session.commit()
    print("Projects data updated from Excel!")


def import_events(excel_file):
    df = read_sheet(excel_file, "Event")
    for _, row in df.iterrows():
        event_date = clean_date(row.get("date"), as_str=True)
        title = clean_str(row.get("title"))
        if not event_date or not title:
            continue

        if Event.query.filter_by(date=event_date, title=title).first():
            continue

        db.session.add(
            Event(
                date=event_date,
                title=title,
                image=clean_str(row.get("image")),
                description=clean_str(row.get("description")),
                trending_tags=clean_str(row.get("trending_tags")),
                trending_position=clean_str(row.get("trending_position")),
            )
        )
    db.session.commit()
    print("Event updated from Excel!")


def import_promotions(excel_file):
    df = read_sheet(excel_file, "Promotion")
    for _, row in df.iterrows():
        brand_name = clean_str(row.get("brand_name"))
        campaign_title = clean_str(row.get("campaign_title"))
        if not brand_name or Promotion.query.filter_by(
            brand_name=brand_name, campaign_title=campaign_title
        ).first():
            continue

        db.session.add(
            Promotion(
                artist=clean_str(row.get("artist")),
                brand_name=brand_name,
                campaign_title=campaign_title,
                image_url=clean_str(row.get("image_url")),
                video_url=clean_str(row.get("video_url")),
                description=clean_str(row.get("description")),
                year=clean_int(row.get("year")),
            )
        )
    db.session.commit()
    print("Promotion data updated from Excel!")


def import_brand_ambassadors(excel_file):
    df = read_sheet(excel_file, "BrandAmbassador")
    for _, row in df.iterrows():
        brand_name = clean_str(row.get("brand_name"))
        artist = clean_str(row.get("artist"))
        year = clean_int(row.get("year"))

        if not brand_name or BrandAmbassador.query.filter_by(
            brand_name=brand_name, artist=artist, year=year
        ).first():
            continue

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
    db.session.commit()
    print("Brand Ambassador data updated from Excel!")


def import_banners(excel_file):
    df = read_sheet(excel_file, "Banner")

    for idx, row in df.iterrows():
        try:
            subpage = clean_str(row.get("subpage"))
            title = clean_str(row.get("title"))

            if not subpage or not title:
                print(f"Skipping row {idx}: Missing subpage or title")
                continue

            active = clean_bool(row.get("active"), default=True)

            existing = Banner.query.filter_by(
                subpage=subpage,
                title=title
            ).first()

            if existing:
                existing.active = active
                continue

            db.session.add(
                Banner(
                    subpage=subpage,
                    title=title,
                    link=clean_str(row.get("link")),
                    date_added=clean_date(row.get("date_added")),
                    active=active,
                )
            )

        except Exception as exc:
            print(f"Error inserting row {idx}: {exc}")

    db.session.commit()
    print("Banner data inserted successfully!")


def import_fan_letters(excel_file):
    df = read_sheet(excel_file, "FanLetters")
    for _, row in df.iterrows():
        fanname = clean_str(row.get("fanname"))
        image = clean_str(row.get("image"))
        description = clean_str(row.get("description"))

        if fanname or image:
            if not FanLetter.query.filter_by(fanname=fanname, image=image).first():
                db.session.add(
                    FanLetter(
                        fanname=fanname,
                        image=image,
                        description=description,
                    )
                )
    db.session.commit()
    print("Fan Letters updated from Excel!")


def import_celebrations(excel_file):
    df = read_sheet(excel_file, "Celebrations")
    for _, row in df.iterrows():
        cel_date = clean_date(row.get("Date"))
        cel_type = clean_str(row.get("Type"))
        if not cel_date or not cel_type:
            continue

        if Celebration.query.filter_by(date=cel_date, type=cel_type).first():
            continue

        db.session.add(
            Celebration(
                date=cel_date,
                type=cel_type,
                title=clean_str(row.get("Title")),
                message=clean_str(row.get("Message")),
                image=clean_str(row.get("Image")),
                confetti=clean_bool(row.get("Confetti"), default=False),
            )
        )
    db.session.commit()
    print("Celebrations updated from Excel!")


def import_buying_guides(excel_file):
    df = read_sheet(excel_file, "Buying Guide")
    for _, row in df.iterrows():
        artist = clean_str(row.get("artist"))
        release_title = clean_str(row.get("release_title"))
        store_name = clean_str(row.get("store_name"))
        product_name = clean_str(row.get("product_name"))
        region = clean_str(row.get("region"))

        data = {
            "release_type": clean_str(row.get("release_type")),
            "release_date": clean_date(row.get("release_date")),
            "preorder_date": clean_date(row.get("preorder_date")),
            "cover_image": clean_str(row.get("cover_image")),
            "purchase_format": clean_str(row.get("purchase_format")),
            "url": clean_str(row.get("url")),
            "display_order": clean_int(row.get("display_order"), default=1),
            "active": clean_bool(row.get("active"), default=True),
        }

        existing = BuyingGuide.query.filter_by(
            artist=artist,
            release_title=release_title,
            store_name=store_name,
            product_name=product_name,
            region=region,
        ).first()

        if existing:
            for field, value in data.items():
                setattr(existing, field, value)
        else:
            db.session.add(
                BuyingGuide(
                    artist=artist,
                    release_title=release_title,
                    store_name=store_name,
                    product_name=product_name,
                    region=region,
                    **data,
                )
            )

    db.session.commit()
    print("Buying Guide data updated from Excel!")


def import_voting_guides(excel_file):
    df = read_sheet(excel_file, "Voting Guide")
    for _, row in df.iterrows():
        platform_name = clean_str(row.get("platform_name"))
        if not platform_name or VotingGuide.query.filter_by(platform_name=platform_name).first():
            continue

        db.session.add(
            VotingGuide(
                platform_name=platform_name,
                category=clean_str(row.get("category")),
                description=clean_str(row.get("description")),
                website_url=clean_str(row.get("website_url")),
                android_url=clean_str(row.get("android_url")),
                ios_url=clean_str(row.get("ios_url")),
                voting_currency=clean_str(row.get("voting_currency")),
                voting_method=clean_str(row.get("voting_method")),
                how_to_earn_votes=clean_str(row.get("how_to_earn_votes")),
                voting_instructions=clean_str(row.get("voting_instructions")),
                voting_rules=clean_str(row.get("voting_rules")),
                tutorial_links=clean_str(row.get("tutorial_links")),
                image=clean_str(row.get("image")),
                display_order=clean_int(row.get("display_order"), default=1),
                last_verified=clean_date(row.get("last_verified")),
                active=clean_bool(row.get("active"), default=True),
            )
        )
    db.session.commit()
    print("Voting Guide data updated from Excel!")


def insert_data_from_excel(excel_file="taekook_universe.xlsx"):
    with app.app_context():
        import_tkradio(excel_file)
        import_background_music(excel_file)
        import_lyrics(excel_file)
        import_recipes(excel_file)
        import_dated_events(excel_file, "Upcoming", Upcoming, "Upcoming Events")
        import_recaps(excel_file)
        import_memories(excel_file)
        import_in_the_news(excel_file)
        import_discography(excel_file)
        import_music_videos(excel_file)
        import_votes(excel_file)
        import_radio_stations(excel_file)
        import_fanbases(excel_file)
        import_projects(excel_file)
        import_events(excel_file)
        import_promotions(excel_file)
        import_brand_ambassadors(excel_file)
        import_banners(excel_file)
        import_fan_letters(excel_file)
        import_celebrations(excel_file)
        import_buying_guides(excel_file)
        import_voting_guides(excel_file)


if __name__ == "__main__":
    insert_data_from_excel()