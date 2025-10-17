# نظام تتبع نقاط الشبكة في المباني

## نظرة عامة
نظام شامل لإدارة البنية التحتية للشبكات في المباني. يوفر واجهة عربية متجاوبة لإدارة المباني والأدوار والكباين والأجهزة الشبكية مع نظام صلاحيات متعدد المستويات.

## التقنيات المستخدمة
- **Backend**: Flask (Python)
- **Database**: PostgreSQL
- **Frontend**: Bootstrap 5 RTL، jQuery
- **Authentication**: Flask-Login
- **ORM**: SQLAlchemy

## هيكل المشروع
```
├── app.py                 # التطبيق الرئيسي
├── models.py              # نماذج قاعدة البيانات
├── templates/             # قوالب HTML
│   ├── base.html
│   ├── login.html
│   ├── dashboard.html
│   ├── buildings.html
│   ├── floors.html
│   ├── cabinets.html
│   ├── devices.html
│   ├── data_center.html
│   ├── building_points.html
│   ├── point_activity.html
│   ├── statistics.html
│   └── users.html
└── static/
    ├── css/
    │   └── style.css
    └── js/
        └── main.js
```

## الميزات الرئيسية
1. **تسجيل الدخول** مع صلاحيات (Admin, Site, UOSR)
2. **إدارة المباني** والأدوار والكباين
3. **إدارة الأجهزة**: Patch Panel, Access Switch, Distribution Switch, Core Switch
4. **نقاط المباني**: عرض وتعديل نقاط الشبكة
5. **حركة النقاط**: تتبع جميع التعديلات
6. **الإحصائيات**: لوحة معلومات شاملة
7. **إدارة المستخدمين**: إضافة وتعديل المستخدمين والصلاحيات

## حساب المسؤول الافتراضي
- **اسم المستخدم**: admin
- **كلمة المرور**: admin123

## الصلاحيات
- **Admin**: صلاحيات كاملة على جميع أجزاء النظام
- **Site**: صلاحية التعديل في نقاط المباني التي يشرف عليها
- **UOSR**: صلاحية التعديل في نقاط مبنى محدد

## قاعدة البيانات
الجداول الرئيسية:
- users (المستخدمون)
- buildings (المباني)
- floors (الأدوار)
- cabinets (الكباين)
- patch_panels & patch_panel_ports
- access_switches & access_switch_ports
- distribution_switches & distribution_switch_ports
- core_switches & core_switch_ports
- point_activities (سجل الحركة)

## التطوير المستقبلي
- إضافة وظائف الأجهزة المتقدمة (البورتات والربط)
- تصدير التقارير (PDF, Excel)
- رسوم بيانية تفاعلية
- نظام الإشعارات
- بحث متقدم

## التاريخ
- 2025-01-17: إنشاء النظام الأساسي مع المصادقة وإدارة المباني والإحصائيات
