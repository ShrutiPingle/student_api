from fastapi import FastAPI
import mysql.connector
from pydantic import BaseModel

class Student(BaseModel):
  name:str
  email:str
  course:str

def get_db_connection():
  connection=mysql.connector.connect(
    host="localhost",
    user="root",
    password="root",
    database="shruti_demo"
  )
  return connection

app=FastAPI()

@app.get("/")
def home():
  return {"message":"Welcome to Fastapi >_<"}

@app.get("/health")
def check_db():
    try:
        connection = get_db_connection()
        if connection.is_connected():
            connection.close()
            return {
                "status": "success",
                "message": "Db connected >_<"
            }
        return {
            "status": "error",
            "message": "Database is not connected"
        }
    except mysql.connector.Error as error:
        return {
            "status": "error",
            "message": str(error)
        }

@app.post("/students",status_code=201)
def create_stud(stud:Student):
  connection=get_db_connection()
  cursor=connection.cursor()

  query="""
  Insert into student(sname,email,course)values(%s,%s,%s)
  """
  values=(stud.name,stud.email,stud.course)

  cursor.execute(query,values)
  connection.commit()
  stud_id=cursor.lastrowid
  cursor.close()
  connection.close()
  return{
    "message":"student inserted successfully",
    "stud_id":stud_id
  }

@app.get("/students")
def get_stud():
  connection=get_db_connection()
  cursor=connection.cursor(dictionary=True)

  query="""
  Select * from student
  """
  cursor.execute(query)
  stud=cursor.fetchall()
  cursor.close()
  connection.close()
  return{
    "students":stud
  }

@app.get("/student1/{stud_id}")
def get_stud(stud_id:int):
  connection=get_db_connection()
  cursor=connection.cursor(dictionary=True)

  query="""
  Select * from student where sid=%s
  """
  cursor.execute(query,(stud_id,))
  stud=cursor.fetchone()
  cursor.close()
  connection.close()
  if stud is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )
    
  return{
    "students":stud
  }