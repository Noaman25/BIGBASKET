from fastapi import FastAPI

app = FastAPI()


@app.get("/")
def root():
    return {"message": "Smart Retail API Running"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}