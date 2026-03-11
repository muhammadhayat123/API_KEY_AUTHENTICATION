from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes.todo_route import todo_route
from routes.user_route import user_route



load_dotenv()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# routes
app.include_router(todo_route, prefix="/todo", tags=["todo"]) 
app.include_router(user_route, prefix="/user", tags=["user"])  
