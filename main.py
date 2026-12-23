# -*- coding: utf-8 -*-
"""
سامانه هوشمند نوبت‌دهی و پرونده الکترونیکی دامپزشکی
نسخه آغازین قابل توسعه - Python + Kivy + SQLite
"""
import os
import sqlite3
from datetime import datetime

from kivy.app import App
from kivy.lang import Builder
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.popup import Popup
from kivy.uix.label import Label
from kivy.uix.boxlayout import BoxLayout
from kivy.core.text import LabelBase, Label as CoreLabel
from kivy.core.window import Window
from kivy.metrics import dp, sp
from kivy.properties import StringProperty
from kivy.uix.textinput import TextInput
from kivy.utils import platform

# نمایش صحیح حروف فارسی
import arabic_reshaper
from bidi.algorithm import get_display

def fa(text):
    return get_display(arabic_reshaper.reshape(str(text)))

BASE = os.path.dirname(os.path.abspath(__file__))
# فونت فارسی به‌جای فونت پیش‌فرض Kivy
LabelBase.register(name="Roboto",
                   fn_regular=os.path.join(BASE, "Vazirmatn-Regular.ttf"),
                   fn_bold=os.path.join(BASE, "Vazirmatn-Bold.ttf"))

DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")

def wrap_fa(text, width, size):
    """شکستن خط پیش از راست‌به‌چپ کردن، تا ترتیب سطرها به هم نریزد"""
    measure = CoreLabel(font_size=size)
    lines = []
    for paragraph in text.split("\n"):
        line = ""
        for word in paragraph.split():
            candidate = (line + " " + word).strip()
            if line and measure.get_extents(fa(candidate))[0] > width:
                lines.append(line)
                line = word
            else:
                line = candidate
        lines.append(line)
    return "\n".join(fa(x) for x in lines)

class FaInput(TextInput):
    """متن واقعی در raw نگه داشته می‌شود و text فقط شکل نمایشی آن است"""
    raw = StringProperty("")

    def _show(self):
        self.text = self.raw if self.password else fa(self.raw)
        self.cursor = (len(self.text), 0)

    def insert_text(self, substring, from_undo=False):
        self.raw += substring.replace("\n", "")
        self._show()

    def do_backspace(self, from_undo=False, mode="bkspc"):
        self.raw = self.raw[:-1]
        self._show()

    def delete_selection(self, from_undo=False):
        self.cancel_selection()
        self.raw = ""
        self._show()

