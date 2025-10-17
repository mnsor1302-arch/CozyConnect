from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    employee_name = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(20), nullable=False)
    building_id = db.Column(db.Integer, db.ForeignKey('buildings.id'), nullable=True)
    supervisor_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    allowed_pages = db.Column(db.Text, nullable=True)
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    building = db.relationship('Building', backref='uosr_users', foreign_keys=[building_id])
    supervisor = db.relationship('User', remote_side=[id], backref='supervised_users')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Building(db.Model):
    __tablename__ = 'buildings'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    code = db.Column(db.String(50), unique=True, nullable=False)
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    floors = db.relationship('Floor', backref='building', lazy=True, cascade='all, delete-orphan')

class Floor(db.Model):
    __tablename__ = 'floors'
    id = db.Column(db.Integer, primary_key=True)
    building_id = db.Column(db.Integer, db.ForeignKey('buildings.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    code = db.Column(db.String(50), nullable=False)
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    cabinets = db.relationship('Cabinet', backref='floor', lazy=True, cascade='all, delete-orphan')

class Cabinet(db.Model):
    __tablename__ = 'cabinets'
    id = db.Column(db.Integer, primary_key=True)
    floor_id = db.Column(db.Integer, db.ForeignKey('floors.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    patch_panels = db.relationship('PatchPanel', backref='cabinet', lazy=True, cascade='all, delete-orphan')
    access_switches = db.relationship('AccessSwitch', backref='cabinet', lazy=True, cascade='all, delete-orphan')
    distribution_switches = db.relationship('DistributionSwitch', backref='cabinet', lazy=True, cascade='all, delete-orphan')

class PatchPanel(db.Model):
    __tablename__ = 'patch_panels'
    id = db.Column(db.Integer, primary_key=True)
    cabinet_id = db.Column(db.Integer, db.ForeignKey('cabinets.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    code = db.Column(db.String(50), nullable=False)
    port_count = db.Column(db.Integer, nullable=False)
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    ports = db.relationship('PatchPanelPort', backref='patch_panel', lazy=True, cascade='all, delete-orphan')

class PatchPanelPort(db.Model):
    __tablename__ = 'patch_panel_ports'
    id = db.Column(db.Integer, primary_key=True)
    patch_panel_id = db.Column(db.Integer, db.ForeignKey('patch_panels.id'), nullable=False)
    port_number = db.Column(db.Integer, nullable=False)
    point_number = db.Column(db.String(100), nullable=False)
    user_name = db.Column(db.String(100), nullable=True)
    location = db.Column(db.String(200), nullable=True)
    access_switch_port = db.Column(db.String(100), nullable=True)
    ip_address = db.Column(db.String(50), nullable=True)
    is_reserved = db.Column(db.Boolean, default=False)
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class AccessSwitch(db.Model):
    __tablename__ = 'access_switches'
    id = db.Column(db.Integer, primary_key=True)
    cabinet_id = db.Column(db.Integer, db.ForeignKey('cabinets.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    code = db.Column(db.String(50), nullable=False)
    ip_address = db.Column(db.String(50), nullable=False)
    port_count = db.Column(db.Integer, nullable=False)
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    ports = db.relationship('AccessSwitchPort', backref='access_switch', lazy=True, cascade='all, delete-orphan')

class AccessSwitchPort(db.Model):
    __tablename__ = 'access_switch_ports'
    id = db.Column(db.Integer, primary_key=True)
    access_switch_id = db.Column(db.Integer, db.ForeignKey('access_switches.id'), nullable=False)
    port_number = db.Column(db.Integer, nullable=False)
    port_type = db.Column(db.String(20), nullable=False)
    point_number = db.Column(db.String(100), nullable=True)
    user_name = db.Column(db.String(100), nullable=True)
    location = db.Column(db.String(200), nullable=True)
    is_reserved = db.Column(db.Boolean, default=False)
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class DistributionSwitch(db.Model):
    __tablename__ = 'distribution_switches'
    id = db.Column(db.Integer, primary_key=True)
    cabinet_id = db.Column(db.Integer, db.ForeignKey('cabinets.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    code = db.Column(db.String(50), nullable=False)
    ip_address = db.Column(db.String(50), nullable=False)
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    ports = db.relationship('DistributionSwitchPort', backref='distribution_switch', lazy=True, cascade='all, delete-orphan')

class DistributionSwitchPort(db.Model):
    __tablename__ = 'distribution_switch_ports'
    id = db.Column(db.Integer, primary_key=True)
    distribution_switch_id = db.Column(db.Integer, db.ForeignKey('distribution_switches.id'), nullable=False)
    port_number = db.Column(db.Integer, nullable=False)
    port_type = db.Column(db.String(20), nullable=False)
    connected_access_switch_id = db.Column(db.Integer, db.ForeignKey('access_switches.id'), nullable=True)
    connected_port_number = db.Column(db.Integer, nullable=True)
    is_reserved = db.Column(db.Boolean, default=False)
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    connected_access_switch = db.relationship('AccessSwitch', backref='distribution_connections')

class CoreSwitch(db.Model):
    __tablename__ = 'core_switches'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    network_port_count = db.Column(db.Integer, nullable=False)
    fiber_port_count = db.Column(db.Integer, nullable=False)
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    ports = db.relationship('CoreSwitchPort', backref='core_switch', lazy=True, cascade='all, delete-orphan')

class CoreSwitchPort(db.Model):
    __tablename__ = 'core_switch_ports'
    id = db.Column(db.Integer, primary_key=True)
    core_switch_id = db.Column(db.Integer, db.ForeignKey('core_switches.id'), nullable=False)
    port_number = db.Column(db.Integer, nullable=False)
    port_type = db.Column(db.String(20), nullable=False)
    connected_distribution_switch_id = db.Column(db.Integer, db.ForeignKey('distribution_switches.id'), nullable=True)
    connected_port_number = db.Column(db.Integer, nullable=True)
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    connected_distribution_switch = db.relationship('DistributionSwitch', backref='core_connections')

class PointActivity(db.Model):
    __tablename__ = 'point_activities'
    id = db.Column(db.Integer, primary_key=True)
    point_number = db.Column(db.String(100), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    activity_type = db.Column(db.String(50), nullable=False)
    field_changed = db.Column(db.String(50), nullable=True)
    old_value = db.Column(db.String(200), nullable=True)
    new_value = db.Column(db.String(200), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    user = db.relationship('User', backref='activities')
