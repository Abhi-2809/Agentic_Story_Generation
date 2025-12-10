"""
Idea Generator Agent for LLMStoryTeller.
Generates creative story ideas based on categories using LLM.
"""

import logging
from typing import Dict, Any
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class IdeaGeneratorAgent:
    """
    Agent responsible for generating creative story ideas based on categories.
    Uses OpenAI LLM to create fresh, engaging story concepts for children.
    """
    
    def __init__(self, model_name: str = "gpt-3.5-turbo", temperature: float = 0.8):
        """
        Initialize the idea generator agent.
        
        Args:
            model_name: OpenAI model to use for idea generation
            temperature: Higher temperature for more creative ideas
        """
        import os
        from dotenv import load_dotenv
        
        # Force reload .env file to get latest API key
        load_dotenv(override=True)
        api_key = os.getenv('OPENAI_API_KEY')
        
        if not api_key:
            raise ValueError("No OpenAI API key found. Please set OPENAI_API_KEY in your .env file.")
        
        # Force set the environment variable
        os.environ['OPENAI_API_KEY'] = api_key
        
        self.llm = ChatOpenAI(
            model=model_name,
            temperature=temperature,
            max_tokens=200,
            api_key=api_key
        )
        
        logger.info(f"IdeaGeneratorAgent initialized with model: {model_name}")
    
    def generate_ideas(self, category: str) -> list:
        """
        Generate 3 creative story ideas for the specified category.
        
        Args:
            category: Story category (Adventure, Funny, Fantasy, Moral)
            
        Returns:
            List of 3 generated story ideas as strings
        """
        logger.info(f"Generating 3 {category} story ideas")
        
        # Category-specific prompts for better ideas
        prompts = {
    "Adventure": """Generate 3 short, punchy adventure story ideas for children aged 5-10.
    Focus on a specific character and a clear goal.
    Constraint: Maximum 15 words per idea. Simple language only.
    Return ONLY 3 lines. No numbering.
    Example: A brave puppy crosses the river to find a lost bone.""",
    
    "Funny": """Generate 3 short, hilarious story concepts for children aged 5-10.
    Focus on a specific silly mistake or mix-up.
    Constraint: Maximum 15 words per idea. Simple language only.
    Return ONLY 3 lines. No numbering.
    Example: A duck wears rainboots but keeps tripping over his own feet.""",
    
    "Fantasy": """Generate 3 short, magical story concepts for children aged 5-10.
    Focus on one magical object or creature.
    Constraint: Maximum 15 words per idea. Simple language only.
    Return ONLY 3 lines. No numbering.
    Example: A little girl finds a teapot that pours endless hot chocolate.""",
    
    "Moral": """Generate 3 short story concepts teaching a lesson for children aged 5-10.
    Focus on a simple choice and its result.
    Constraint: Maximum 15 words per idea. Simple language only.
    Return ONLY 3 lines. No numbering.
    Example: A boy shares his toy and makes a new best friend.""",
}
        
        prompt = prompts.get(category, prompts["Adventure"])
        messages = [HumanMessage(content=prompt)]
        response = self.llm.invoke(messages)
        
        # Parse the response to extract 3 ideas
        ideas_text = response.content.strip()
        
        # Split by newlines and clean up
        ideas = [line.strip() for line in ideas_text.split('\n') if line.strip()]
        
        # Remove any numbering if present (1., 2., 3., etc.)
        cleaned_ideas = []
        for idea in ideas:
            # Remove leading numbers and punctuation
            import re
            cleaned_idea = re.sub(r'^\d+[\.\)]\s*', '', idea)
            cleaned_ideas.append(cleaned_idea)
        
        # Ensure we have exactly 3 ideas
        if len(cleaned_ideas) >= 3:
            result_ideas = cleaned_ideas[:3]
        else:
            # If we got fewer than 3, raise an error
            logger.error(f"Only got {len(cleaned_ideas)} ideas instead of 3")
            raise Exception(f"Failed to generate 3 ideas, only got {len(cleaned_ideas)}")
        
        logger.info(f"Generated 3 {category} ideas successfully")
        return result_ideas


# Factory function for creating idea generator agent
def create_idea_generator(model_name: str = "gpt-3.5-turbo") -> IdeaGeneratorAgent:
    """
    Factory function to create an IdeaGeneratorAgent.
    
    Args:
        model_name: OpenAI model name to use
        
    Returns:
        Configured IdeaGeneratorAgent instance
    """
    return IdeaGeneratorAgent(model_name=model_name)