KV = r"""
#:import dp kivy.metrics.dp
<MainButton@Button>:
    size_hint_y: None
    height: dp(48)
    background_normal: ''
    background_color: (0.05, 0.48, 0.43, 1)
    color: (1,1,1,1)
    font_size: '16sp'

<MainInput@FaInput>:
    halign: 'right'
    keyboard_suggestions: False
    write_tab: False
    size_hint_y: None
    height: dp(46)
    multiline: False
    padding: dp(12), dp(12)
    font_size: '15sp'
    background_normal: ''
    background_active: ''
    background_color: (0.95,0.97,0.97,1)
    foreground_color: (0.12,0.18,0.18,1)
    hint_text_color: (0.4,0.48,0.48,1)

<TitleLabel@Label>:
    size_hint_y: None
    height: dp(48)
    color: (0.04,0.30,0.28,1)
    font_size: '21sp'
    bold: True

<SmallLabel@Label>:
    size_hint_y: None
    height: dp(34)
    color: (0.15,0.22,0.22,1)
    font_size: '14sp'

ScreenManager:
    LoginScreen:
    HomeScreen:
    PetsScreen:
    AppointmentScreen:
    RecordsScreen:
    AssistantScreen:

<LoginScreen>:
    name: 'login'
    BoxLayout:
        orientation: 'vertical'
        padding: dp(24)
        spacing: dp(12)
        canvas.before:
            Color:
                rgba: (0.91,0.96,0.95,1)
            Rectangle:
                pos: self.pos
                size: self.size
        Widget:
            size_hint_y: 0.5
        TitleLabel:
            text: app.fa('پت‌یار')
        SmallLabel:
            text: app.fa('سامانه هوشمند نوبت‌دهی و پرونده الکترونیکی')
            size_hint_y: None
            height: dp(48)
        MainInput:
            id: username
            hint_text: app.fa('نام کاربری')
        MainInput:
            id: password
            hint_text: app.fa('گذرواژه')
            password: True
        MainButton:
            text: app.fa('ورود به سامانه')
            on_release: app.login(username.raw, password.raw)
        MainButton:
            text: app.fa('ثبت‌نام صاحب حیوان')
            background_color: (0.22,0.42,0.58,1)
            on_release: app.register_owner(username.raw, password.raw)
        SmallLabel:
            text: app.fa('برای ورود آزمایشی: admin / 1234')
            color: (0.38,0.43,0.43,1)
        Widget:
            size_hint_y: 0.5

<HomeScreen>:
    name: 'home'
    BoxLayout:
        orientation: 'vertical'
        padding: dp(18)
        spacing: dp(10)
        canvas.before:
            Color:
                rgba: (0.96,0.98,0.98,1)
            Rectangle:
                pos: self.pos
                size: self.size
        TitleLabel:
            text: app.fa('داشبورد دامپزشکی')
        SmallLabel:
            id: welcome
            text: app.fa('به سامانه خوش آمدید')
        MainButton:
            text: app.fa('مدیریت حیوانات من')
            on_release: app.root.current = 'pets'
        MainButton:
            text: app.fa('درخواست نوبت دامپزشکی')
            on_release: app.root.current = 'appointment'
        MainButton:
            text: app.fa('پرونده‌های درمانی')
            on_release: app.root.current = 'records'
        MainButton:
            text: app.fa('دستیار هوشمند')
            on_release: app.root.current = 'assistant'
        MainButton:
            text: app.fa('خروج از حساب')
            background_color: (0.55,0.25,0.25,1)
            on_release: app.logout()
        Widget:

<PetsScreen>:
    name: 'pets'
    BoxLayout:
        orientation: 'vertical'
        padding: dp(16)
        spacing: dp(8)
        TitleLabel:
            text: app.fa('حیوانات ثبت‌شده')
        MainInput:
            id: pet_name
            hint_text: app.fa('نام حیوان')
        MainInput:
            id: pet_type
            hint_text: app.fa('نوع حیوان؛ مثال: سگ، گربه')
        MainInput:
            id: breed
            hint_text: app.fa('نژاد')
        MainInput:
            id: age
            hint_text: app.fa('سن')
        MainInput:
            id: sex
            hint_text: app.fa('جنسیت')
        MainButton:
            text: app.fa('ثبت حیوان')
            on_release: app.add_pet(pet_name.raw, pet_type.raw, breed.raw, age.raw, sex.raw)
        ScrollView:
            Label:
                id: pet_list
                text: app.fa('هنوز حیوانی ثبت نشده است')
                size_hint_y: None
                height: self.texture_size[1] + dp(20)
                text_size: self.width, None
                padding: dp(6), 0
                halign: 'right'
                valign: 'top'
                color: (0.12,0.18,0.18,1)
        MainButton:
            text: app.fa('بازگشت')
            on_release: app.root.current = 'home'

<AppointmentScreen>:
    name: 'appointment'
    BoxLayout:
        orientation: 'vertical'
        padding: dp(16)
        spacing: dp(8)
        TitleLabel:
            text: app.fa('درخواست نوبت')
        MainInput:
            id: pet_id
            hint_text: app.fa('شناسه حیوان')
        MainInput:
            id: doctor
            hint_text: app.fa('نام دامپزشک یا تخصص')
        MainInput:
            id: date
            hint_text: app.fa('تاریخ و ساعت؛ مثال 1405/02/20 - 10:30')
        MainInput:
            id: reason
            hint_text: app.fa('علت مراجعه')
        MainButton:
            text: app.fa('ثبت درخواست نوبت')
            on_release: app.add_appointment(pet_id.raw, doctor.raw, date.raw, reason.raw)
        ScrollView:
            Label:
                id: appointment_list
                text: app.fa('درخواستی ثبت نشده است')
                size_hint_y: None
                height: self.texture_size[1] + dp(20)
                text_size: self.width, None
                padding: dp(6), 0
                halign: 'right'
                color: (0.12,0.18,0.18,1)
        MainButton:
            text: app.fa('بازگشت')
            on_release: app.root.current = 'home'

<RecordsScreen>:
    name: 'records'
    BoxLayout:
        orientation: 'vertical'
        padding: dp(16)
        spacing: dp(8)
        TitleLabel:
            text: app.fa('پرونده الکترونیکی درمان')
        MainInput:
            id: record_pet
            hint_text: app.fa('شناسه حیوان')
        MainInput:
            id: diagnosis
            hint_text: app.fa('تشخیص دامپزشک')
        MainInput:
            id: treatment
            hint_text: app.fa('درمان و دارو')
        MainInput:
            id: vaccine
            hint_text: app.fa('واکسن یا اقدام پیشگیرانه')
        MainButton:
            text: app.fa('ثبت سابقه درمانی')
            on_release: app.add_record(record_pet.raw, diagnosis.raw, treatment.raw, vaccine.raw)
        ScrollView:
            Label:
                id: record_list
                text: app.fa('سابقه‌ای ثبت نشده است')
                size_hint_y: None
                height: self.texture_size[1] + dp(20)
                text_size: self.width, None
                padding: dp(6), 0
                halign: 'right'
                color: (0.12,0.18,0.18,1)
        MainButton:
            text: app.fa('بازگشت')
            on_release: app.root.current = 'home'

<AssistantScreen>:
    name: 'assistant'
    BoxLayout:
        orientation: 'vertical'
        padding: dp(16)
        spacing: dp(8)
        TitleLabel:
            text: app.fa('دستیار هوشمند دامپزشکی')
        Label:
            text: app.wrap('سؤالتان را درباره مراقبت عمومی، واکسیناسیون یا نوبت‌دهی بنویسید.')
            halign: 'center'
            text_size: self.width, None
            padding: dp(6), 0
            size_hint_y: None
            height: dp(55)
            color: (0.15,0.22,0.22,1)
        MainInput:
            id: question
            hint_text: app.fa('متن پرسش شما')
        MainButton:
            text: app.fa('دریافت پاسخ')
            on_release: app.ask_assistant(question.raw)
        ScrollView:
            Label:
                id: answer
                text: app.fa('پاسخ دستیار در این قسمت نمایش داده می‌شود.')
                size_hint_y: None
                height: self.texture_size[1] + dp(30)
                text_size: self.width, None
                padding: dp(6), 0
                halign: 'right'
                color: (0.12,0.18,0.18,1)
        MainButton:
            text: app.fa('بازگشت')
            on_release: app.root.current = 'home'
"""

