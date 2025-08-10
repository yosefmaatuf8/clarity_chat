# main.py
from fastapi import FastAPI
from logger.main import setup_logging, logger
import  uvicorn
setup_logging()

app = FastAPI()


@app.get("/")
def read_root():
    logger.info("GET / called!", extra={"endpoint": "/"})
    return {"message": "Hello from FastAPI"}

if __name__ == "__main__":
    uvicorn.run(app="main:app", host="0.0.0.0", port=8005)