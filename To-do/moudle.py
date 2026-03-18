import os
from dotenv import load_dotenv
from flask import jsonify, request
from supabase import client, create_client
from flask import flash,session,redirect,url_for
from werkzeug.security import generate_password_hash, check_password_hash

load_dotenv()

url: str = os.environ.get("SUPABASE_URL") 
key: str = os.environ.get("SUPABASE_KEY")

supabase: client = create_client(url,key)


def CreateUser(user_name:str, user_email:str, user_password:str) -> bool:
    UserInf = {
        "user_name": user_name,
        "user_email":user_email,
        "user_password":generate_password_hash(user_password, method='pbkdf2:sha256')
    }
    try:
       response = (supabase.table("User").insert(UserInf).execute())
       if response:
           return True
       else:
           return False
       
    except Exception as e:
        print(e)




def CreateTask(Desc:str, user_id:int)->bool:
    try:
        Task_For_User = {
        "dec":Desc,
        "user_id":user_id #foreingkey needed from the owner
        }
        response = (supabase.table("Task").insert(Task_For_User).execute())

        if response:
            return True
        else:
            return False

    except Exception as e:
        print("An error occurred during insertion:", e)



def Update_Task(id, userid) -> bool:
    try:
        response = (supabase.table("Task")
                    .update({"status": "FINISHED"})
                    .eq("Task_id", int(id))
                    .eq('user_id', int(userid))
                    .execute())

        return True if response.data else False

    except Exception as e:
        print("Error:", e)
        return False


def delete_task(id, userid)->bool:
    try:
        respose = (supabase.table("Task")
                          .delete()
                          .eq("Task_id",int(id))
                          .eq('user_id',int(userid))
                          .execute()
                   )
                   
        if respose:
            return True
        else:
            return False
    except Exception as e:
        print("An error occurred during Update:", e)



def Get_User_Task(UserId:int):
    try:
        response = (supabase.table("Task")
                            .select("*")
                            .eq("user_id", UserId)
                            .execute())
        
        return response.data
    
    except Exception as e:
        print("An error occurred While Fectging User Info:", e)
        return e
    
def Get_user(email: str):
    try:
        response = (supabase.table("User")
                    .select("*")
                    .eq("user_email", email)
                    .execute())

        if not response.data:
            return None  

        return response.data[0] 

    except Exception as e:
        print("Error fetching user:", e)
        return None

def login_auth(email: str, password: str):
    user = Get_user(email)

    if not user:
        return None

    if check_password_hash(user['user_password'], password):
        return user
    else:
        return "incorrect"

    return None
    

def User_Exist(email: str) -> bool:
    response = (supabase.table("User")
                .select("*")
                .eq("user_email", email)
                .execute())

    return len(response.data) > 0


