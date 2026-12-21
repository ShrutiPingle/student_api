from fastapi import FastAPI
from fastapi import HTTPException
import mysql.connector
from pydantic import BaseModel

class StudentUpdate(BaseModel):
  name:str | None=None
  email:str | None=None
  course:str | None=None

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
        connection=get_db_connection()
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
def get_studs():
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

from fastapi import HTTPException

@app.get("/student/{stud_id}")
def get_stud(stud_id: int):
    connection=get_db_connection()
    cursor=connection.cursor(dictionary=True)

    query="SELECT * FROM student WHERE sid=%s"
    cursor.execute(query, (stud_id,))

    stud=cursor.fetchone()
    cursor.close()
    connection.close()
    if stud is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )
    return stud

@app.put("/student/{stud_id}")
def update_student(stud_id:int,stud:Student):
    connection=get_db_connection()
    cursor=connection.cursor()
    query="""
        update student set sname=%s,email=%s,course=%s where sid=%s
    """
    values=(stud.name,stud.email,stud.course,stud_id)

    cursor.execute(query,values)
    connection.commit()
    updated_rows=cursor.rowcount
    cursor.close()
    connection.close()
    if updated_rows==0:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )
    return {
        "message": "student update success"
    }

@app.patch("/student/{stud_id}")
def patch_student(stud_id:int,stud:StudentUpdate):
  data=stud.model_dump(exclude_unset=True)

  if not data:
    raise HTTPException(
            status_code=400,
            detail="No fields provided for update"
        )

  allowed_fields={"name", "email", "course"}

  if not set(data).issubset(allowed_fields):
      raise HTTPException(
          status_code=400,
          detail="Invalid fields"
      )
  connection=get_db_connection()
  cursor=connection.cursor()
  set_clause=", ".join(
      [f"{field}=%s" for field in data]
  )

  query=f"update students set {set_clause} where sid=%s"
  values=tuple(data.values())+(stud_id,)
  cursor.execute(query, values)
  connection.commit()
  updated_rows=cursor.rowcount
  cursor.close()
  connection.close()

  if updated_rows==0:
      raise HTTPException(
          status_code=404,
          detail="Student not found or no changes made"
      )

  return {
      "message": "Student details updated successfully"
  }

@app.delete("/student/{stud_id}")
def delete_student(stud_id:int):
  connection=get_db_connection()
  cursor=connection.cursor()

  query="delete from student where sid=%s"

  cursor.execute(query, (stud_id,))
  connection.commit()
  deleted_rows = cursor.rowcount
  cursor.close()
  connection.close()

  if deleted_rows == 0:
      raise HTTPException(
          status_code=404,
          detail="Student not found"
      )

  return {
    "message": "Student deleted successfully"
  }