from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def root():
    return {"message": "Issue tracker API is running!"}

@app.get("/issues")
def get_issues():
    return [{"id": 1, "title": "First issue", "status": "open"}]