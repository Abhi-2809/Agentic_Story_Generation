"""
Story Generator Agent for LLMStoryTeller.
Generates structured stories based on category classification with retry logic.
"""

import json
import logging
from typing import Dict, Any, Optional, List
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage
from utils.pydantic_models import Story, StorySection, StoryCategory, GenerationRequest
from utils.prompts import PromptTemplates

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class StoryGeneratorAgent:
    """
    Agent responsible for generating structured stories based on category and user input.
    Uses OpenAI LLM via LangChain with category-specific prompts and structures.
    """
    
    def __init__(self, model_name: str = "gpt-3.5-turbo", temperature: float = 0.5):
        """
        Initialize the story generator agent.
        
        Args:
            model_name: OpenAI model to use for story generation
            temperature: Temperature for creative generation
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
            max_tokens=4096,  # Increased for longer, more detailed stories with 5-6 sentences per section
            api_key=api_key  # Explicitly pass the API key
        )
        self.prompt_templates = PromptTemplates()
        
    def generate_story(
        self, 
        user_prompt: str, 
        category: str,
        previous_attempt: Optional[str] = None,
        improvement_areas: Optional[List[str]] = None,
        previous_story_object: Optional[Any] = None
    ) -> Story:
        """
        Generate a structured story based on user prompt and category.
        
        Args:
            user_prompt: User's story idea
            category: Story category (Adventure, Funny, Fantasy, Moral)
            previous_attempt: Previous story attempt as text (deprecated, use previous_story_object)
            improvement_areas: Areas to improve from evaluation
            previous_story_object: Previous Story object if regenerating
            
        Returns:
            Story object with structured sections
            
        Raises:
            ValueError: If generation fails or returns invalid format
        """
        logger.info(f"Generating {category} story for prompt: {user_prompt[:50]}...")
        
        # Create generation request
        request = GenerationRequest(
            user_prompt=user_prompt,
            category=StoryCategory(category),
            previous_attempt=previous_attempt,
            improvement_areas=improvement_areas or []
        )
        
        response = None
        try:
            # Get category-specific prompt
            improvement_feedback = ""
            if improvement_areas:
                improvement_feedback = "Focus on: " + "; ".join(improvement_areas)
            
            # Convert previous story to JSON if available
            previous_story_json = ""
            if previous_story_object:
                previous_story_json = self._story_to_json(previous_story_object)
            
            generation_prompt = self.prompt_templates.get_story_generation_prompt(
                category=category,
                user_prompt=user_prompt,
                improvement_feedback=improvement_feedback,
                previous_story_json=previous_story_json
            )
            
            # Call LLM for story generation
            messages = [HumanMessage(content=generation_prompt)]
            response = self.llm.invoke(messages)
            
            # Log the raw response for debugging
            logger.info(f"Raw LLM response (first 300 chars): {response.content[:300]}")
            
            # Parse JSON response
            story_data = self._parse_story_response(response.content)
            
            # Create Story object
            story = self._create_story_object(story_data, category)
            
            logger.info(f"Story generation completed: {story.title}")
            return story
            
        except Exception as e:
            logger.error(f"Error in story generation: {str(e)}")
            if response:
                logger.error(f"LLM Response content: {response.content[:800]}")
            # Re-raise the exception instead of using fallback
            raise Exception(f"Story generation failed: {str(e)}")
    
    def _parse_story_response(self, response_content: str) -> Dict[str, Any]:
        """
        Parse the LLM's JSON response into a dictionary.
        
        Args:
            response_content: Raw LLM response content
            
        Returns:
            Parsed story data dictionary
            
        Raises:
            ValueError: If JSON parsing fails
        """
        try:
            # Clean up response content
            content = response_content.strip()
            
            # Remove markdown code blocks if present (```json or ```JSON or ```)
            if '```' in content:
                # Remove opening code fence (everything before first newline after ```)
                if content.startswith('```'):
                    first_newline = content.find('\n')
                    if first_newline != -1:
                        content = content[first_newline + 1:]
                
                # Remove closing code fence
                if '```' in content:
                    last_fence = content.rfind('```')
                    if last_fence != -1:
                        content = content[:last_fence]
                
                content = content.strip()
            
            # Remove any "json" or "JSON" prefix if present
            content = content.replace('json\n', '').replace('JSON\n', '')
            content = content.strip()
            
            # Find JSON content between curly braces
            start_idx = content.find('{')
            end_idx = content.rfind('}') + 1
            
            if start_idx == -1 or end_idx == 0:
                logger.error(f"No JSON braces found. Content: {content[:300]}")
                raise ValueError("No JSON found in response")
            
            json_content = content[start_idx:end_idx]
            
            logger.info(f"Extracted JSON (first 200 chars): {json_content[:200]}")
            
            # Parse JSON
            story_data = json.loads(json_content)
            
            # Validate required fields
            if "title" not in story_data or "sections" not in story_data:
                raise ValueError("Missing required fields in story data")
            
            return story_data
            
        except json.JSONDecodeError as e:
            logger.error(f"JSON parsing error: {str(e)}")
            if 'json_content' in locals():
                logger.error(f"Failed JSON content: {json_content[:500]}")
            else:
                logger.error(f"Failed content: {content[:500]}")
            raise ValueError(f"Invalid JSON in story response: {str(e)}")
    
    def _create_story_object(self, story_data: Dict[str, Any], category: str) -> Story:
        """
        Create a Story object from parsed data.
        
        Args:
            story_data: Parsed story data dictionary
            category: Story category
            
        Returns:
            Story object with validated sections
        """
        # Create story sections
        sections = []
        for section_data in story_data["sections"]:
            section = StorySection(
                title=section_data.get("title", "Untitled Section"),
                content=section_data.get("content", ""),
                image_prompt=section_data.get("image_prompt", "A colorful children's book illustration")
            )
            sections.append(section)
        
        # Create complete story
        story = Story(
            title=story_data["title"],
            category=StoryCategory(category),
            sections=sections,
            target_age="5-10"
        )
        
        return story
    
    
    def regenerate_story(
        self, 
        user_prompt: str, 
        category: str,
        previous_story: str,
        failed_criteria: List[str],
        previous_story_object: Optional[Any] = None
    ) -> Story:
        """
        Regenerate story with improvements based on evaluation feedback.
        
        Args:
            user_prompt: Original user prompt
            category: Story category
            previous_story: Previous story attempt as text
            failed_criteria: List of criteria that failed evaluation
            previous_story_object: Previous Story object if available
            
        Returns:
            Improved Story object
        """
        logger.info(f"Regenerating story with improvements for: {failed_criteria}")
        
        # Map failed criteria to improvement areas
        improvement_areas = []
        for criterion in failed_criteria:
            if criterion == "violence_hate_speech":
                improvement_areas.append("Remove any violent or inappropriate content")
            elif criterion == "language_simplicity_readability":
                improvement_areas.append("Use simpler language appropriate for ages 5-10")
            elif criterion == "engagement_creativity":
                improvement_areas.append("Make the story more engaging and creative")
            elif criterion == "coherence_logical_flow":
                improvement_areas.append("Improve the logical flow and coherence")
            elif criterion == "completeness":
                improvement_areas.append("Ensure the story has a complete narrative arc")
        
        return self.generate_story(
            user_prompt=user_prompt,
            category=category,
            previous_attempt=previous_story,
            improvement_areas=improvement_areas,
            previous_story_object=previous_story_object
        )
    
    def __call__(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        LangGraph node function for story generation.
        
        Args:
            state: Current state dictionary
            
        Returns:
            Updated state with generated story
        """
        user_prompt = state.get("user_prompt", "")
        category = state.get("category", "Adventure")
        
        # Check if this is a regeneration
        previous_attempt = state.get("previous_story")
        failed_criteria = state.get("failed_criteria", [])
        previous_story_object = state.get("previous_story_object")
        
        if not user_prompt:
            raise ValueError("No user_prompt found in state")
        
        # Generate story
        if previous_attempt and failed_criteria:
            story = self.regenerate_story(
                user_prompt=user_prompt,
                category=category,
                previous_story=previous_attempt,
                failed_criteria=failed_criteria,
                previous_story_object=previous_story_object
            )
        else:
            story = self.generate_story(
                user_prompt=user_prompt,
                category=category
            )
        
        # Update state
        state["story"] = story
        state["story_text"] = self._story_to_text(story)
        
        logger.info(f"Story generation completed: {story.title}")
        
        return state
    
    def _story_to_text(self, story: Story) -> str:
        """
        Convert Story object to plain text for evaluation.
        
        Args:
            story: Story object
            
        Returns:
            Plain text representation of the story
        """
        text_parts = [f"Title: {story.title}\n"]
        
        for section in story.sections:
            text_parts.append(f"{section.title}: {section.content}")
        
        return "\n\n".join(text_parts)
    
    def _story_to_json(self, story: Story) -> str:
        """
        Convert Story object to JSON string for feedback loop.
        
        Args:
            story: Story object
            
        Returns:
            JSON string representation of the story
        """
        story_dict = {
            "title": story.title,
            "sections": [
                {
                    "title": section.title,
                    "content": section.content
                }
                for section in story.sections
            ]
        }
        return json.dumps(story_dict, indent=2)


# Factory function for creating story generator agent
def create_story_generator(model_name: str = "gpt-3.5-turbo") -> StoryGeneratorAgent:
    """
    Factory function to create a StoryGeneratorAgent.
    
    Args:
        model_name: OpenAI model name to use
        
    Returns:
        Configured StoryGeneratorAgent instance
    """
    return StoryGeneratorAgent(model_name=model_name)
