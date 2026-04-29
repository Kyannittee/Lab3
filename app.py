from flask import Flask, render_template, redirect, url_for, request, session, flash
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from functools import wraps
import secrets
from datetime import timedelta

app = Flask(__name__)
app.config['SECRET_KEY'] = secrets.token_hex(16)  # Секретный ключ для сессий

# Настройки для постоянных сессий
app.config['REMEMBER_COOKIE_DURATION'] = timedelta(days=30)
app.config['SESSION_PERMANENT'] = True
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(days=31)


login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'  # Страница входа куда отправлять неавторизованных
login_manager.login_message = 'Для доступа к этой странице необходимо войти в систему.'
login_manager.login_message_category = 'warning'



class User(UserMixin): #позволяет смотреть авторизован ли, активен ли, гость ли
    def __init__(self, id):
        self.id = id



users = {
    'user': {'password': 'qwerty'}
}


@login_manager.user_loader
def load_user(user_id):
    """Загружает пользователя по ID"""
    return User(user_id) if user_id in users else None


@app.route('/')
def index():
    """Главная страница"""
    return render_template('index.html', title='Главная')


@app.route('/counter')
def counter():
    """Страница со счетчиком посещений"""
    # Получаем текущее значение счетчика из сессии или устанавливаем 0
    count = session.get('visit_count', 0)
    count += 1
    session['visit_count'] = count

    return render_template('counter.html',
                           title='Счетчик посещений',
                           count=count)


@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))

    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        remember = True if request.form.get('remember') else False

        print(f"Попытка входа: {username}, Remember = {remember}")

        if username in users and users[username]['password'] == password:
            user = User(username)
            login_user(user, remember=remember)

            session.permanent = remember #Устанавливаем постоянство сессии = чекбокс

            if remember:
                print("Сессия сделана постоянной")
            else:
                print("Сессия временная")

            next_page = request.args.get('next') #Смотрим, куда перенаправить (next)
            flash('Вы успешно вошли в систему!', 'success')
            return redirect(next_page) if next_page else redirect(url_for('index'))
        else:
            flash('Неверный логин или пароль', 'danger')

    return render_template('login.html', title='Вход')


@app.route('/secret')
@login_required
def secret(): #Проверяет, авторизован ли пользователь
    """Секретная страница (только для авторизованных)"""
    return render_template('secret.html', title='Секретная страница')


@app.route('/logout')
@login_required
def logout():
    """Выход из системы"""
    logout_user()
    flash('Вы вышли из системы', 'info')
    return redirect(url_for('index'))


if __name__ == '__main__':
    app.run(debug=True)