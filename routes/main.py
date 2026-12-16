from flask import Blueprint, render_template, send_from_directory, send_file, current_app
from models import BackgroundMusic, TKURadio, Celebration, FanProject, Banner, RecentUpdate
import os, random
from helpers import get_page_music, get_celebration_display, get_banners, get_landing
from datetime import date

main_bp = Blueprint("main", __name__)


@main_bp.route('/favicon.png')
def favicon():
    return send_from_directory('static', 'favicon.png', mimetype='image/png')


@main_bp.route('/robots.txt')
def robots():
    return send_from_directory('static', 'robots.txt')


@main_bp.route('/sitemap.xml')
def sitemap():
    return send_file(os.path.join(os.path.dirname(__file__), '..', 'static', 'sitemap.xml'), mimetype='application/xml')


@main_bp.route('/home_soon')
def home_soon():
    image_folder = os.path.join(current_app.static_folder, 'images/home')
    images = [f for f in os.listdir(image_folder) if f.lower().endswith(('jpg','jpeg','png','gif','webp','mp4'))]
    song_file, song_name = get_page_music("home")
    return render_template('home_soon.html', song_file=song_file, song_name=song_name, images=images)


@main_bp.route('/')
def home():
    image_folder = os.path.join(current_app.static_folder, 'images/home/pictureoftheday')
    images = [f for f in os.listdir(image_folder) if f.lower().endswith(('jpg','jpeg','png','gif','webp','mp4'))]
    tk_images = [f for f in images if "_TK." in f.upper()]
    tk_images.sort()

    if tk_images:
        today_seed = date.today().isoformat()
        rng = random.Random(today_seed)
        picture_of_the_day = rng.choice(tk_images)
    else:
        picture_of_the_day = None

    celebrations = Celebration.query.all()
    celebration = None
    for item in celebrations:
        display = get_celebration_display(item)
        if display:
            celebration = display
            break

    celebration_images = []
    if celebration:
        image_key = f"_{celebration['image_key']}."
        celebration_images = sorted([
            f for f in images
            if image_key in f.upper()
        ])

    recent_updates = RecentUpdate.query.filter_by(active=True).order_by(
        RecentUpdate.date_added.desc(),
        RecentUpdate.id.desc()
    ).limit(5).all()

    song_file, song_name = get_page_music("home")
    banners = get_banners('home')
    return render_template('home.html', song_file=song_file, song_name=song_name, picture_of_the_day=picture_of_the_day, 
            celebration=celebration, celebration_images=celebration_images, banners=banners, recent_updates=recent_updates
    )

@main_bp.route('/meet-tae')
def meet_tae():
    song_file, song_name = get_page_music("meet tae")
    return render_template("meettae.html", song_file=song_file, song_name=song_name
    )


@main_bp.route('/meet-koo')
def meet_koo():
    song_file, song_name = get_page_music("meet koo")
    return render_template("meetkoo.html", song_file=song_file, song_name=song_name
    )


@main_bp.route('/termsandconditions')
def termsandconditions():
    return render_template("termsandconditions.html")


@main_bp.route('/tkuworld')
def tkuworld():
    song_file, song_name = get_page_music("tkuworld")
    return render_template(
        "section_landing.html", landing=get_landing("tkuworld"),
        song_file=song_file, song_name=song_name
    )

@main_bp.route('/community')
def community():
    song_file, song_name = get_page_music("community")
    return render_template(
        "section_landing.html", landing=get_landing("community"),
        song_file=song_file, song_name=song_name
    )

@main_bp.route('/pride')
def pride():
    song_file, song_name = get_page_music("pride")
    return render_template(
        "pride.html", song_file=song_file, song_name=song_name, 
        section="community", section_name="community", landing_url="/community"
    )


@main_bp.route('/demo')
def demo():
    image_folder = os.path.join(current_app.static_folder, 'images/home/pictureoftheday')
    images = [f for f in os.listdir(image_folder) if f.lower().endswith(('jpg','jpeg','png','gif','webp','mp4'))]
    random.shuffle(images)
    projects = Project.query.order_by(Project.date.desc()).all()
    song_file, song_name = get_page_music("home")
    return render_template('Demo.html', song_file=song_file, song_name=song_name,
        images=images, projects=projects
    )
