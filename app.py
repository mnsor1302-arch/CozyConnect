import os
from flask import Flask, render_template, redirect, url_for, request, flash, jsonify
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_wtf.csrf import CSRFProtect
from functools import wraps
from models import db, User, Building, Floor, Cabinet, PatchPanel, PatchPanelPort, AccessSwitch, AccessSwitchPort, DistributionSwitch, DistributionSwitchPort, CoreSwitch, CoreSwitchPort, PointActivity
from flask_migrate import Migrate
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SESSION_SECRET', 'dev-secret-key-change-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['WTF_CSRF_ENABLED'] = True
app.config['WTF_CSRF_TIME_LIMIT'] = None

csrf = CSRFProtect(app)
db.init_app(app)
migrate = Migrate(app, db)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'Admin':
            flash('ليس لديك صلاحية للوصول إلى هذه الصفحة', 'danger')
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated_function

def site_or_admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role not in ['Admin', 'Site']:
            flash('ليس لديك صلاحية للوصول إلى هذه الصفحة', 'danger')
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            login_user(user)
            flash(f'أهلاً بك {user.employee_name}', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('اسم المستخدم أو كلمة المرور غير صحيحة', 'danger')
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('تم تسجيل الخروج بنجاح', 'success')
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html')

@app.route('/buildings')
@login_required
@admin_required
def buildings():
    buildings = Building.query.order_by(Building.code).all()
    return render_template('buildings.html', buildings=buildings)

@app.route('/buildings/add', methods=['POST'])
@login_required
@admin_required
def add_building():
    try:
        name = request.form.get('name')
        code = request.form.get('code')
        notes = request.form.get('notes', '')
        
        if Building.query.filter_by(code=code).first():
            return jsonify({'success': False, 'message': 'رمز المبنى موجود مسبقاً'}), 400
        
        building = Building(name=name, code=code, notes=notes)
        db.session.add(building)
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'تمت إضافة المبنى بنجاح'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/buildings/<int:id>/edit', methods=['POST'])
@login_required
@admin_required
def edit_building(id):
    try:
        building = Building.query.get_or_404(id)
        building.name = request.form.get('name')
        building.notes = request.form.get('notes', '')
        
        new_code = request.form.get('code')
        if new_code != building.code:
            if Building.query.filter_by(code=new_code).first():
                return jsonify({'success': False, 'message': 'رمز المبنى موجود مسبقاً'}), 400
            building.code = new_code
        
        db.session.commit()
        return jsonify({'success': True, 'message': 'تم تعديل المبنى بنجاح'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/buildings/<int:id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_building(id):
    try:
        building = Building.query.get_or_404(id)
        db.session.delete(building)
        db.session.commit()
        return jsonify({'success': True, 'message': 'تم حذف المبنى بنجاح'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/buildings/<int:building_id>/floors')
@login_required
@admin_required
def floors(building_id):
    building = Building.query.get_or_404(building_id)
    floors = Floor.query.filter_by(building_id=building_id).order_by(Floor.code).all()
    return render_template('floors.html', building=building, floors=floors)

@app.route('/buildings/<int:building_id>/floors/add', methods=['POST'])
@login_required
@admin_required
def add_floor(building_id):
    try:
        building = Building.query.get_or_404(building_id)
        name = request.form.get('name')
        code = request.form.get('code')
        notes = request.form.get('notes', '')
        
        floor = Floor(building_id=building_id, name=name, code=code, notes=notes)
        db.session.add(floor)
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'تمت إضافة الدور بنجاح'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/floors/<int:id>/edit', methods=['POST'])
@login_required
@admin_required
def edit_floor(id):
    try:
        floor = Floor.query.get_or_404(id)
        floor.name = request.form.get('name')
        floor.code = request.form.get('code')
        floor.notes = request.form.get('notes', '')
        
        db.session.commit()
        return jsonify({'success': True, 'message': 'تم تعديل الدور بنجاح'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/floors/<int:id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_floor(id):
    try:
        floor = Floor.query.get_or_404(id)
        db.session.delete(floor)
        db.session.commit()
        return jsonify({'success': True, 'message': 'تم حذف الدور بنجاح'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/floors/<int:floor_id>/cabinets')
@login_required
@admin_required
def cabinets(floor_id):
    floor = Floor.query.get_or_404(floor_id)
    cabinets = Cabinet.query.filter_by(floor_id=floor_id).order_by(Cabinet.name).all()
    return render_template('cabinets.html', floor=floor, cabinets=cabinets)

@app.route('/floors/<int:floor_id>/cabinets/add', methods=['POST'])
@login_required
@admin_required
def add_cabinet(floor_id):
    try:
        floor = Floor.query.get_or_404(floor_id)
        name = request.form.get('name')
        notes = request.form.get('notes', '')
        
        cabinet = Cabinet(floor_id=floor_id, name=name, notes=notes)
        db.session.add(cabinet)
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'تمت إضافة الكبينة بنجاح'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/cabinets/<int:id>/edit', methods=['POST'])
@login_required
@admin_required
def edit_cabinet(id):
    try:
        cabinet = Cabinet.query.get_or_404(id)
        cabinet.name = request.form.get('name')
        cabinet.notes = request.form.get('notes', '')
        
        db.session.commit()
        return jsonify({'success': True, 'message': 'تم تعديل الكبينة بنجاح'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/cabinets/<int:id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_cabinet(id):
    try:
        cabinet = Cabinet.query.get_or_404(id)
        db.session.delete(cabinet)
        db.session.commit()
        return jsonify({'success': True, 'message': 'تم حذف الكبينة بنجاح'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/cabinets/<int:cabinet_id>/devices')
@login_required
@admin_required
def devices(cabinet_id):
    cabinet = Cabinet.query.get_or_404(cabinet_id)
    patch_panels = PatchPanel.query.filter_by(cabinet_id=cabinet_id).order_by(PatchPanel.code).all()
    access_switches = AccessSwitch.query.filter_by(cabinet_id=cabinet_id).order_by(AccessSwitch.code).all()
    distribution_switches = DistributionSwitch.query.filter_by(cabinet_id=cabinet_id).order_by(DistributionSwitch.code).all()
    
    return render_template('devices.html', 
                         cabinet=cabinet, 
                         patch_panels=patch_panels,
                         access_switches=access_switches,
                         distribution_switches=distribution_switches)

@app.route('/data-center')
@login_required
@admin_required
def data_center():
    core_switches = CoreSwitch.query.all()
    return render_template('data_center.html', core_switches=core_switches)

@app.route('/building-points')
@login_required
def building_points():
    if current_user.role == 'Admin':
        buildings = Building.query.order_by(Building.code).all()
    elif current_user.role == 'UOSR':
        buildings = [current_user.building] if current_user.building else []
    else:
        buildings = []
    
    return render_template('building_points.html', buildings=buildings)

@app.route('/point-activity')
@login_required
def point_activity():
    activities = PointActivity.query.order_by(PointActivity.created_at.desc()).limit(100).all()
    return render_template('point_activity.html', activities=activities)

@app.route('/statistics')
@login_required
def statistics():
    total_buildings = Building.query.count()
    total_patch_panels = PatchPanel.query.count()
    total_access_switches = AccessSwitch.query.count()
    total_distribution_switches = DistributionSwitch.query.count()
    
    buildings = Building.query.all()
    building_stats = []
    
    for building in buildings:
        floors_count = Floor.query.join(Building).filter(Building.id == building.id).count()
        
        patch_panels_count = db.session.query(PatchPanel).join(Cabinet).join(Floor).join(Building).filter(Building.id == building.id).count()
        access_switches_count = db.session.query(AccessSwitch).join(Cabinet).join(Floor).join(Building).filter(Building.id == building.id).count()
        distribution_switches_count = db.session.query(DistributionSwitch).join(Cabinet).join(Floor).join(Building).filter(Building.id == building.id).count()
        
        building_stats.append({
            'building': building,
            'floors': floors_count,
            'patch_panels': patch_panels_count,
            'access_switches': access_switches_count,
            'distribution_switches': distribution_switches_count
        })
    
    return render_template('statistics.html', 
                         total_buildings=total_buildings,
                         total_patch_panels=total_patch_panels,
                         total_access_switches=total_access_switches,
                         total_distribution_switches=total_distribution_switches,
                         building_stats=building_stats)

@app.route('/users')
@login_required
@admin_required
def users():
    users = User.query.all()
    buildings = Building.query.order_by(Building.code).all()
    uosr_users = User.query.filter_by(role='UOSR').all()
    return render_template('users.html', users=users, buildings=buildings, uosr_users=uosr_users)

@app.route('/users/add', methods=['POST'])
@login_required
@admin_required
def add_user():
    try:
        username = request.form.get('username')
        password = request.form.get('password')
        employee_name = request.form.get('employee_name')
        role = request.form.get('role')
        notes = request.form.get('notes', '')
        
        if User.query.filter_by(username=username).first():
            return jsonify({'success': False, 'message': 'اسم المستخدم موجود مسبقاً'}), 400
        
        user = User(username=username, employee_name=employee_name, role=role, notes=notes)
        user.set_password(password)
        
        if role == 'UOSR':
            building_id = request.form.get('building_id')
            if building_id:
                user.building_id = int(building_id)
        
        if role == 'Site':
            supervisor_id = request.form.get('supervisor_id')
            if supervisor_id:
                user.supervisor_id = int(supervisor_id)
            
            allowed_pages = request.form.getlist('allowed_pages')
            user.allowed_pages = ','.join(allowed_pages) if allowed_pages else ''
        
        db.session.add(user)
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'تمت إضافة المستخدم بنجاح'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/users/<int:id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_user(id):
    try:
        user = User.query.get_or_404(id)
        db.session.delete(user)
        db.session.commit()
        return jsonify({'success': True, 'message': 'تم حذف المستخدم بنجاح'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        
        if not User.query.filter_by(username='admin').first():
            admin = User(username='admin', employee_name='المسؤول', role='Admin')
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            print('تم إنشاء مستخدم admin بكلمة المرور: admin123')
    
    app.run(host='0.0.0.0', port=5000, debug=True)
