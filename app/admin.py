from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from .models import db, User, Diary
from functools import wraps
from sqlalchemy import func
from datetime import timedelta

admin = Blueprint('admin', __name__, url_prefix='/admin')

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash('관리자 권한이 필요합니다.')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

@admin.route('/')
@login_required
@admin_required
def index():
    user_count = User.query.count()
    diary_count = Diary.query.count()
    users = User.query.all()
    return render_template('admin/index.html', user_count=user_count, diary_count=diary_count, users=users)

@admin.route('/user/<int:id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_user(id):
    user = User.query.get_or_404(id)
    if user.is_admin:
        flash('관리자 계정은 삭제할 수 없습니다.')
        return redirect(url_for('admin.index'))
    
    Diary.query.filter_by(user_id=user.id).delete()
    db.session.delete(user)
    db.session.commit()
    flash(f'사용자 {user.username} 계정이 삭제되었습니다.')
    return redirect(url_for('admin.index'))

@admin.route('/diaries')
@login_required
@admin_required
def list_diaries():
    #일기 작성 수
    user_diary_counts = db.session.query(
        User.username, 
        func.count(Diary.id).label('count')
    ).outerjoin(Diary).group_by(User.id).all()
    
    #전체 일기목록
    diaries = Diary.query.order_by(Diary.created_at.desc()).all()
    
    def to_kst(dt):
        return dt + timedelta(hours=9)

    return render_template('admin/diaries.html', 
                           user_diary_counts=user_diary_counts, 
                           diaries=diaries, 
                           to_kst=to_kst)
