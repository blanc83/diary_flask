from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from .models import db, Diary
from datetime import datetime
from sqlalchemy import func

main = Blueprint('main', __name__)

@main.route('/')
def index():
    if current_user.is_authenticated:
        diaries = Diary.query.filter_by(user_id=current_user.id).order_by(Diary.date.desc()).all()
        total_count = len(diaries)
        return render_template('index.html', diaries=diaries, total_count=total_count)
    return render_template('welcome.html')

@main.route('/diary/new', methods=['GET', 'POST'])
@login_required
def create_diary():
    if request.method == 'POST':
        title = request.form.get('title')
        content = request.form.get('content')
        mood = request.form.get('mood', '-')
        weather = request.form.get('weather', '-')
        date_str = request.form.get('date')
        
        date = datetime.strptime(date_str, '%Y-%m-%d').date() if date_str else datetime.utcnow().date()
        
        new_diary = Diary(user_id=current_user.id, title=title, content=content, mood=mood, weather=weather, date=date)
        db.session.add(new_diary)
        db.session.commit()
        flash('일기가 저장되었습니다.')
        return redirect(url_for('main.index'))
    return render_template('diary_form.html', action='작성')

@main.route('/diary/<int:id>')
@login_required
def view_diary(id):
    diary = Diary.query.get_or_404(id)
    if diary.user_id != current_user.id:
        flash('접근 권한이 없습니다.')
        return redirect(url_for('main.index'))
    return render_template('diary_detail.html', diary=diary)

@main.route('/diary/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit_diary(id):
    diary = Diary.query.get_or_404(id)
    if diary.user_id != current_user.id:
        flash('접근 권한이 없습니다.')
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        diary.title = request.form.get('title')
        diary.content = request.form.get('content')
        diary.mood = request.form.get('mood', '-')
        diary.weather = request.form.get('weather', '-')
        date_str = request.form.get('date')
        if date_str:
            diary.date = datetime.strptime(date_str, '%Y-%m-%d').date()
        
        db.session.commit()
        flash('일기가 수정되었습니다.')
        return redirect(url_for('main.view_diary', id=diary.id))
    
    return render_template('diary_form.html', action='수정', diary=diary)

@main.route('/diary/<int:id>/delete', methods=['POST'])
@login_required
def delete_diary(id):
    diary = Diary.query.get_or_404(id)
    if diary.user_id != current_user.id:
        flash('접근 권한이 없습니다.')
        return redirect(url_for('main.index'))
    
    db.session.delete(diary)
    db.session.commit()
    flash('일기가 삭제되었습니다.')
    return redirect(url_for('main.index'))

@main.route('/search')
@login_required
def search():
    query = request.args.get('q')
    if query:
        diaries = Diary.query.filter(
            Diary.user_id == current_user.id,
            (Diary.title.contains(query) | Diary.content.contains(query))
        ).order_by(Diary.date.desc()).all()
    else:
        diaries = []
    return render_template('index.html', diaries=diaries, search_query=query, total_count=len(diaries))

@main.route('/stats')
@login_required
def stats():
    #기분별
    mood_stats = db.session.query(Diary.mood, func.count(Diary.id)).filter_by(user_id=current_user.id).group_by(Diary.mood).all()
    #날씨별
    weather_stats = db.session.query(Diary.weather, func.count(Diary.id)).filter_by(user_id=current_user.id).group_by(Diary.weather).all()
    return render_template('stats.html', mood_stats=mood_stats, weather_stats=weather_stats)
