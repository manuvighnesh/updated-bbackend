# from fastapi import FastAPI
# from app.routes import upload, generate, qa

# app = FastAPI(title="Personal Learning Assistant")

# app.include_router(upload.router, prefix="/api")
# app.include_router(generate.router, prefix="/api")
# app.include_router(qa.router, prefix="/api")

# @app.get("/")
# def root():
#     return {"status": "Learning Assistant API Running"}

# from fastapi import FastAPI
# from app.routes import (
#     upload,
#     generate,
#     qa,
#     flashcards,
#     quiz,
#     summary,
#     notes,
#     topic_learning
# )


# app = FastAPI(title="Personal Learning Assistant API")

# app.include_router(upload.router, prefix="/api")
# app.include_router(generate.router, prefix="/api")
# app.include_router(qa.router, prefix="/api")
# app.include_router(flashcards.router, prefix="/api")
# app.include_router(quiz.router, prefix="/api")
# app.include_router(summary.router, prefix="/api")
# app.include_router(topic_learning.router, prefix="/api")
# app.include_router(notes.router, prefix="/api")

# @app.get("/")
# def root():
#     return {"status": "Learning Assistant API Running"}

# from fastapi import FastAPI
# from fastapi.middleware.cors import CORSMiddleware
# from app.routes import (
#     upload,
#     generate,
#     qa,
#     flashcards,
#     quiz,
#     summary,
#     notes,
#     topic_learning,
#     users
# )

# app = FastAPI(title="Personal Learning Assistant API")

# # CORS configuration
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["http://localhost:3000", "http://localhost:5173"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# # Include all routers
# app.include_router(users.router, prefix="/api")
# app.include_router(upload.router, prefix="/api")
# app.include_router(generate.router, prefix="/api")
# app.include_router(qa.router, prefix="/api")
# app.include_router(flashcards.router, prefix="/api")
# app.include_router(quiz.router, prefix="/api")
# app.include_router(summary.router, prefix="/api")
# app.include_router(notes.router, prefix="/api")
# app.include_router(topic_learning.router, prefix="/api")

# @app.get("/")
# def root():
#     return {"status": "Learning Assistant API Running"}

# @app.get("/api/health")
# def health_check():
#     return {"status": "healthy", "message": "Backend is running"}

# app/main.py - UPDATED
# from fastapi import FastAPI
# from fastapi.middleware.cors import CORSMiddleware
# from app.routes import (
#     upload,
#     generate,
#     qa,
#     flashcards,
#     quiz,
#     summary,
#     notes,
#     topic_learning,
#     users,
#     quiz_with_scoring  # Add this
# )

# app = FastAPI(title="Personal Learning Assistant API")

# # CORS configuration
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["http://localhost:3000", "http://localhost:5173"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# # Include all routers
# app.include_router(users.router, prefix="/api")
# app.include_router(upload.router, prefix="/api")
# app.include_router(generate.router, prefix="/api")
# app.include_router(qa.router, prefix="/api")
# app.include_router(flashcards.router, prefix="/api")
# app.include_router(quiz.router, prefix="/api")
# app.include_router(summary.router, prefix="/api")
# app.include_router(notes.router, prefix="/api")
# app.include_router(topic_learning.router, prefix="/api")
# app.include_router(quiz_with_scoring.router, prefix="/api")  # Add this line

# @app.get("/")
# def root():
#     return {"status": "Learning Assistant API Running"}

# @app.get("/api/health")
# def health_check():
#     return {"status": "healthy", "message": "Backend is running"}





# # backend/app/main.py - UPDATED
# from fastapi import FastAPI
# from fastapi.middleware.cors import CORSMiddleware
# from app.routes import (
#     upload,
#     generate,
#     qa,
#     flashcards,
#     quiz,
#     summary,
#     notes,
#     topic_learning,
#     users,
#     quiz_with_scoring,
#     courses,      # ← ADD THIS IMPORT
#     progress,     # ← ADD THIS IMPORT
#     history
# )

# app = FastAPI(title="Personal Learning Assistant API")

# # CORS configuration
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["http://localhost:3000", "http://localhost:5173"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# # Include all routers
# app.include_router(users.router, prefix="/api")
# app.include_router(upload.router, prefix="/api")
# app.include_router(generate.router, prefix="/api")
# app.include_router(qa.router, prefix="/api")
# app.include_router(flashcards.router, prefix="/api")
# app.include_router(quiz.router, prefix="/api")
# app.include_router(summary.router, prefix="/api")
# app.include_router(notes.router, prefix="/api")
# app.include_router(topic_learning.router, prefix="/api")
# app.include_router(quiz_with_scoring.router, prefix="/api")
# app.include_router(courses.router, prefix="/api")      # ← ADD THIS LINE
# app.include_router(progress.router, prefix="/api")     # ← ADD THIS LINE
# app.include_router(history.router, prefix="/api")

# @app.get("/")
# def root():
#     return {"status": "Learning Assistant API Running"}

# @app.get("/api/health")
# def health_check():
#     return {"status": "healthy", "message": "Backend is running"}

# @app.get("/api/debug/routes")
# def debug_routes():
#     """List all available routes"""
#     routes = []
#     for route in app.routes:
#         routes.append({
#             "path": route.path,
#             "name": route.name,
#             "methods": list(route.methods) if hasattr(route, 'methods') else []
#         })
#     return {"routes": routes}




from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes import (
    upload,
    generate,
    qa,
    flashcards,
    quiz,
    summary,
    notes,
    topic_learning,
    users,
    quiz_with_scoring,
    history,
    courses,      # Your courses router
    dashboard,    # Add this import
    progress      # Add this import
)

app = FastAPI(title="Personal Learning Assistant API")

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include all routers
app.include_router(users.router, prefix="/api")
app.include_router(upload.router, prefix="/api")
app.include_router(generate.router, prefix="/api")
app.include_router(qa.router, prefix="/api")
app.include_router(flashcards.router, prefix="/api")
app.include_router(quiz.router, prefix="/api")
app.include_router(summary.router, prefix="/api")
app.include_router(notes.router, prefix="/api")
app.include_router(topic_learning.router, prefix="/api")
app.include_router(quiz_with_scoring.router, prefix="/api")
app.include_router(courses.router, prefix="/api")
app.include_router(dashboard.router, prefix="/api")    # Add this
app.include_router(progress.router, prefix="/api")     # Add this
app.include_router(history.router, prefix="/api")

@app.get("/")
def root():
    return {"status": "Learning Assistant API Running"}

@app.get("/api/health")
def health_check():
    return {"status": "healthy", "message": "Backend is running"}

@app.get("/api/debug/routes")
def debug_routes():
    """List all available routes"""
    routes = []
    for route in app.routes:
        routes.append({
            "path": route.path,
            "name": route.name,
            "methods": list(route.methods) if hasattr(route, 'methods') else []
        })
    return {"routes": routes}