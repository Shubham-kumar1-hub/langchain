from typing import TypedDict

class Person(TypedDict):

    name : str
    age : int

new_person1 : Person = {'name':'Bruno', 'age':32}
new_person: Person = {'name' : 'nitish', 'age':'35'}

print(new_person)
print(new_person1)