import json

def get_patient_data(patient_id: str):
    with open("data/patients.json", "r") as f:
        patients = json.load(f)
    
    for p in patients:
        if p["patient_id"] == patient_id:
            return p
    return None