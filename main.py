"""
Before submitting the assignment, describe here in a few sentences what you would have built next if you spent 2 more hours on this project:

1) Further tailor story generation based on Gender and exact age
2) Incorporate user feedback and change the story based on given feedback
2) Research and implement maintaining character consistency while generating images across chapters
3) Look into Video + Audio generation of story with a narrator describing the events happening

"""


"""
FastAPI Backend for AI Storyteller
Provides REST API endpoints for story generation and management
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, JSONResponse
from pydantic import BaseModel
from typing import Optional, List
import logging
import os
import base64
from io import BytesIO
from PIL import Image

from workflow import create_storyteller_workflow
from agents.idea_generator import create_idea_generator
from agents.image_generator import create_image_generator
from utils.pydantic_models import Story

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="AI Storyteller API",
    description="API for generating children's stories with illustrations",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request/Response models
class StoryRequest(BaseModel):
    prompt: str

class IdeaRequest(BaseModel):
    category: str

class StoryResponse(BaseModel):
    title: str
    category: str
    target_age: str
    cover_image: Optional[str]  # Base64 encoded
    chapters: List[dict]

class IdeaResponse(BaseModel):
    ideas: List[str]

# Initialize components
workflow = None
idea_generator = None
image_generator = None

def get_workflow():
    """Lazy initialization of workflow"""
    global workflow
    if workflow is None:
        workflow = create_storyteller_workflow(
            classifier_model="gpt-3.5-turbo",
            generator_model="gpt-3.5-turbo",
            judge_model="gpt-3.5-turbo",
            max_attempts=3
        )
    return workflow

def get_idea_generator():
    """Lazy initialization of idea generator"""
    global idea_generator
    if idea_generator is None:
        idea_generator = create_idea_generator()
    return idea_generator

def get_image_generator():
    """Lazy initialization of image generator"""
    global image_generator
    if image_generator is None:
        image_generator = create_image_generator()
    return image_generator

def image_to_base64(image: Image.Image) -> str:
    """Convert PIL Image to base64 string"""
    if image is None:
        return None
    buffered = BytesIO()
    image.save(buffered, format="PNG")
    img_str = base64.b64encode(buffered.getvalue()).decode()
    return f"data:image/png;base64,{img_str}"

@app.get("/")
async def root():
    """Health check endpoint"""
    return {"status": "ok", "message": "AI Storyteller API is running"}

@app.post("/api/generate-ideas", response_model=IdeaResponse)
async def generate_ideas(request: IdeaRequest):
    """Generate story ideas for a given category"""
    try:
        logger.info(f"Generating ideas for category: {request.category}")
        generator = get_idea_generator()
        ideas = generator.generate_ideas(request.category)
        return IdeaResponse(ideas=ideas)
    except Exception as e:
        logger.error(f"Error generating ideas: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/generate-story")
async def generate_story(request: StoryRequest):
    """Generate a complete story with images"""
    try:
        logger.info(f"Generating story for prompt: {request.prompt}")
        
        # Generate story text
        wf = get_workflow()
        final_state = wf.run(request.prompt)
        
        if final_state.get("error_message"):
            raise HTTPException(status_code=500, detail=final_state["error_message"])
        
        if not final_state.get("story"):
            raise HTTPException(status_code=500, detail="No story was generated")
        
        story = final_state["story"]
        
        # Generate images
        img_gen = get_image_generator()
        img_gen.create_story_folder(story.title)
        
        # Generate cover image
        story_summary = story.sections[0].content[:200] if story.sections else ""
        cover_image = img_gen.generate_cover_image(
            title=story.title,
            category=story.category.value,
            story_summary=story_summary
        )
        
        # Generate chapter images
        chapters = []
        for idx, section in enumerate(story.sections, 1):
            chapter_image = img_gen.generate_chapter_image(
                chapter_title=section.title,
                chapter_content=section.content,
                category=story.category.value,
                chapter_number=idx
            )
            
            chapters.append({
                "number": idx,
                "title": section.title,
                "content": section.content,
                "image": image_to_base64(chapter_image) if chapter_image else None
            })
        
        # Prepare response
        response = {
            "title": story.title,
            "category": story.category.value,
            "target_age": story.target_age,
            "cover_image": image_to_base64(cover_image) if cover_image else None,
            "chapters": chapters
        }
        
        logger.info(f"Story generated successfully: {story.title}")
        return JSONResponse(content=response)
        
    except Exception as e:
        logger.error(f"Error generating story: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/categories")
async def get_categories():
    """Get available story categories"""
    return {
        "categories": [
            {
                "key": "Adventure",
                "name": "Adventure",
                "description": "Exciting quests and journeys",
                "icon": "🏰"
            },
            {
                "key": "Funny",
                "name": "Funny",
                "description": "Silly and humorous stories",
                "icon": "😄"
            },
            {
                "key": "Fantasy",
                "name": "Fantasy",
                "description": "Magical worlds and creatures",
                "icon": "✨"
            },
            {
                "key": "Moral",
                "name": "Moral",
                "description": "Stories with important life lessons",
                "icon": "❤️"
            }
        ]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