class LoginScreen(Screen): pass
class HomeScreen(Screen): pass
class PetsScreen(Screen): pass
class AppointmentScreen(Screen): pass
class RecordsScreen(Screen): pass
class AssistantScreen(Screen): pass

class VeterinaryApp(App):
    def show(self, screen, widget_id, text):
        label = self.root.get_screen(screen).ids[widget_id]
        label.text = wrap_fa(text, Window.width - dp(56), sp(15))

    def build(self):
        self.title = "پت‌یار"
        self.current_user = None
        Window.softinput_mode = "below_target"
        Window.clearcolor = (0.96, 0.98, 0.98, 1)
        self.db_path = os.path.join(self.user_data_dir, "veterinary.db")
        self.init_db()
        return Builder.load_string(KV)

    def fa(self, text):
        return fa(text)

    def wrap(self, text):
        return wrap_fa(text, Window.width - dp(56), sp(15))

    def init_db(self):
        con = sqlite3.connect(self.db_path)
        cur = con.cursor()
        cur.executescript("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'owner'
        );
        CREATE TABLE IF NOT EXISTS pets(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            owner_id INTEGER NOT NULL,
            name TEXT, animal_type TEXT, breed TEXT, age TEXT, sex TEXT
        );
        CREATE TABLE IF NOT EXISTS appointments(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            owner_id INTEGER NOT NULL,
            pet_id INTEGER, doctor TEXT, visit_date TEXT, reason TEXT,
            status TEXT DEFAULT 'در انتظار تأیید'
        );
        CREATE TABLE IF NOT EXISTS records(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pet_id INTEGER, diagnosis TEXT, treatment TEXT, vaccine TEXT,
            created_at TEXT
        );
        """)
        cur.execute("INSERT OR IGNORE INTO users(username,password,role) VALUES(?,?,?)",
                    ("admin", "1234", "admin"))
        con.commit()
        con.close()

    def db(self):
        return sqlite3.connect(self.db_path)

    def popup(self, message, title="پیام"):
        box = BoxLayout(orientation="vertical", padding=12, spacing=12)
        box.add_widget(Label(text=wrap_fa(message, Window.width * .75, sp(15)), font_size="15sp", halign="center"))
        from kivy.uix.button import Button
        btn = Button(text=fa("متوجه شدم"), size_hint_y=None, height=dp(44))
        box.add_widget(btn)
        pop = Popup(title=fa(title), content=box, size_hint=(.85,.35))
        btn.bind(on_release=pop.dismiss)
        pop.open()

    def login(self, username, password):
        con = self.db()
        row = con.execute("SELECT id,username,role FROM users WHERE username=? AND password=?",
                          (username.strip(), password.translate(DIGITS))).fetchone()
        con.close()
        if not row:
            self.popup("نام کاربری یا گذرواژه صحیح نیست.")
            return
        self.current_user = row
        self.root.current = "home"
        self.root.get_screen("home").ids.welcome.text = fa("خوش آمدید، " + row[1])
        self.refresh_lists()

    def register_owner(self, username, password):
        if len(username.strip()) < 3 or len(password) < 4:
            self.popup("نام کاربری حداقل ۳ و گذرواژه حداقل ۴ نویسه باشد.")
            return
        con = self.db()
        try:
            con.execute("INSERT INTO users(username,password,role) VALUES(?,?,?)",
                        (username.strip(), password.translate(DIGITS), "owner"))
            con.commit()
            self.popup("ثبت‌نام انجام شد. اکنون وارد شوید.")
        except sqlite3.IntegrityError:
            self.popup("این نام کاربری قبلاً ثبت شده است.")
        finally:
            con.close()

    def logout(self):
        self.current_user = None
        self.root.current = "login"

    def add_pet(self, name, animal_type, breed, age, sex):
        if not self.current_user:
            return
        if not name.strip() or not animal_type.strip():
            self.popup("نام و نوع حیوان را وارد کنید.")
            return
        con = self.db()
        con.execute("INSERT INTO pets(owner_id,name,animal_type,breed,age,sex) VALUES(?,?,?,?,?,?)",
                    (self.current_user[0], name, animal_type, breed, age, sex))
        con.commit()
        con.close()
        self.popup("اطلاعات حیوان ثبت شد.")
        self.refresh_lists()

    def add_appointment(self, pet_id, doctor, date, reason):
        pet_id = pet_id.translate(DIGITS)
        if not self.current_user:
            return
        if not pet_id.strip() or not date.strip():
            self.popup("شناسه حیوان و تاریخ نوبت الزامی است.")
            return
        con = self.db()
        con.execute("""INSERT INTO appointments(owner_id,pet_id,doctor,visit_date,reason)
                       VALUES(?,?,?,?,?)""",
                    (self.current_user[0], pet_id, doctor, date, reason))
        con.commit()
        con.close()
        self.popup("درخواست نوبت ثبت شد.")
        self.refresh_lists()

    def add_record(self, pet_id, diagnosis, treatment, vaccine):
        pet_id = pet_id.translate(DIGITS)
        if not pet_id.strip():
            self.popup("شناسه حیوان را وارد کنید.")
            return
        con = self.db()
        con.execute("""INSERT INTO records(pet_id,diagnosis,treatment,vaccine,created_at)
                       VALUES(?,?,?,?,?)""",
                    (pet_id, diagnosis, treatment, vaccine,
                     datetime.now().strftime("%Y-%m-%d %H:%M")))
        con.commit()
        con.close()
        self.popup("سابقه درمانی ثبت شد.")
        self.refresh_lists()

    def refresh_lists(self):
        if not self.current_user:
            return
        uid = self.current_user[0]
        con = self.db()
        pets = con.execute("SELECT id,name,animal_type,breed,age,sex FROM pets WHERE owner_id=?",
                           (uid,)).fetchall()
        pet_text = "\n".join([f"شناسه: {p[0]} | {p[1]} | {p[2]} | نژاد: {p[3]} | سن: {p[4]} | جنسیت: {p[5]}" for p in pets])
        appointments = con.execute("SELECT id,pet_id,doctor,visit_date,reason,status FROM appointments WHERE owner_id=?",
                                    (uid,)).fetchall()
        ap_text = "\n".join([f"نوبت {a[0]} | حیوان: {a[1]} | دامپزشک: {a[2]} | زمان: {a[3]} | وضعیت: {a[5]}" for a in appointments])
        records = con.execute("""SELECT r.id,r.pet_id,r.diagnosis,r.treatment,r.vaccine,r.created_at
                                 FROM records r JOIN pets p ON p.id=r.pet_id
                                 WHERE p.owner_id=?""", (uid,)).fetchall()
        rec_text = "\n".join([f"پرونده {r[0]} | حیوان: {r[1]} | تشخیص: {r[2]} | درمان: {r[3]} | واکسن: {r[4]} | تاریخ: {r[5]}" for r in records])
        con.close()
        self.show("pets", "pet_list", pet_text or "هنوز حیوانی ثبت نشده است")
        self.show("appointment", "appointment_list", ap_text or "درخواستی ثبت نشده است")
        self.show("records", "record_list", rec_text or "سابقه‌ای ثبت نشده است")

    def ask_assistant(self, question):
        q = question.strip()
        if not q:
            self.popup("ابتدا پرسش خود را بنویسید.")
            return
        lower = q.lower()
        if any(w in lower for w in ["واکسن", "واکسیناسیون"]):
            answer = "برنامه واکسیناسیون به گونه، سن، وضعیت سلامت و سابقه واکسن حیوان بستگی دارد. برای تعیین زمان و نوع واکسن، پرونده حیوان را به دامپزشک نشان دهید."
        elif any(w in lower for w in ["نوبت", "ویزیت", "مراجعه"]):
            answer = "برای دریافت نوبت، از صفحه اصلی گزینه درخواست نوبت را انتخاب کنید و شناسه حیوان، زمان پیشنهادی و علت مراجعه را وارد کنید."
        elif any(w in lower for w in ["غذا", "تغذیه"]):
            answer = "نیاز غذایی به گونه، سن، وزن و شرایط سلامت حیوان بستگی دارد. تغییر رژیم غذایی یا استفاده از مکمل را با دامپزشک هماهنگ کنید."
        elif any(w in lower for w in ["بیمار", "استفراغ", "اسهال", "بی حال", "بی‌حال", "درد"]):
            answer = "این سامانه نمی‌تواند بیماری را تشخیص دهد. در صورت علائم شدید، دشواری تنفس، بی‌حالی شدید، خونریزی یا تداوم علائم، هرچه سریع‌تر به دامپزشک مراجعه کنید."
        else:
            answer = "می‌توانم درباره روند نوبت‌دهی، پرونده درمانی و مراقبت‌های عمومی راهنمایی کنم. برای تشخیص بیماری و تجویز دارو حتماً با دامپزشک مشورت کنید."
        self.show("assistant", "answer", answer)

if __name__ == "__main__":
    VeterinaryApp().run()
