from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from api.rate_limiter import RateLimiterMiddleware

app = FastAPI()

origins = ["http://localhost:11434"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(RateLimiterMiddleware)


class DemoPostData(BaseModel):
    data: str


@app.get("/")
async def root():
    return {"message": "Hello from FastAPI"}


@app.post("/demo_post")
async def demo_post(post_data: DemoPostData):
    return {"message": f"Received data: {post_data.data}"}
