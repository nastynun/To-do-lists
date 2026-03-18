from flask import Flask as fk, redirect, url_for, render_template, request,session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin,login_required, current_user, login_user, logout_user
from sqlalchemy.orm import relationship
import moudle


app = fk(__name__)
app.secret_key = 'Junkiee'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///New_Data.db'
db = SQLAlchemy(app)

#Class Model For Info


class User(db.Model, UserMixin):
    __tablename__ = 'User'
    user_id = db.Column(db.Integer, primary_key=True)
    user_email = db.Column(db.String(128), nullable = False, index= True, unique = True)
    user_name = db.Column(db.String(128), nullable = False)
    user_password = db.Column(db.Text, nullable = False)

    tasks = db.relationship("Task", backref='owner', lazy=True)
    
    def get_id(self):
        return str(self.user_id)

class Task(db.Model):
    __tablename__ = 'Tasks'
    user_name = db.Column(db.String(200),  nullable = False)
    user_id = db.Column(db.Integer, db.ForeignKey("User.user_id"))
    task_id = db.Column(db.Integer, primary_key=True)
    desc = db.Column(db.String(200), nullable = False)
    status = db.Column(db.String(200), default='Inprogress', nullable = False)


with app.app_context():
    db.create_all()


#Login Manager
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'home'
login_manager.login_message = "Please log in to access this page."

@login_manager.user_loader
def load_user(id):
    return db.session.get(User, int(id))


@app.route('/login', methods = ['POST', 'GET'])
@app.route('/', methods = ['POST', 'GET'])
def home():

    if current_user.is_authenticated:
        return redirect(url_for('panel'))



    if request.method == 'POST':
        user_email = request.form.get('email')
        user_passwordd = request.form.get('password')
        confirm_password = request.form.get('confirm_password')

        if user_passwordd == confirm_password:
            ver_user = User.query.filter_by(user_email=user_email).first()

            if ver_user and check_password_hash(ver_user.user_password, user_passwordd):
                flash('Login Succesful', 'Task')
                login_user(ver_user, remember=True)
                User_task = current_user.tasks
                User_name = current_user.user_name
                return render_template('dasboard.html', User_task = User_task, User_name = User_name )
            else:
                  flash('No Account Found Please Sign Up', 'Erro')
                  return redirect(url_for('home'))

        else:
            flash('Your Password Does not Match Please Try Again', 'Erro')
            return redirect(url_for('home'))




    return render_template('index.html')


@app.route('/sign-up', methods = ['POST', 'GET'])
def sign_up():
    if request.method == 'POST':
        user_namer = request.form.get('username')
        user_email = request.form.get('email')
        user_passwordh = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        validate = User.query.filter_by(user_email = user_email).first()

        if validate:
            flash('Email address alread exist', 'Erro')
            return redirect(url_for('home'))
        
        if str(user_passwordh).strip() == str(confirm_password).strip():
            New_user = User(user_name = user_namer, user_email = user_email, user_password = generate_password_hash(user_passwordh, method='pbkdf2:sha256') )
            try:
                db.session.add(New_user)
                db.session.commit()
                Sel_user = User.query.filter_by(user_email = user_email).first()
                if Sel_user:
                    login_user(Sel_user, remember=True)
                    User_task = current_user.tasks
                    User_name = current_user.user_name
                    return render_template('dasboard.html', User_name = User_name, User_task = User_task )
                else:
                    flash('Erro Retrving your info please retry', 'signuperro')
                    return redirect(url_for('home'))
            except:
                redirect(url_for('sign_up'))
        else:
            print("Password Incorrect. ")
            flash('Your Password Does not Match Please Try Again.', 'signuperro')
            redirect(url_for('sign_up'))

    return render_template('signup.html')



@app.route('/dashboard', methods = ['POST', 'GET'])
@login_required
def panel():
    User_task = current_user.tasks
    User_name = current_user.user_name

    if request.method == 'POST':
        dec_task = request.form.get('task').title()

        if not dec_task:
            flash('Task description cannot be empty', 'ErroTask')
            return redirect(url_for('panel'))

        New_Task = Task(
                        desc = dec_task, 
                        status = 'Inprogress', 
                        user_id = current_user.user_id,
                        user_name = current_user.user_name)

        try:
            db.session.add(New_Task)
            db.session.commit()
            print('Added Task Succesfuly')
            flash('Added Task Succesfuly','Task')
            return redirect(url_for('panel'))
        except:
            db.session.rollback()
            print('Failed To Add Task')
            flash('Failed To Add Task','ErroTask')
            return redirect(url_for('panel'))

    return render_template('dasboard.html', User_task = User_task, User_name = User_name) # type: ignore


@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('home'))


@app.route('/delete/<int:task_id>', methods = ['GET','POST'])
@login_required
def delete(task_id):

    entry = Task.query.get_or_404(int(task_id))
    
    try:
        db.session.delete(entry)
        db.session.commit()
        flash('Deleted Task Succesfuly', 'Task')
        return redirect(url_for('panel'))
    except:
        db.session.rollback()
        flash('Failed To Delete Task!', 'ErroTask')
        return redirect(url_for('panel'))
    


@app.route('/update/<int:task_id>', methods = ['GET','POST'])
@login_required
def update(task_id):

    entry = Task.query.get_or_404(int(task_id))
    new_trans = Task.query.filter_by(task_id = task_id).all()

    try:
        entry.status = 'Finished'
        flash('Updated Task Succesfuly.', 'Task')
        db.session.commit()
        return redirect(url_for('panel'))
    except:
            db.session.rollback()
            flash('Failed To Update Task.', 'ErroTask')
            return redirect(url_for('panel'))



if __name__ == '__main__':
    app.run(debug=True)