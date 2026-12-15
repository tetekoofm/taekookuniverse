from flask import Blueprint, render_template, request
import random
from models import FanProject, BrandAmbassador, FanLetter, FanEvent, Banner, BackgroundMusic
from helpers import get_page_music, get_banners, get_landing
from sqlalchemy import or_


projects_bp = Blueprint("projects", __name__)


@projects_bp.route('/projects')
def projects_landing():
    song_file, song_name = get_page_music("projects")
    return render_template(
        "section_landing.html",
        landing=get_landing("projects"),
        song_file=song_file,
        song_name=song_name
    )

@projects_bp.route('/fanprojects')
def projects():
    fanprojects = FanProject.query.all()
    song_file, song_name = get_page_music("fanprojects")
    return render_template(
        "fanprojects.html", projects=fanprojects,
        song_file=song_file, song_name=song_name, 
        section="projects", section_name="Projects", landing_url="/projects"
    )

@projects_bp.route('/fanevents')
def events():
    page = request.args.get('page', 1, type=int)
    search_term = request.args.get('q', '').strip()

    query = FanEvent.query

    if search_term:
        search = f"%{search_term}%"
        query = query.filter(
            or_(
                FanEvent.title.ilike(search),
                FanEvent.date.ilike(search),
                FanEvent.description.ilike(search),
                FanEvent.trending_tags.ilike(search)
            )
        )

    pagination = query.order_by(FanEvent.date.desc()).paginate(
        page=page,
        per_page=8,
        error_out=False
    )

    banners = get_banners('fanevents')
    song_file, song_name = get_page_music("fanevents")

    return render_template(
        "fanevents.html", events=pagination.items, pagination=pagination, endpoint="projects.events",
        banners=banners, song_file=song_file, song_name=song_name, search_term=search_term, 
        section="projects", section_name="Projects", landing_url="/projects"
    )
    
@projects_bp.route('/fanletters')
def fan_letters_demo():
    page = request.args.get('page', 1, type=int)
    pagination = FanLetter.query.paginate(page=page, per_page=8, error_out=False)
    all_letters = FanLetter.query.all()
    featured_letters = random.sample(all_letters, min(5, len(all_letters)))
    song_file, song_name = get_page_music("fan letters")
    return render_template("fanletters.html", 
        fan_letters=pagination.items,  featured_letters=featured_letters,
        pagination=pagination, endpoint="projects.fan_letters_demo",
        song_file=song_file, song_name=song_name, 
        section="community", section_name="community", landing_url="/community"
    )