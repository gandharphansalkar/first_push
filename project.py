import json
from abc import ABC, abstractmethod
from pathlib import Path
from datetime import datetime



database = "Custumer_data.json"
data = {"Custumer":[]}

if Path(database).exists():
    with open(database, "r") as f:
        cont = f.read()
        if cont:
            data = json.loads(cont)


def save():
    with open(database, "w") as f:
        json.dump(data, f, indent=4)


class Cus(ABC):
    @abstractmethod
    def Res(self):
        pass

    @abstractmethod
    def Search(self):
        pass


    def Email_vali(email):
        if "@" in email and "." in email:
            return True
        else:
            return False

class Custumer(Cus):

    def Res(self):
        name = input("Enter the Custumer Name:- ")
        phone = int(input("Enter the Custumer Phone:- "))
        email = input("Enter the Custumer Email:- ")
        Req = input("Enter the Custumer Requirment:- ")
        visit = 1

        if Cus.Email_vali(email) == False:
            print("Invalid Email")
            return

        r = data.get("Custumer",[])

        total = len(r)
        x = total+1

        now = datetime.now()
        timestamp = now.strftime("%Y-%m-%d %H:%M:%S")
        
        data["Custumer"].append({
            "name" : name,
            "phone" : phone,
            "email" : email,
            "req": Req,
            "visit": visit,
            "Custumer_Count": x,
            "time_of_first_visit":timestamp
        })
        save()

        print(f"Custumer {name} Registered")


    def add_Visit(self):
        phone = int(input("Enter Custumer Phone:- "))
        visit = int(input("Enter Number of Visit:- "))

        for i in data["Custumer"]:
            if i["phone"] == phone:
                i["visit"] = visit
                save()
                print("Visit Updated Succesfully")
                return
            
        print("Custumer Not Found")

    def Search(self):
        phone = int(input("Enter Custumer Phone:- "))
        for s in data["Custumer"]:
            if s["phone"] == phone:
                print(f"Custumer Name: {s['name']}")
                print(f"Custumer Phone: {s['phone']}")
                print(f"Custumer Email: {s['email']}")
                print(f"Custumer Visit: {s['visit']}")
                print(f"Custumer Requirment: {s['req']}")
                print(f"Custumer Number: {s['Custumer_Count']}")
                print(f"Custumer First Time Visit: {s['time_of_first_visit']}")
                return
            elif s["phone"] != phone:
                print("Custumer Not Found")


a = Custumer()



print("Press 1 to Register a New Custumer")
print("Press 2 to Search Custumer")
print("Press 3 to Add Custumer Visit")

choice = int(input("Enter the Number:- "))

if choice == 1:
    a.Res()

elif choice == 2:
    a.Search()

elif choice == 3:
    a.add_Visit()

print("Hello World")
print("new world")

# this is a new feature

# there is nothing

# this is new line 

