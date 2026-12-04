import pandas as pd
from models import db, TKURadio, BackgroundMusic, Discography, MusicVideo, Lyrics, Recipe, Upcoming, Highlights, Recap, Memory, InTheNews
from models import Vote, Radio, Fanbase, Project, Event, Promotion, BrandAmbassador, Banner, FanLetter, Celebration, BuyingGuide, VotingGuide
from app import app
from datetime import datetime, time


def insert_data_from_excel():
    excel_file = 'taekook_universe.xlsx'

    with app.app_context():

        radio_df = pd.read_excel(excel_file, sheet_name="TKURadio")
        radio_df = radio_df.fillna('')
        radio_df.columns = radio_df.columns.str.strip()

        for _, row in radio_df.iterrows():

            existing = TKURadio.query.filter_by(
                youtube_id=row['youtube_id']
            ).first()

            if not existing:

                radio = TKURadio(
                    song_id=row['song_id'],
                    song_title=row['song_title'],
                    youtube_url=row['youtube_url'],
                    youtube_id=row['youtube_id'],
                    artist=row['artist'],
                    album=row['album'],
                    playlist_group=row['playlist_group'],
                    track_type=row['track_type'],
                    cover_image=row['cover_image'],
                    published=True,
                    notes=row['notes']
                )

                db.session.add(radio)

        db.session.commit()

        print("TKU Radio songs updated from Excel!")

        music_df = pd.read_excel(excel_file, sheet_name='Background Music')

        for _, row in music_df.iterrows():
            existing = BackgroundMusic.query.filter_by(page_name=row['page_name']).first()

            if not existing:
                music_entry = BackgroundMusic(
                    page_name=row['page_name'],
                    song_name=row['song_name'],
                    file_name=row['file_name']
                )
                db.session.add(music_entry)

        db.session.commit()
        print("Background Music updated from Excel!")


        lyrics_df = pd.read_excel(excel_file, sheet_name='Lyrics')

        for _, row in lyrics_df.iterrows():
            existing = Lyrics.query.filter_by(song=row['Song'], artist=row['Artist']).first()

            if not existing:
                lyrics_entry = Lyrics(
                    artist=row['Artist'],
                    cover=row['Cover'],
                    song=row['Song'],
                    album=row['Album'],
                    lyrics=row['Lyrics'],
                    romanization=row['Romanization'],
                    translation=row['Translation'],
                    vocabulary=row['Vocabulary']
                )
                db.session.add(lyrics_entry)

        db.session.commit()
        print("Lyrics updated from Excel!")


        recipe_df = pd.read_excel(excel_file,sheet_name='Recipes')
        recipe_df['date'] = pd.to_datetime(recipe_df['date'],format='%m/%d/%Y',errors='coerce')

        for _, row in recipe_df.iterrows():
            existing = Recipe.query.filter_by(recipe_name=row['recipe_name']).first()
            if not existing:
                recipe_date = (row['date'].date()if pd.notna(row['date'])else None)
                recipe_entry = Recipe(
                    recipe_name=row['recipe_name'],
                    category=row['category'],
                    difficulty=row['difficulty'],
                    cook_time=row['cook_time'],
                    date=recipe_date,
                    image=row['image'],
                    video=row['video'],
                    description=row['description'],
                    ingredients=row['ingredients'],
                    steps=row['steps'],
                    jk_corner=None if pd.isna(row['jk_corner']) else row['jk_corner'],
                    memory=None if pd.isna(row['memory']) else row['memory'],
                    notes=None if pd.isna(row['notes']) else row['notes'],
                    cultural_notes=None if pd.isna(row['cultural_notes']) else row['cultural_notes'],
                    published=str(row['published']).strip().upper() == "TRUE"
                )

                db.session.add(recipe_entry)

        db.session.commit()

        print("Recipes updated from Excel!")


        upcoming_df = pd.read_excel(excel_file, sheet_name='Upcoming')
        upcoming_df['date'] = pd.to_datetime(upcoming_df['date'], errors='coerce')
        upcoming_df['date'] = upcoming_df['date'].dt.strftime('%Y-%m-%d')

        for _, row in upcoming_df.iterrows():
            existing = Upcoming.query.filter_by(
                date=row['date'],
                artist=row['artist'],
                title=row['title']
            ).first()
            
            if not existing:
                upcoming = Upcoming(
                    date=row['date'],
                    artist=row['artist'],
                    title=row['title'],
                    folder=row['folder'], 
                    image=row['image'], 
                    description=row['description']
                )
                db.session.add(upcoming)

        db.session.commit()
        print("Upcoming Events updated from Excel!")

        highlights_df = pd.read_excel(excel_file, sheet_name='Highlights')
        highlights_df['date'] = pd.to_datetime(highlights_df['date'], errors='coerce')
        highlights_df['date'] = highlights_df['date'].dt.strftime('%Y-%m-%d')

        for _, row in highlights_df.iterrows():
            existing = Highlights.query.filter_by(
                date=row['date'],
                artist=row['artist'],
                title=row['title']
            ).first()
            
            if not existing:
                highlights = Highlights(
                    date=row['date'],
                    artist=row['artist'],
                    title=row['title'],
                    folder=row['folder'], 
                    image=row['image'], 
                    description=row['description']
                )
                db.session.add(highlights)

        db.session.commit()
        print("Highlights Events updated from Excel!")

        recap_df = pd.read_excel(excel_file, sheet_name='Recap')
        recap_df['date'] = pd.to_datetime(recap_df['date'], errors='coerce')
        recap_df = recap_df.dropna(subset=['date'])

        for _, row in recap_df.iterrows():
            formatted_date = row['date'].strftime('%Y-%m-%d') 

            existing = Recap.query.filter_by(
                date=formatted_date,
                title=row['title']
            ).first()

            if not existing:
                recap = Recap(
                    date=formatted_date,
                    title=row['title'],
                    caption=row['caption'],
                    video=row['filename']
                )
                db.session.add(recap)

        db.session.commit()
        print("Recap videos updated from Excel!")

        memory_df = pd.read_excel(excel_file, sheet_name='Memory')
        memory_df['date'] = pd.to_datetime(memory_df['date'], errors='coerce')
        memory_df = memory_df.dropna(subset=['date'])
        memory_df['date'] = memory_df['date'].dt.strftime('%Y-%m-%d')

        if 'image' not in memory_df.columns:
            memory_df['image'] = None

        for _, row in memory_df.iterrows():
            existing = Memory.query.filter_by(
                date=row['date'],
                artist=row['artist'],
                title=row['title']
            ).first()

            if not existing:
                memory = Memory(
                    date=row['date'],
                    artist=row['artist'],
                    title=row['title'],
                    description=row['description'],
                    image=row['image'] if pd.notna(row['image']) else None
                )

                db.session.add(memory)

        db.session.commit()
        print("Memories updated from Excel!")

        inthenews_df = pd.read_excel(excel_file, sheet_name='In The News')
        inthenews_df['date'] = pd.to_datetime(inthenews_df['date'], errors='coerce')
        inthenews_df['date'] = inthenews_df['date'].dt.strftime('%Y-%m-%d')

        for _, row in inthenews_df.iterrows():
            existing = InTheNews.query.filter_by(
                date=row['date'], 
                artist=row['artist'], 
                title=row['title']
            ).first()
            
            if not existing:
                inthenews = InTheNews(
                    date=row['date'],
                    artist=row['artist'],
                    title=row['title'],
                    image=row['image'],
                    description=row['description'],
                    link=row['link']
                )
                db.session.add(inthenews)

        db.session.commit()
        print("InTheNews updated from Excel!")

        discography_df = pd.read_excel(excel_file, sheet_name='Discography')

        for _, row in discography_df.iterrows():
            popular = row['popular'] if 'popular' in row else 0
            existing = Discography.query.filter_by(
                artist=row['artist'],
                album_name=row['album_name'],
                song_name=row['song_name'],
                popular=popular
            ).first()

            if not existing:
                duration_str = str(row['duration'])
                discography = Discography(
                    artist=row['artist'],
                    image=row.get('image', None), 
                    album_name=row['album_name'],
                    song_name=row['song_name'],
                    release_date=row['release_date'],
                    duration=duration_str,
                    popular=popular,
                    spotify_url=row.get('spotify_url', None),
                    apple_music_url=row.get('apple_music_url', None),
                    youtube_url=row.get('youtube_url', None),
                    shazam_url=row.get('shazam_url', None),
                    pandora_url=row.get('pandora_url', None),
                    tidal_url=row.get('tidal_url', None)
                )
                db.session.add(discography)

        db.session.commit()
        print("Discography updated from Excel!")

        music_video_df = pd.read_excel(excel_file, sheet_name='MusicVideo')
        for _, row in music_video_df.iterrows():
            existing = MusicVideo.query.filter_by(
                artist=row['artist'],
                video_name=row['video_name'],
                youtube_url=row['youtube_url']
            ).first()
            if not existing:
                video = MusicVideo(
                    artist=row['artist'],
                    video_name=row['video_name'],
                    youtube_url=row['youtube_url']
                )
                db.session.add(video)
        db.session.commit()
        print("Music Videos updated from Excel!")

        vote_df = pd.read_excel(excel_file, sheet_name="Vote")
        for _, row in vote_df.iterrows():
            existing = Vote.query.filter_by(app_name=row['app_name']).first()

            if not existing:
                vote = Vote(
                    app_logo=row['app_logo'],
                    app_name=row['app_name'],
                    android_link=row['android_link'],
                    ios_link=row['ios_link'],
                    web_link=row['web_link']
                )
                db.session.add(vote)

        db.session.commit()
        print("Vote data updated from Excel!")

        radio_df = pd.read_excel(excel_file, sheet_name="Radio")
        for _, row in radio_df.iterrows():
            existing = Radio.query.filter_by(station_name=row['station_name']).first()

            if not existing:
                radio = Radio(
                    station_name=row['station_name'],
                    location=row['location'],
                    station_logo=row['station_logo'],
                    station_link=row['station_link'],
                    request_link=row['request_link'],
                    description=row['description']
                )
                db.session.add(radio)

        db.session.commit()
        print("Radio stations data updated from Excel!")

        fanbases_df = pd.read_excel(excel_file, sheet_name="Fanbase")
        for _, row in fanbases_df.iterrows():
            existing = Fanbase.query.filter_by(
                fb_name=row['fb_name'], 
                location=row['location']
            ).first()
            
            if not existing:
                fanbase = Fanbase(
                    logo=row['logo'],
                    fb_name=row['fb_name'],
                    location=row['location'],
                    focus=row['focus'],
                    description=row['description'],
                    x=row['x'],  
                    instagram=row['instagram'],
                    tiktok=row['tiktok'],
                    facebook=row['facebook'],
                    bluesky=row['bluesky'],
                    threads=row['threads'],
                    spotify=row['spotify'],
                    applemusic=row['applemusic']
                )
                db.session.add(fanbase)
        
        db.session.commit()
        print("Fanbases data updated from Excel!")

        
        projects_df = pd.read_excel(excel_file, sheet_name="Project")

        def get_optional_value(value):
            if pd.isna(value):
                return None
            return str(value).strip()

        def get_optional_date(value):
            if pd.isna(value):
                return None
            return pd.to_datetime(value).date()

        for _, row in projects_df.iterrows():
            project_date = pd.to_datetime(row['date']).strftime('%Y-%m-%d')

            existing = Project.query.filter_by(
                title=row['title'],
                date=project_date
            ).first()

            update_links = get_optional_value(row['update_links'])
            if update_links:
                update_links = ','.join(
                    url.strip() for url in update_links.split(',') if url.strip()
                )

            project_data = {
                'title': str(row['title']).strip(),
                'date': project_date,
                'location': get_optional_value(row['location']),
                'image': get_optional_value(row['image']),
                'description': get_optional_value(row['description']),
                'project_type': get_optional_value(row['project_type']),
                'status': get_optional_value(row['status']),
                'event_start_date': get_optional_date(row['event_start_date']),
                'event_end_date': get_optional_date(row['event_end_date']),
                'donation_url': get_optional_value(row['donation_url']),
                'update_links': update_links
            }

            if existing:
                for key, value in project_data.items():
                    setattr(existing, key, value)
            else:
                project = Project(**project_data)
                db.session.add(project)

        db.session.commit()
        print("Projects data updated from Excel!")
        
        events_df = pd.read_excel(excel_file, sheet_name='Event')
        events_df['date'] = pd.to_datetime(events_df['date'], errors='coerce')  # Convert the 'date' column to datetime
        events_df['date'] = events_df['date'].dt.strftime('%Y-%m-%d') 

        for _, row in events_df.iterrows():
            existing = Event.query.filter_by(
                date=row['date'], 
                title=row['title']
            ).first()
            
            if not existing:
                events = Event(
                    date=row['date'],
                    title=row['title'],
                    image=row['image'],
                    description=row['description'],
                    trending_tags=row['trending_tags'],
                    trending_position=row['trending_position']
                )
                db.session.add(events)

        db.session.commit()
        print("Event updated from Excel!")

        promotion_df = pd.read_excel(excel_file, sheet_name="Promotion")

        for _, row in promotion_df.iterrows():
            existing = Promotion.query.filter_by(brand_name=row['brand_name'], campaign_title=row['campaign_title']).first()

            if not existing:
                promotion = Promotion(
                    artist=row['artist'],
                    brand_name=row['brand_name'],
                    campaign_title=row['campaign_title'],
                    image_url=row['image_url'],
                    video_url=row['video_url'],
                    description=row['description'],
                    year=row['year']
                )
                db.session.add(promotion)

        db.session.commit()
        print("Promotion data updated from Excel!")


        brand_df = pd.read_excel(excel_file, sheet_name="BrandAmbassador")

        for _, row in brand_df.iterrows():
            existing = BrandAmbassador.query.filter_by(
                brand_name=row['brand_name'],
                artist=row['artist'],
                year=row.get('year')
            ).first()

            if not existing:

                image_value = row.get('image', None)
                folder_value = row.get('folder', None)
                link_value = row.get('link', None)

                # Clean image
                if pd.isna(image_value):
                    image_value = None
                else:
                    image_value = str(image_value).strip()

                # Clean folder
                if pd.isna(folder_value):
                    folder_value = None
                else:
                    folder_value = str(folder_value).strip()

                # Clean link
                if pd.isna(link_value):
                    link_value = None
                else:
                    link_value = str(link_value).strip()

                brand = BrandAmbassador(
                    artist=row['artist'],
                    brand_name=row['brand_name'],
                    folder=folder_value,
                    image=image_value,
                    link=link_value,
                    year=int(row['year']) if not pd.isna(row['year']) else None
                )

                db.session.add(brand)

        db.session.commit()
        print("Brand Ambassador data updated from Excel!")

        # Clean Data - Fill NaNs with None
        banner_df = pd.read_excel(excel_file, sheet_name="Banner")
        banner_df = banner_df.where(pd.notna(banner_df), None) 

        for _, row in banner_df.iterrows():
            try:
                if not row['subpage'] or not row['title']:
                    print(f"Skipping row {_}: Missing subpage or title")
                    continue  

                banner = Banner(
                    subpage=str(row['subpage']).strip() if pd.notna(row['subpage']) else None,
                    title=str(row['title']).strip() if pd.notna(row['title']) else None,
                    link=str(row['link']).strip() if pd.notna(row['link']) else None,
                    date_added=pd.to_datetime(row['date_added']).date() if pd.notna(row['date_added']) else None
                )

                db.session.add(banner)
            
            except Exception as e:
                print(f"Error inserting row {_}: {e}")
        
        db.session.commit()
        print("Banner data inserted successfully!")

        fan_letters_df = pd.read_excel(excel_file, sheet_name='FanLetters')

        for _, row in fan_letters_df.iterrows():
            fanname = row['fanname'] if pd.notna(row['fanname']) else None
            image = row['image'] if pd.notna(row['image']) else None
            description = row['description'] if pd.notna(row['description']) else None

            if fanname or image:  # Ensure at least one field is provided
                existing = FanLetter.query.filter_by(fanname=fanname, image=image).first()
                if not existing:
                    fan_letter = FanLetter(fanname=fanname, image=image, description=description)
                    db.session.add(fan_letter)

        db.session.commit()
        print("Fan Letters updated from Excel!")

        celebrations_df = pd.read_excel(excel_file, sheet_name='Celebrations')

        for _, row in celebrations_df.iterrows():
            existing = Celebration.query.filter_by(
                date=pd.to_datetime(row['Date']).date(),
                type=row['Type']
            ).first()

            if not existing:
                celebration_entry = Celebration(
                    date=pd.to_datetime(row['Date']).date(),
                    type=row['Type'],
                    title=row['Title'],
                    message=row['Message'],
                    image=row['Image'],
                    confetti=str(row['Confetti']).strip().lower() == 'yes'
                )
                db.session.add(celebration_entry)

        db.session.commit()
        print("Celebrations updated from Excel!")

        buying_guides_df = pd.read_excel(excel_file, sheet_name="Buying Guide")

        for _, row in buying_guides_df.iterrows():
            existing = BuyingGuide.query.filter_by(
                artist=row['artist'],
                release_title=row['release_title'],
                store_name=row['store_name'],
                product_name=row['product_name'],
                region=row['region']
            ).first()

            release_date = pd.to_datetime(row['release_date'], errors='coerce')
            preorder_date = pd.to_datetime(row['preorder_date'], errors='coerce')

            data = {
                'release_type': row['release_type'] if pd.notna(row['release_type']) else None,
                'release_date': release_date.date() if pd.notna(release_date) else None,
                'preorder_date': preorder_date.date() if pd.notna(preorder_date) else None,
                'cover_image': row['cover_image'] if pd.notna(row['cover_image']) else None,
                'purchase_format': row['purchase_format'] if pd.notna(row['purchase_format']) else None,
                'url': row['url'],
                'display_order': int(row['display_order']) if pd.notna(row['display_order']) else 1,
                'active': bool(row['active']) if pd.notna(row['active']) else True
            }

            if existing:
                for field, value in data.items():
                    setattr(existing, field, value)
            else:
                buying_guide = BuyingGuide(
                    artist=row['artist'],
                    release_title=row['release_title'],
                    store_name=row['store_name'],
                    product_name=row['product_name'],
                    region=row['region'] if pd.notna(row['region']) else None,
                    **data
                )
                db.session.add(buying_guide)

        db.session.commit()
        print("Buying Guide data updated from Excel!")


        voting_guides_df = pd.read_excel(excel_file, sheet_name="Voting Guide")
        for _, row in voting_guides_df.iterrows():
            existing = VotingGuide.query.filter_by(
                platform_name=row['platform_name']
            ).first()
            if not existing:
                voting_guide = VotingGuide(
                    platform_name=row['platform_name'],
                    category=row['category'],
                    description=row.get('description'),
                    website_url=row.get('website_url'),
                    android_url=row.get('android_url'),
                    ios_url=row.get('ios_url'),
                    voting_currency=row.get('voting_currency'),
                    voting_method=row.get('voting_method'),
                    how_to_earn_votes=row.get('how_to_earn_votes'),
                    voting_instructions=row.get('voting_instructions'),
                    voting_rules=row.get('voting_rules'),
                    tutorial_links=row.get('tutorial_links'),
                    image=row.get('image'),
                    display_order=row.get('display_order', 1),
                    last_verified=pd.to_datetime(row.get('last_verified'), errors='coerce').date()
                        if pd.notna(row.get('last_verified')) else None,
                    active=row.get('active', True)
                )
                db.session.add(voting_guide)
        db.session.commit()
        print("Voting Guide data updated from Excel!")


# Run the function to insert the data
insert_data_from_excel()
