from flask import Flask as fk, redirect, url_for, render_template, request,session, flash
from moudle import CreateTask, CreateUser ,Update_Task,delete_task, Get_user,Get_User_Task, login_auth,User_Exist

#App Setup
app = fk(__name__)
app.secret_key = 'Junkiee'

#Login Page
@app.route('/login', methods = ['POST', 'GET'])
@app.route('/', methods = ['POST', 'GET'])

def home():

    if session.get('Logined'):
     return redirect(url_for('panel'))
    
    if request.method == 'POST':
        user_email = request.form.get('email')
        user_passwordd = request.form.get('password')
        confirm_password = request.form.get('confirm_password')

        if not confirm_password == user_passwordd:
            flash('Your Password Does not Match Please Try Again', 'Erro')
            return redirect(url_for('home'))
        
        User = login_auth(email=user_email,password=user_passwordd)

        print("User is: ", User)

        if User == 'incorrect':
            flash('Incorrect Password', 'Erro')
            return redirect(url_for('home'))
        
        elif User == None:
            flash('Account Not Found Please Create And Account!', 'signuperro')
            return redirect(url_for('sign_up'))
        
        else:
            flash('Login Successful', 'Task')

        
        User_task = Get_User_Task(User['user_id'])
        session['Logined'] = User['user_email']
        return render_template('dasboardsupabase.html', User_task = User_task, User_name = User['user_name'])
    
    return render_template('index.html')
        

#Sign Up Page 
@app.route('/sign-up', methods = ['POST', 'GET'])
def sign_up():
    if request.method == 'POST':
        confirm_password = request.form.get('confirm_password')
        user_passwordh = request.form.get('password')
        user_namer = request.form.get('username')
        user_email = request.form.get('email')

        Valid_User = User_Exist(user_email)

        if not Valid_User:
            if user_passwordh != confirm_password:
                flash('Your Password Does not Match Please Try Again.', 'signuperro')
                return redirect(url_for('sign_up'))
            
            Result = CreateUser(user_namer,user_email,user_passwordh)

            if Result:
                User = Get_user(user_email)
                session['Logined'] = User['user_email']
                User_task = Get_User_Task(UserId=User['user_id'])

                return render_template('dasboardsupabase.html', User_task = User_task, User_name = User['user_name'])
            else:
                flash('And Erro Occured Please Retry', 'Erro')
                return redirect(url_for('home'))

        else:
            flash('Email address alread exist', 'Erro')
            return redirect(url_for('home'))
        
    return render_template('signup.html')


#loggout Page
@app.route('/logout')
def logout():
    if not session.get('Logined'):
        flash('Your are not logged in yet.', 'Erro')
        return redirect(url_for('home'))
    
    session.pop('Logined', None)
    return redirect(url_for('home'))

#Main Dashboard
@app.route('/dashboard', methods = ['POST', 'GET'])
def panel():
    
    if not session.get('Logined'):
        flash('Please login or Sign Up', 'Erro')
        return redirect(url_for('home'))
    
    
    User = Get_user(session.get('Logined'))
    User_name = User['user_name']
    User_task = Get_User_Task(UserId=User['user_id'])
      
    #adding Tasking functions
    if request.method == 'POST':
        dec_task = request.form.get('task').title()
        if not dec_task:
            flash('Task description Cannot Be Empty', 'ErroTask')
            return redirect(url_for('panel'))
        
        Task = CreateTask(dec_task,User['user_id'])
        
        if Task:
            flash('Added Task Succesfuly','Task')
            return redirect(url_for('panel'))
        else:
            flash('Failed To Add Task','ErroTask')
            return redirect(url_for('panel'))



    return render_template('dasboardsupabase.html', User_task = User_task, User_name = User_name)


#Updating Task Status
@app.route('/update/<int:task_id>', methods = ['GET','POST'])
def update(task_id):

    if not session.get('Logined'):
        flash('Your are not logged in yet.', 'Erro')
        return redirect(url_for('home'))
    
    user_email = session.get('Logined')
    user = Get_user(user_email)

    Reslut = Update_Task(task_id, int(user['user_id']))

    if Reslut:
        flash('Updated Task Succesfuly.', 'Task')
        return redirect(url_for('panel'))
    else:
        flash('Failed To Update Task.', 'ErroTask')
        return redirect(url_for('panel'))



#Deleting  Task
@app.route('/delete/<int:task_id>', methods = ['GET','POST'])
def delete(task_id):
    if not session.get('Logined'):
        flash('Your are not logged in yet.', 'Erro')
        return redirect(url_for('home'))
    

    user_email = session.get('Logined')
    user = Get_user(user_email)

    Reslut = delete_task(task_id, int(user['user_id']))
    
    if Reslut:
        flash('Deleted Task Succesfuly.', 'Task')
        return redirect(url_for('panel'))
    else:
        flash('Failed To Delete Task.', 'ErroTask')
        return redirect(url_for('panel'))


if __name__ == '__main__':
    app.run(debug=True)


