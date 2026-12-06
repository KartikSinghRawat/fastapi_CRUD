from fastapi import FastAPI , HTTPException , Path , Query 
import json
from pydantic import BaseModel , Field ,field_validator ,EmailStr ,computed_field
from typing import Annotated , List , Dict ,Optional
from fastapi.responses import JSONResponse

def data():
    with open ('student.json' , 'r') as f:
        return json.load(f)

def save_data(data):
    with open('student.json' ,'w') as f:
        json.dump(data,f)
    
class Student_updated(BaseModel):
    id : Annotated[Optional[str] , Field(default=None)]
    name : Annotated[Optional[str],Field(max_length= 50 , default=None)]
    weight : Annotated[Optional[int] , Field(default=None)]
    height : Annotated[Optional[float] , Field(default=None)]
    interests: Annotated[Optional[List[str]] , Field(max_length= 5,default=None)]
    year : Annotated[Optional[int],Field(ge=1,le=4 , default=None)]
    celebcrush: Annotated[Optional[str],Field(max_length=50,default=None)]
    contact:Annotated[Optional[Dict[str,str]], Field(max_length=2,default=None)]

    

class Student(BaseModel):
    id : Annotated[str ,Field(title = "id number of the student",examples=["s1,s11"])]
    name : Annotated[str,Field(max_length= 50 , title="name of the student")]
    weight : Annotated[int , Field(description="enter weight of student in kg")]
    height : Annotated[float , Field(description="enter the height of student in meters")]
    interests: Annotated[List[str] , Field(max_length= 5)]
    year : Annotated[int,Field(ge=1,le=4 , description="year of the student in numbers")]
    celebcrush: Annotated[str,Field(max_length=50,title="name of the celebrity crush of the student")]
    contact:Dict[str,str]

    @computed_field 
    @property
    def bmi(self) ->float :
        bmi = round(self.weight/(self.height**2),2)
        return bmi
    
    @field_validator('interests')
    @classmethod
    def interests_validator(cls,value):
        for i in value:
            if (len(i) > 50):
                raise ValueError("interest value too big")
        return value

app = FastAPI()
@app.get("/")
def hello():
    return {'message' : 'hello world'}

@app.get("/about")
def about():
    return {"message" : "hey there ! This side Kartik."}

@app.get("/student")
def about_all():
    return data()

@app.get("/student/{student_id}")
def about_one(student_id :str = Path(description='The id of the student' , examples='s1') ):
    students = data()
    if student_id not in students:
        raise HTTPException (status_code=404 , detail= "student id not found !!")
    return students[student_id]

@app.get("/sort")
def sort(sort_by :str = Query(... , description="on the basis of name or year") 
        ,order :str = Query('asc',description="ascending or descending")):
    if sort_by not in ["name" , "year"]:
        raise HTTPException(status_code=404 , detail="invalid input")
    if order not in ["asc" , "desc"]:
        raise HTTPException(status_code=404 , detail="invalid input")

    student_data = data()
    sort_order = True if order== 'desc' else False
    sorted_data =sorted (student_data.values() , key = lambda x :x.get(sort_by,0) ,reverse=sort_order)
    return sorted_data


@app.post("/create")
def create_student(student:Student):

    students = data()
    if student.id in students:
        raise HTTPException (status_code=400 , detail="student already exists")
    
    students[student.id] = student.model_dump(exclude={'id'})

    save_data(students)
    return JSONResponse(status_code=201 , content = {"message":"student added successfully"})

@app.put("/update/{student_id}")
def update_student(student_id:str , updated_student:Student_updated ):
    students = data()
    if student_id not in students:
        raise HTTPException(status_code= 404 , detail="student not found")

    existing_info = students[student_id]
    updated_info = updated_student.model_dump(exclude_unset = True)

    for key , value in updated_info.items():
        existing_info[key] = value

    existing_info['id'] = student_id
    student_pydantic_object = Student(**existing_info)

    existing_info = student_pydantic_object.model_dump(exclude={'id'})

    students[student_id] = existing_info
    save_data(students)

    return JSONResponse(status_code= 200 , content={"message" : "student data updated"})


@app.delete("/del/{student_id}")
def delete_student(student_id: str) :
    students = data()
    if student_id not in students:
        raise HTTPException (status_code= 404 , detail="student not found")

    del students[student_id]
    save_data(students)

    return JSONResponse(status_code= 200 , content= {"message":"student deleted successfully"})