from fastapi import FastAPI, Path, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, computed_field
from typing import Annotated, Literal,Optional
import json

app = FastAPI()


# ------------------------- Patient Model ------------------------- #

class Patient(BaseModel):
    id: Annotated[
        str,
        Field(description="Patient ID", examples=["P001"])
    ]

    name: Annotated[
        str,
        Field(description="Patient Name")
    ]

    city: str

    age: Annotated[
        int,
        Field(gt=0, description="Patient Age", examples=[30])
    ]

    gender: Annotated[
        Literal["male", "female", "other"],
        Field(description="Patient Gender")
    ]

    height: Annotated[
        float,
        Field(gt=0, description="Height in meters")
    ]

    weight: Annotated[
        float,
        Field(gt=0, description="Weight in kilograms")
    ]

    @computed_field
    @property
    def bmi(self) -> float:
        return round(self.weight / (self.height ** 2), 2)

    @computed_field
    @property
    def verdict(self) -> str:
        if self.bmi < 18.5:
            return "Underweight"
        elif self.bmi < 25:
            return "Normal Weight"
        elif self.bmi < 30:
            return "Overweight"
        else:
            return "Obesity"


# ------------------------- Helper Functions ------------------------- #

FILE_NAME = "patients.json"


def read_data():
    try:
        with open(FILE_NAME, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


def write_data(data):
    with open(FILE_NAME, "w") as f:
        json.dump(data, f, indent=4)


# ------------------------- Routes ------------------------- #

@app.get("/")
def home():
    return {"message": "Welcome to Patient Management API"}


# View all patients
@app.get("/patients")
def view_all_patients():
    return read_data()


# View one patient
@app.get("/patients/{patient_id}")
def view_patient(
    patient_id: Annotated[
        str,
        Path(description="Patient ID", examples=["P001"])
    ]
):
    patients = read_data()

    if patient_id not in patients:
        raise HTTPException(
            status_code=404,
            detail="Patient not found"
        )

    return patients[patient_id]


# Sort patients
@app.get("/patients/sort/{category}/{order}")
def sort_patients(
    category: Annotated[
        str,
        Path(description="Sort by height, weight or bmi")
    ],
    order: Annotated[
        str,
        Path(description="asc or desc")
    ]
):
    patients = read_data()

    valid_fields = ["height", "weight", "bmi"]

    if category not in valid_fields:
        raise HTTPException(
            status_code=400,
            detail=f"Category must be one of {valid_fields}"
        )

    if order not in ["asc", "desc"]:
        raise HTTPException(
            status_code=400,
            detail="Order must be 'asc' or 'desc'"
        )

    patient_list = []

    for patient in patients.values():
        p = Patient(**patient)
        patient_list.append(p.model_dump())

    sorted_patients = sorted(
        patient_list,
        key=lambda x: x[category],
        reverse=(order == "desc")
    )

    return sorted_patients


# Create patient
@app.post("/patients")
def create_patient(patient: Patient):

    patients = read_data()

    if patient.id in patients:
        raise HTTPException(
            status_code=400,
            detail="Patient already exists"
        )

    # Do not save the ID inside the object because
    # it is already used as the dictionary key.
    patients[patient.id] = patient.model_dump(
        exclude={"id"}
    )

    write_data(patients)

    return JSONResponse(
        status_code=201,
        content={
            "message": "Patient created successfully"
        }
    )

#updata patient put opertion 
class Update_pat(BaseModel):

    name: Annotated[
        Optional[str],
        Field(default=None, description="Patient Name")
    ]

    city: Annotated[
        Optional[str],
        Field(default=None)
    ]

    age: Annotated[
        Optional[int],
        Field(default=None, gt=0, description="Patient Age")
    ]

    gender: Annotated[
        Optional[Literal["male", "female", "other"]],
        Field(default=None)
    ]

    height: Annotated[
        Optional[float],
        Field(default=None, gt=0)
    ]

    weight: Annotated[
        Optional[float],
        Field(default=None, gt=0)
    ]



@app.put("/patients/{patient_id}")
def update_patient(patient_id:Annotated[str,Path(description="patient ID",examples=["P0001"])],
                   updated_pat:Update_pat):
    data=read_data()
    if patient_id not in data:
        raise HTTPException(status_code=404,detail="patient not founD")
    exist_data=data[patient_id]
    update_data = updated_pat.model_dump(exclude_unset=True)
    for key,value in update_data.items():
        exist_data[key]=value
    
    exist_data["id"]=patient_id
    updated_patient=Patient(**exist_data)
    data[patient_id]=updated_patient.model_dump(exclude={"id"})

    write_data(data)
    
    return JSONResponse(
        status_code=200,
        content={
            "message": "Patient updated successfully"
        }
    )


# api for delete patient
@app.delete("/patients/{patient_id}")
def delete_pat(patient_id:Annotated[str,Path(description="patient ID",examples=["P0001"])]):
    data=read_data()
    if patient_id not in data:
        raise HTTPException(status_code=404,detail="patient not found") 
    delete_patient=data.pop(patient_id)
    write_data(data)
    
    return JSONResponse(
        status_code=200,
        content={
            "message": "Patient deleted successfully"
        }
    )