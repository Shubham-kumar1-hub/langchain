# We want to create a Dict and want to store  name and 
# We need to make sure that the name is a string or nothing else.

# We will use pydantic

from pydantic import BaseModel, EmailStr, Field
from typing import Optional

"""

class Student(BaseModel):

    name : str

new_student = {'name':'Bruno'}
# new_student = {'name': 32} -> will give error cause input can only be str

Student = Student(**new_student)

print(Student)
print(type(Student))

"""
# Default value and other changes:

class Student(BaseModel):

    name: str = 'Bruno'  # Here it is Default value
    age: Optional[int] = None  # Optional fields
    email: Optional[EmailStr] = None
    cgpa: float = Field(gt=0, it=10, default=4, description='A decimal value representing the cgpa')  # Field will put constraint


new_student = {}
new_student1 = {'age':32, 'email':'abc@gmail.com', 'cgpa':4.5}
new_student2 = {'age':'32','cgpa':9} #Coerce

student = Student(**new_student)
student1 = Student(**new_student1)
student2 = Student(**new_student2)

student_dict = dict(student2)

print(student)
print(student1)
print(student_dict['age'])

student_json = student.model_dump_json()