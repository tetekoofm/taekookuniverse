from flask import Blueprint, render_template, request, abort
from models import Banner, Fanbase, Discography, Vote, Radio, Promotion, Event, BuyingGuide, VotingGuide
from helpers import get_page_music, get_banners
from flask import abort
from datetime import date
support_bp = Blueprint("support", __name__)

ARTISTS = {
    'tae': 'Taehyung',
    'koo': 'Jungkook'
}

@support_bp.route('/guides/<artist_slug>-shop')
def shop_guide(artist_slug):
    artist = ARTISTS.get(artist_slug)
    if not artist:
        abort(404)

    buying_guides = BuyingGuide.query.filter_by(
        artist=artist,
        active=True
    ).all()

    release_map = {}

    for item in buying_guides:
        if item.release_title not in release_map:
            release_map[item.release_title] = item
        elif item.release_date:
            current_date = release_map[item.release_title].release_date

            if not current_date or item.release_date < current_date:
                release_map[item.release_title] = item

    releases = sorted(
        release_map.values(),
        key=lambda item: item.release_date or date.min,
        reverse=True
    )

    song_file, song_name = get_page_music(f"{artist_slug}-shop")

    return render_template(
        'shop_guide.html',
        artist=artist,
        artist_slug=artist_slug,
        releases=releases,
        buying_guides=buying_guides,
        song_file=song_file,
        song_name=song_name,
        today=date.today()
    )

@support_bp.route('/guides/<artist_slug>-shop/<path:release_title>')
def shop_release(artist_slug, release_title):
    artist = ARTISTS.get(artist_slug)
    if not artist:
        abort(404)

    buying_guides = BuyingGuide.query.filter_by(
        artist=artist,
        release_title=release_title,
        active=True
    ).order_by(
        BuyingGuide.display_order.asc()
    ).all()

    if not buying_guides:
        abort(404)

    store_groups = {}
    for item in buying_guides:
        store_groups.setdefault(item.store_name, []).append(item)
    
    song_file, song_name = get_page_music(f"{artist_slug}-shop")

    return render_template(
        'shop_release.html',
        artist=artist,
        artist_slug=artist_slug,
        release_title=release_title,
        buying_guides=buying_guides,
        store_groups=store_groups,
        song_file=song_file,
        song_name=song_name,
        today=date.today()
    )

@support_bp.route('/guides/voting-platforms')
def voting_platforms():
    voting_guides = VotingGuide.query.filter_by(
        active=True
    ).order_by(
        VotingGuide.display_order.asc(),
        VotingGuide.platform_name.asc()
    ).all()

    category_groups = {}

    for item in voting_guides:
        category_groups.setdefault(item.category, []).append(item)

    song_file, song_name = get_page_music('voting-platforms')

    return render_template(
        'voting_guide.html',
        voting_guides=voting_guides,
        category_groups=category_groups,
        song_file=song_file,
        song_name=song_name
    )

@support_bp.route('/guide')
def guide():
    song_file, song_name = get_page_music("guide")
    return render_template("guide.html", song_file=song_file, song_name=song_name)


@support_bp.route('/donations')
def donations():
    banners = get_banners('donations')
    song_file, song_name = get_page_music("donations")
    return render_template("donations.html", banners=banners, song_file=song_file, song_name=song_name)


@support_bp.route('/fanbases')
def fanbases():
    fanbases = Fanbase.query.all()
    banners = get_banners('fanbases')
    song_file, song_name = get_page_music("fanbases")
    return render_template("fanbases.html", fanbases=fanbases, banners=banners, song_file=song_file, song_name=song_name)


@support_bp.route('/streaming')
def streaming():
    trending_tracks = Discography.query.filter_by(popular=1).all()
    banners = get_banners('streaming')
    song_file, song_name = get_page_music("streaming")
    return render_template("streaming.html", trending_tracks=trending_tracks,banners=banners, song_file=song_file, song_name=song_name)


@support_bp.route('/buying')
def buying():
    banners = get_banners('buying')
    song_file, song_name = get_page_music("buying")
    return render_template("buying.html", banners=banners, song_file=song_file, song_name=song_name)


@support_bp.route('/voting')
def voting():
    banners = get_banners('voting')
    vote_apps = Vote.query.all()
    song_file, song_name = get_page_music("voting")
    return render_template("voting.html", banners=banners, vote_apps=vote_apps, song_file=song_file, song_name=song_name)


@support_bp.route('/radio')
def radio():
    radio_stations = Radio.query.all()
    banners = get_banners('radio')
    song_file, song_name = get_page_music("radio")
    return render_template("radio.html", radio_stations=radio_stations, banners=banners, song_file=song_file, song_name=song_name)

@support_bp.route('/shazam')
def shazam():
    banners = get_banners('shazam')
    song_file, song_name = get_page_music("shazam")
    return render_template("shazam.html", banners=banners, song_file=song_file, song_name=song_name)


@support_bp.route('/brandreputation')
def brandreputation():
    banners = get_banners('brand_reputation').all()
    song_file, song_name = get_page_music("brand_reputation")
    return render_template("brand_reputation.html", banners=banners, song_file=song_file, song_name=song_name)


@support_bp.route('/promotions')
def promotions():
    ads = Promotion.query.order_by(Promotion.year.desc()).all()
    banners = get_banners('promotions')
    song_file, song_name = get_page_music("promotions")
    return render_template("promotions.html", ads=ads, banners=banners, song_file=song_file, song_name=song_name)


@support_bp.route('/endorsements')
def endorsements():
    banners = get_banners('endorsements')
    song_file, song_name = get_page_music("endorsements")
    return render_template("endorsements.html", banners=banners, song_file=song_file, song_name=song_name)

@support_bp.route('/events')
def events():
    page = request.args.get('page', 1, type=int)
    query = Event.query
    pagination = query.order_by(Event.date.desc()).paginate(page=page, per_page=8, error_out=False)
    banners = get_banners('events')
    song_file, song_name = get_page_music("events")
    return render_template("events.html", events=pagination.items, pagination=pagination, endpoint="support.events", banners=banners, song_file=song_file, song_name=song_name)

@support_bp.route('/reporting')
def reporting():
    banners = get_banners('reporting')
    song_file, song_name = get_page_music("reporting")
    return render_template("reporting.html", banners=banners, song_file=song_file, song_name=song_name)

