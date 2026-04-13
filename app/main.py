from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def default_route():
    return {"mesasge" : "Welcome to Multi-Tenant Task Board"}
