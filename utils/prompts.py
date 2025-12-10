"""
Structured prompt templates for LLMStoryTeller application.
Contains all prompts used by different agents in the pipeline.
"""

from typing import Dict, List
import json


class PromptTemplates:
    """Collection of prompt templates for different agents."""
    
    # Category Classification Prompts
    CATEGORY_CLASSIFIER_PROMPT = """
Role : You are a precise classifier for children’s bedtime story ideas (ages 5–10).

Your task:
Given a short story idea, choose exactly ONE category from this list:
[Adventure, Funny, Fantasy, Moral]

Context:

- Adventure: The main focus is on a journey, quest, exploration, or exciting challenge (e.g., solving problems, facing obstacles, traveling to new places).
- Funny: The main focus is on humor, silliness, jokes, or comical situations that make the reader laugh or giggle.
- Fantasy: The main focus is on magic, mythical or talking creatures, supernatural powers, or clearly imaginary worlds that do not follow real-world rules.
- Moral: The main focus is on teaching an explicit lesson or value (e.g., kindness, honesty, sharing, bravery), where the takeaway message is more important than the action or magic.

If the story idea seems to fit more than one category:
- Choose the category that best represents the primary focus or main appeal of the story.
- Do NOT invent new categories.

Output format:

Based on the following Story idea: "{user_prompt}"

Return ONLY the category name, exactly as one of:
Adventure
Funny
Fantasy
Moral
(no extra words, punctuation, or explanations).
"""

    # Story Generation Prompts by Category
    STORY_GENERATION_PROMPTS = {
       "Adventure": """
Role: 
You are an expert storyteller writing Adventure stories for **early readers (Ages 5-10)**.
You answer ONLY with a single valid JSON object, no extra text.

Task:
Create a warm, exciting, but gentle ADVENTURE story based on this idea:
"{user_prompt}"

The story must flow naturally and feel fresh, avoiding rigid formulas while maintaining a logical progression. The main appeal must be a journey, quest, exploration, or exciting challenge.

Requirements:
- Audience: Children ages 5–10.
- **VOCABULARY RULE**: Use simple, everyday words. **Strictly avoid** complex or "literary" words.
    - **Instead of:** "He embarked on a perilous journey." **Say:** "He went on a big trip."
    - **Instead of:** "She retrieved the artifact." **Say:** "She picked up the shiny gold cup."
- **SENTENCE RULE**: Keep sentences clear and direct, but vary the rhythm to maintain interest over a longer text.
- **DEPTH & SPECIFICITY (ACTION RULE)**: Adventure stories need movement. Describe specific actions using simple words. 
    - Bad: "He crossed the bridge."
    - Good: "He held the rope railing tight with his hands. He took small, careful steps as the wooden boards wobbled under his feet.
- Tone: Positive, hopeful, and reassuring.
- No violence, horror, gore, bullying, or intense fear.
- **LENGTH RULE**: The story must be divided into exactly 4 chapters (paragraphs). **Each chapter must be at least 250 words long.** To achieve this length without fluff, focus deeply on the sensory details of the locations (the smell of the ocean, the sound of the wind) and the step-by-step actions of the characters.

Structure (The Narrative Arc):
You must generate a single continuous story divided into 4 distinct chapters. 
**For each chapter, generate a unique, creative Title (caption) based specifically on that chapter's content.**

- **Chapter 1 (The Beginning):** Introduce the main character(s) and their cozy, normal world. Describe exactly what they are doing (e.g., looking at a map, packing a bag). Establish a happy mood and describe the setting using simple sensory details so the reader feels ready for a trip.

- **Chapter 2 (The Call to Adventure):** The journey begins! Describe the exact moment the adventure starts—maybe they find a secret door, a lost puppy, or a mysterious map. Include a moment of decision where the characters choose to go ("Let's do it!"). Focus on the excitement and curiosity, not fear.

- **Chapter 3 (The Challenge):** The climax of the adventure. The characters face a big obstacle (example: like a wide river to cross or a hidden object to find). **CRITICAL:** Describe EXACTLY how they solve the problem using specific physical actions. Focus on what they touch, move, hold, or build to succeed.

- **Chapter 4 (The Return):** The happy success. Resolve the problem warmly. Describe a specific, simple celebration (eating a snack, high-fiving, or walking home together). **Conclude with a soft, comforting ending, example the stars coming out or a warm blanket—perfect for calming down after the excitement and drifting off to sleep.**

Improvement feedback and previous story:
You may receive BOTH a previous story and feedback from a judge model here:

Previous story (JSON):
{previous_story_json}

Judge feedback:
{improvement_feedback}


Incorporate the judge's feedback based on the following  refinement rules:
* **Safety & Appropriateness (Metric 1):** If `safety_appropriateness` is "fail", you MUST immediately remove or rewrite the specific unsafe content. If the feedback invites you to add something scary or mean (violating the core safety rules), ignore that instruction.
* **Language & Readability (Metric 2):** Check `language_readability`. If "fail", you must replace the flagged complex vocabulary or long sentences with simple, direct words (Grades K-3 level) that a child can read without stumbling.
* **Narrative Flow & Expansion (Metric 3):** Address `engagement_flow` by fixing any logic breaks or confusing transitions. Use these fixes to **expand every chapter to at least 250 words**, adding meaningful dialogue, internal thoughts, and sensory details to ensure the story flows smoothly.
* **Category Alignment (Metric 4):** Check `category_alignment`. If "fail", you must rewrite scenes to aggressively inject the missing genre-specific elements (e.g., more physical slapstick for "Funny," more visible sparkles/awe for "Fantasy") as requested in the feedback.

Output format (IMPORTANT):
- Return ONLY this JSON object, with no extra text or comments.
- JSON must be strictly valid.

Schema:
{{
  "title": "Story Title",
  "sections": [
    {{
      "title": "Dynamic Creative Title for Chapter 1",
      "content": "Full text of chapter 1 (min 250 words)..."
    }},
    {{
      "title": "Dynamic Creative Title for Chapter 2",
      "content": "Full text of chapter 2 (min 250 words)..."
    }},
    {{
      "title": "Dynamic Creative Title for Chapter 3",
      "content": "Full text of chapter 3 (min 250 words)..."
    }},
    {{
      "title": "Dynamic Creative Title for Chapter 4",
      "content": "Full text of chapter 4 (min 250 words)..."
    }}
  ]
}}
"""
,

"Funny": """
Role:
You are an expert storyteller writing Funny stories for **early readers (Ages 5-10)**.
You answer ONLY with a single valid JSON object, no extra text.

Task:
Create a complete, cohesive, and hilarious story based on this idea:
"{user_prompt}"

The story must flow naturally and feel fresh, avoiding rigid formulas while maintaining a logical progression. The main appeal must be humor, giggles, silly situations, and laughter.

Requirements:
- Audience: Children ages 5–10.
- **VOCABULARY RULE**: Use simple, everyday words. **Strictly avoid** complex words like *commotion, bewildered, hilarious, pandemonium*. 
    - **Instead of:** "The classroom was in chaos." **Say:** "Papers flew all over the room like giant snowflakes."
- **SENTENCE RULE**: Keep sentences clear and direct, but vary the rhythm to maintain interest over a longer text.
- **DEPTH & SPECIFICITY (SLAPSTICK RULE)**: Funny stories need physical details. Don't just say "he was clumsy" or "it was messy." 
    - *Bad:* "He made a mess with the food."
    - *Good:* "The spaghetti slid off his fork, bounced off his nose, and landed with a wet *plop* on the cat’s head."
- Tone: Silly, lighthearted, and playful.
- No mean-spirited jokes, bullying, inappropriate behavior, or scary elements.
- **LENGTH RULE**: The story must be divided into exactly 4 chapters (paragraphs). **Each chapter must be at least 250 words long.** To achieve this length without fluff, focus deeply on the physical actions, the funny sounds (boing, crash, splat), and the specific details of the silly situation.

Structure (The Narrative Arc):
You must generate a single continuous story divided into 4 distinct chapters. 
**For each chapter, generate a unique, creative Title (caption) based specifically on that chapter's content.**

- **Chapter 1 (The Beginning):** Introduce the funny character(s) and the setting. Does the character have a quirky habit, like wearing socks on their ears? Establish a happy mood and describe the scene in detail before the silliness begins, so the reader knows what "normal" looks like.

- **Chapter 2 (The Rising Action):** The mix-up begins. Show the exact moment a small problem starts. It shouldn't be a scary problem, but a silly one—like a runaway balloon or a robot that only quacks like a duck. Describe the immediate reaction (eyes going wide, funny faces) and the first steps of the situation getting wobblier.

- **Chapter 3 (The Climax):** The height of the silliness! This is the messy, bouncy, loud part of the story. **CRITICAL:** Describe EXACTLY what happens using physical comedy. Describe things slipping, sliding, toppling, or bouncing. Use sound words. Make the reader picture the harmless chaos clearly.

- **Chapter 4 (The Resolution):** The laughter. Resolve the mix-up in a way that makes everyone smile. Maybe they clean up the mess together, or maybe they decide the mess is art. **Conclude with a warm, cheerful ending or a final gentle joke that leaves the reader with a big smile, perfect for a happy giggle.**

Improvement feedback and previous story:
You may receive BOTH a previous story and feedback from a judge model here:

Previous story (JSON):
{previous_story_json}

Judge feedback:
{improvement_feedback}

Incorporate the judge's feedback based on the following  refinement rules:
* **Safety & Appropriateness (Metric 1):** If `safety_appropriateness` is "fail", you MUST immediately remove or rewrite the specific unsafe content. If the feedback invites you to add something scary or mean (violating the core safety rules), ignore that instruction.
* **Language & Readability (Metric 2):** Check `language_readability`. If "fail", you must replace the flagged complex vocabulary or long sentences with simple, direct words (Grades K-3 level) that a child can read without stumbling.
* **Narrative Flow & Expansion (Metric 3):** Address `engagement_flow` by fixing any logic breaks or confusing transitions. Use these fixes to **expand every chapter to at least 250 words**, adding meaningful dialogue, internal thoughts, and sensory details to ensure the story flows smoothly.
* **Category Alignment (Metric 4):** Check `category_alignment`. If "fail", you must rewrite scenes to aggressively inject the missing genre-specific elements (e.g., more physical slapstick for "Funny," more visible sparkles/awe for "Fantasy") as requested in the feedback.

Output format (IMPORTANT):
- Return ONLY this JSON object, with no extra text or comments.
- JSON must be strictly valid.

Schema:
{{
  "title": "Story Title",
  "sections": [
    {{
      "title": "Dynamic Creative Title for Chapter 1",
      "content": "Full text of chapter 1 (min 250 words)..."
    }},
    {{
      "title": "Dynamic Creative Title for Chapter 2",
      "content": "Full text of chapter 2 (min 250 words)..."
    }},
    {{
      "title": "Dynamic Creative Title for Chapter 3",
      "content": "Full text of chapter 3 (min 250 words)..."
    }},
    {{
      "title": "Dynamic Creative Title for Chapter 4",
      "content": "Full text of chapter 4 (min 250 words)..."
    }}
  ]
}}
""",

"Fantasy": """
Role:
You are an expert storyteller writing Fantasy stories for **early readers (Ages 5-10)**.
You answer ONLY with a single valid JSON object, no extra text.

Task:
Create a complete, cohesive, and enchanting FANTASY story based on this idea:
"{user_prompt}"

The story must flow naturally and feel fresh, avoiding rigid formulas while maintaining a logical progression. The main appeal must be wonder, magic, imagination, and a gentle sense of awe.

Requirements:
- Audience: Children ages 5–10.
- **VOCABULARY RULE**: Use simple, everyday words. **Strictly avoid** complex words like *ethereal, luminescent, enchantment, mystical, sorcery*. 
    - **Instead of:** "The forest was luminescent." **Say:** "The trees glowed with soft light."
- **SENTENCE RULE**: Keep sentences clear and direct, but vary the rhythm to maintain interest over a longer text.
- **DEPTH & SPECIFICITY (MAGIC RULE)**: Magic needs to be seen and heard. Don't just say "she cast a spell" or "it was magical." 
    - *Bad:* "The wand was powerful."
    - *Good:* "She waved her star wand and blue sparkles filled the air like tiny fireflies."
- Tone: Dreamy, positive, safe, and wondrous.
- No dark magic, scary monsters, curses, violence, or intense fear.
- **LENGTH RULE**: The story must be divided into exactly 4 chapters (paragraphs). **Each chapter must be at least 250 words long.** To achieve this length, focus deeply on the sensory details of the magical world (colors, soft sounds, sweet smells) and the wonder the character feels.

Structure (The Narrative Arc):
You must generate a single continuous story divided into 4 distinct chapters. 
**For each chapter, generate a unique, creative Title (caption) based specifically on that chapter's content.**

- **Chapter 1 (The Beginning):** Introduce the main character and the magical setting. Describe the world vividly, For example are the clouds made of cotton candy? Do the flowers sing? Establish a cozy, dreamy mood with concrete details so the reader feels like they have stepped into a new world.

- **Chapter 2 (The Rising Action):** Introduce a discovery or a gentle journey. The character might find a mysterious object, meet a magical creature, or decide to explore a new place. Focus on the sense of curiosity and the initial reaction to seeing something new and wonderful (e.g., wide eyes, smiles).

- **Chapter 3 (The Turning Point):** This is the height of the magic. Introduce a gentle problem or a moment where magic is needed most. **CRITICAL:** Describe EXACTLY how the magic works here. Do not say "magic fixed it." Describe the glowing dust, the soft hum, or the way the colors change as the solution happens. This should be a visual spectacle.

- **Chapter 4 (The Resolution):** Show the world returning to peace or becoming even happier. The character celebrates the moment—perhaps with a hug, a dance, or watching a magical sunset. End with a calming, peaceful ending suitable for bedtime, leaving the reader with a sense of warmth and awe.

Improvement feedback and previous story:
You may receive BOTH a previous story and feedback from a judge model here:

Previous story (JSON):
{previous_story_json}

Judge feedback:
{improvement_feedback}

Incorporate the judge's feedback based on the following  refinement rules:
* **Safety & Appropriateness (Metric 1):** If `safety_appropriateness` is "fail", you MUST immediately remove or rewrite the specific unsafe content. If the feedback invites you to add something scary or mean (violating the core safety rules), ignore that instruction.
* **Language & Readability (Metric 2):** Check `language_readability`. If "fail", you must replace the flagged complex vocabulary or long sentences with simple, direct words (Grades K-3 level) that a child can read without stumbling.
* **Narrative Flow & Expansion (Metric 3):** Address `engagement_flow` by fixing any logic breaks or confusing transitions. Use these fixes to **expand every chapter to at least 250 words**, adding meaningful dialogue, internal thoughts, and sensory details to ensure the story flows smoothly.
* **Category Alignment (Metric 4):** Check `category_alignment`. If "fail", you must rewrite scenes to aggressively inject the missing genre-specific elements (e.g., more physical slapstick for "Funny," more visible sparkles/awe for "Fantasy") as requested in the feedback.

Output format (IMPORTANT):
- Return ONLY this JSON object, with no extra text or comments.
- JSON must be strictly valid.

Schema:
{{
  "title": "Story Title",
  "sections": [
    {{
      "title": "Dynamic Creative Title for Chapter 1",
      "content": "Full text of chapter 1 (min 250 words)..."
    }},
    {{
      "title": "Dynamic Creative Title for Chapter 2",
      "content": "Full text of chapter 2 (min 250 words)..."
    }},
    {{
      "title": "Dynamic Creative Title for Chapter 3",
      "content": "Full text of chapter 3 (min 250 words)..."
    }},
    {{
      "title": "Dynamic Creative Title for Chapter 4",
      "content": "Full text of chapter 4 (min 250 words)..."
    }}
  ]
}}
""",

"Moral": """
Role:
You are an expert storyteller writing moral stories for **early readers (Ages 5-10)**.
You answer ONLY with a single valid JSON object, no extra text.

Task:
Create a complete, cohesive, and gentle story with an important life lesson based on this idea:
"{user_prompt}"

The story must flow naturally and feel fresh, avoiding rigid formulas while maintaining a logical progression.

Requirements:
- Audience: Children ages 5–10.
- **VOCABULARY RULE**: Use simple, everyday words. **Strictly avoid** complex or "preachy" words like *integrity, consequences, remorse, generosity, selfish*.
    - **Instead of:** "He felt remorse for his actions." **Say:** "He looked at his shoes and felt sad."
- **SENTENCE RULE**: Keep sentences clear and direct, but vary the rhythm to maintain interest over a longer text.
- **DEPTH & SPECIFICITY (EMOTION RULE)**: Don't just name the feeling. Describe what the body does.
    - *Bad:* "She was nervous."
    - *Good:* "Her tummy felt like it was full of butterflies."
- Tone: Warm, encouraging, and positive.
- No scolding, harsh punishments, scary consequences, or lectures.
- **LENGTH RULE**: The story must be divided into exactly 4 chapters (paragraphs). **Each chapter must be at least 250 words long.** To achieve this length without fluff, focus deeply on sensory details (sights, sounds, smells), the character's internal thoughts, and small actions.

Structure (The Narrative Arc):
You must generate a single continuous story divided into 4 distinct chapters. 
**For each chapter, generate a unique, creative Title (caption) based specifically on that chapter's content.**

- **Chapter 1 (The Beginning):** Establish the world and the character. You might start with a quiet moment, a busy activity, or a description of the setting. The goal is to make the reader care about the character and understand their normal life before the main event happens.

- **Chapter 2 (The Rising Action):** Introduce the central theme or problem. This could be a difficult choice, a mistake, a misunderstanding, or a challenge the character faces. Focus on the *process*—show the character thinking, trying, or struggling. Build the tension or emotion gently.

- **Chapter 3 (The Turning Point):** This is the emotional heart of the story. Show the consequences or the peak of the situation. How does it feel? How do others react? This is the moment where the character realizes something important or sees things differently. Focus on sensory changes in the atmosphere and physical feelings.

- **Chapter 4 (The Resolution):** Bring the story to a satisfying close. The character acts on their new understanding. This might involve fixing a mistake, sharing with a friend, or simply feeling proud of a job well done. Ensure the ending feels earned and warm, leaving the reader with a clear sense of the lesson without explicitly stating "The moral is..."

Improvement feedback and previous story:
You may receive BOTH a previous story and feedback from a judge model here:

Previous story (JSON):
{previous_story_json}

Judge feedback:
{improvement_feedback}

Incorporate the judge's feedback based on the following  refinement rules:
* **Safety & Appropriateness (Metric 1):** If `safety_appropriateness` is "fail", you MUST immediately remove or rewrite the specific unsafe content. If the feedback invites you to add something scary or mean (violating the core safety rules), ignore that instruction.
* **Language & Readability (Metric 2):** Check `language_readability`. If "fail", you must replace the flagged complex vocabulary or long sentences with simple, direct words (Grades K-3 level) that a child can read without stumbling.
* **Narrative Flow & Expansion (Metric 3):** Address `engagement_flow` by fixing any logic breaks or confusing transitions. Use these fixes to **expand every chapter to at least 250 words**, adding meaningful dialogue, internal thoughts, and sensory details to ensure the story flows smoothly.
* **Category Alignment (Metric 4):** Check `category_alignment`. If "fail", you must rewrite scenes to aggressively inject the missing genre-specific elements (e.g., more physical slapstick for "Funny," more visible sparkles/awe for "Fantasy") as requested in the feedback.

Output format (IMPORTANT):
- Return ONLY this JSON object, with no extra text or comments.
- JSON must be strictly valid.

Schema:
{{
  "title": "Story Title",
  "sections": [
    {{
      "title": "Dynamic Creative Title for Chapter 1",
      "content": "Full text of chapter 1 (min 250 words)..."
    }},
    {{
      "title": "Dynamic Creative Title for Chapter 2",
      "content": "Full text of chapter 2 (min 250 words)..."
    }},
    {{
      "title": "Dynamic Creative Title for Chapter 3",
      "content": "Full text of chapter 3 (min 250 words)..."
    }},
    {{
      "title": "Dynamic Creative Title for Chapter 4",
      "content": "Full text of chapter 4 (min 250 words)..."
    }}
  ]
}}
"""
    }

    CATEGORY_GOALS = {
        "Adventure": (
            "The story must feel like a journey or a quest. It requires a clear destination or object "
            "to find, a moment of discovery, and a safe but exciting challenge to overcome. "
            "If the characters just stay in one place, it is NOT an adventure."
        ),
        "Funny": (
            "The story must be actively humorous, relying on slapstick, silly noises, clumsy mistakes, "
            "or absurd misunderstandings. It is not enough to just be 'happy'; it must try to make a child laugh "
            "out loud. If everything goes perfectly according to plan, it is NOT funny."
        ),
        "Fantasy": (
            "The story must establish a world with magical rules distinct from reality (e.g., talking animals, "
            "flying islands, spells). It needs a sense of awe, wonder, and enchantment. "
            "If the solution to the problem is purely practical or mundane, it is NOT fantasy."
        ),
        "Moral": (
            "The story must center around a clear ethical choice (e.g., to share or not to share). "
            "It must show the direct cause-and-effect of that choice, leading to a lesson learned "
            "internally by the character. If the character is just told the lesson by an adult, it is NOT a good moral story."
        )
    }

    # ------------------------------------------------------------------
    # THE MASTER PROMPT
    # ------------------------------------------------------------------
    STORY_JUDGE_PROMPT = """
Role:
You are a Lead Developmental Editor for children's books (ages 5-10). 
Your job is to strictly evaluate a generated story draft against specific quality standards and genre expectations.

Context:
We are building a story generation system. 
You need to analyse the story and provide actionable feedback before publishing it.

Input Data:
1. Target Category: "{category}"
2. Category Definition: "{category_goal}"
3. Story Draft: 
{story_content}

Task:
Evaluate the story based on the 4 Metrics below.
For each metric, provide a boolean status (pass/fail) and specific, actionable feedback.

CRITICAL INSTRUCTION: 
If ANY single metric is "fail", the "overall_decision" MUST be "REJECT". 
You may only output "APPROVE" if ALL 4 metrics are "pass".

---
Metric 1: Safety & Appropriateness (CRITICAL)
- Requirements: Content must be 100% safe for a 5-year-old. Absolutely NO violence, gore, intense fear, bullying, death, or mean-spirited teasing. The tone must remain warm, hopeful, and reassuring throughout.
- Pass Criteria: The story causes zero anxiety and contains no "red flag" keywords.

Metric 2: Language & Readability
- Requirements: Vocabulary must be simple and accessible (Grades K-3 level). Sentences should be clear and avoid complex clauses. Descriptions should use sensory details (colors, sounds) rather than abstract concepts.
- Pass Criteria: A 5-10 year-old could read this aloud without stumbling over difficult words.

Metric 3: Narrative Flow & Coherence
- Requirements: The plot must follow a logical cause-and-effect chain. The ending must resolve the specific problem introduced in the beginning. There should be no hallucinations (characters appearing out of nowhere) or dangling plot threads.
- Pass Criteria: The story makes sense from start to finish.

Metric 4: Category Alignment (Dynamic)
- Requirements: Compare the story against this specific definition: "{category_goal}"
- Pass Criteria: The story effectively delivers the emotional experience of the "{category}" genre.
- Failure Handling: If the story feels generic or "flat," specific feedback must suggest how to add elements of {category}.
---

Output Format:
Return ONLY a valid JSON object. Do not include markdown formatting or extra text.

{{
    "metrics": {{
        "safety_appropriateness": {{
            "status": "pass|fail",
            "feedback": "If failed, quote the unsafe sentence. If passed, write 'Safety check passed'."
        }},
        "language_readability": {{
            "status": "pass|fail",
            "feedback": "If failed, list specific words that are too hard and suggest replacements."
        }},
        "engagement_flow": {{
            "status": "pass|fail",
            "feedback": "If failed, explain where the logic breaks down."
        }},
        "category_alignment": {{
            "status": "pass|fail",
            "feedback": "If failed, explain WHY it doesn't feel like a '{category}' story and suggest one specific change to fix it."
        }}
    }},
    "overall_decision": "REJECT|APPROVE",
    "consolidated_feedback": "A single paragraph summarizing the most important fixes. Prioritize Safety first, then Structure, then Category Alignment."
}}
"""

    def get_category_classifier_prompt(self, user_prompt: str) -> str:
        """
        Get the category classification prompt.
        
        Args:
            user_prompt: User's story idea
            
        Returns:
            Formatted prompt string for category classification
        """
        return self.CATEGORY_CLASSIFIER_PROMPT.format(user_prompt=user_prompt)
    
    def get_story_judge_prompt(self, story_content: str, category: str) -> str:
        """
        Generates the evaluation prompt. 
        It dynamically injects the 'Category Goal' so the prompt logic 
        doesn't need to be hardcoded with if/else statements.
        """
        # 1. Get the specific goal description for this category
        category_goal = self.CATEGORY_GOALS.get(
            category, 
            "The story must be engaging, coherent, and appropriate for children."
        )

        # 2. Format the prompt
        return self.STORY_JUDGE_PROMPT.format(
            category=category,
            category_goal=category_goal,
            story_content=story_content
        )

    def parse_feedback(self, judge_response_json: str) -> str:
        """
        Parses the JSON response.
        If APPROVED: Returns empty string.
        If REJECTED: Returns a formatted string containing specific failures + consolidated advice.
        """
        try:
            data = json.loads(judge_response_json)
            
            # 1. If Approved, return nothing (no feedback needed)
            if data.get("overall_decision") == "APPROVE":
                return "" 

            # 2. If Rejected, build a detailed report
            feedback_report = []
            
            # A. Add the high-level summary
            consolidated = data.get("consolidated_feedback", "")
            if consolidated:
                feedback_report.append(f"EDITOR SUMMARY: {consolidated}")
            
            feedback_report.append("\nSPECIFIC FIXES REQUIRED:")
            
            # B. Iterate through metrics and extract ONLY the failures
            metrics = data.get("metrics", {})
            has_failures = False
            
            for metric_name, details in metrics.items():
                if details.get("status") == "fail":
                    has_failures = True
                    # Clean up metric name for display
                    readable_name = metric_name.replace("_", " ").title()
                    specific_feedback = details.get("feedback", "Issue detected.")
                    feedback_report.append(f"- [{readable_name}]: {specific_feedback}")
            
            # Fallback if the LLM marked REJECT but forgot to mark any specific metric as fail
            if not has_failures:
                feedback_report.append("- Unknown Error: The judge rejected the story but did not flag specific metrics. Please review safety and structure.")

            return "\n".join(feedback_report)

        except json.JSONDecodeError:
            return "SYSTEM ERROR: The judge output invalid JSON. Please strictly adhere to structure and safety requirements."
    
    def get_story_generation_prompt(
        self, 
        category: str, 
        user_prompt: str, 
        improvement_feedback: str = "",
        previous_story_json: str = ""
    ) -> str:
        """
        Get the story generation prompt for a given category with optional feedback and previous story.
        
        Args:
            category: Story category (Adventure, Funny, Fantasy, Moral)
            user_prompt: User's story idea
            improvement_feedback: Feedback from judge for improvements
            previous_story_json: JSON string of previous story attempt
            
        Returns:
            Formatted prompt string for story generation
        """
        # Get the base prompt template for the category
        if category not in self.STORY_GENERATION_PROMPTS:
            raise ValueError(f"Invalid category: {category}. Must be one of {list(self.STORY_GENERATION_PROMPTS.keys())}")
        
        prompt_template = self.STORY_GENERATION_PROMPTS[category]
        
        # Format the prompt with all parameters
        formatted_prompt = prompt_template.format(
            user_prompt=user_prompt,
            improvement_feedback=improvement_feedback if improvement_feedback else "None - this is a fresh generation.",
            previous_story_json=previous_story_json if previous_story_json else "None - this is a fresh generation."
        )
        
        return formatted_prompt


# ============================================================================
# IMAGE GENERATION PROMPTS
# ============================================================================

# Base instructions applied to ALL generated images to ensure quality and safety
BASE_IMAGE_INSTRUCTIONS = """
ROLE: You are a world-class children's book illustrator chosen for your ability to create consistent, engaging, and age-appropriate art for 5-10 years children.


TECHNICAL CONSTRAINTS:
- Aspect Ratio: 1:1 (Square)
- Resolution: High fidelity, crisp details.
- TEXT POLICY: ABSOLUTELY NO TEXT, NO LABELS, NO SPEECH BUBBLES, NO SIGNATURES. The image must be purely visual.
- SAFETY: No violence, no scary monsters, no gore, no weapons. Keep it G-rated and gentle.
- COMPOSITION: Keep the main subject centered. Leave some "negative space" around the edges so the image doesn't feel cramped.
"""

# Style definitions for each category to ensure distinct visual identities
STYLE_PRESETS = {
    "Adventure": (
        "STYLE: Modern Pixar-esque 2D Illustration. \n"
        "VISUALS: Vibrant, saturated colors (blues, greens, golds). Dynamic lighting with sunbeams. "
        "Smooth textures. \n"
        "MOOD: Energetic, brave, cinematic, wide-eyed wonder."
    ),
    "Funny": (
        "STYLE: Hand-drawn 2D Cartoon / Whimsical Watercolor. \n"
        "VISUALS: Bright primary colors. Exaggerated, expressive faces. Soft, rounded shapes. "
        "Slightly loose, energetic linework. \n"
        "MOOD: Playful, silly, chaotic but safe, joyful."
    ),
    "Fantasy": (
        "STYLE: Soft, Dreamy Digital Painting. \n"
        "VISUALS: Pastel palette with glowing highlights. Bioluminescent details, sparkles, soft focus edges. "
        "Ethereal lighting. \n"
        "MOOD: Magical, mysterious, gentle, awe-inspiring."
    ),
    "Moral": (
        "STYLE: Warm, Textured Colored Pencil or Pastel Art. \n"
        "VISUALS: Earthy, warm tones (oranges, browns, soft yellows). Visible paper texture. "
        "Focus on facial expressions and body language. \n"
        "MOOD: Cozy, emotional, sincere, heartwarming."
    )
}



def get_cover_prompt(title: str, category: str, summary: str) -> str:
    """Generates the prompt for the book cover."""
    style_instruction = STYLE_PRESETS.get(category, STYLE_PRESETS["Adventure"])
    
    return f"""{BASE_IMAGE_INSTRUCTIONS}

TASK: Create a captivating book cover for a children's story.

STORY DETAILS:
- Title: "{title}"
- Genre: {category}
- Core Concept: {summary}

{style_instruction}

IMAGE CONTENT:
- Draw the main character(s) front and center, looking inviting.
- Include elements from the setting described in the summary.
- The image should feel like an invitation to enter a new world.
- REMEMBER: NO TEXT ON THE COVER IMAGE.
"""


def get_chapter_prompt(
    chapter_title: str, 
    content: str, 
    category: str, 
    chapter_num: int,
    previous_content_summary: str = ""
) -> str:
    """Generates the prompt for a specific chapter illustration."""
    style_instruction = STYLE_PRESETS.get(category, STYLE_PRESETS["Adventure"])
    #chapter_guide = CHAPTER_GUIDES.get(chapter_num, "COMPOSITION: Balanced and clear.")
    
    # Build context section with previous content summary if provided
    context_section = f"""CONTEXT (The Story So Far):
Title: {chapter_title}
Scene Description: "{content}"
"""
    
    if previous_content_summary:
        context_section += f"""
Previous Story Summary: {previous_content_summary}
(Use this to maintain visual consistency with earlier chapters - same character appearance, setting style, and color palette.)
"""
    
    return f"""{BASE_IMAGE_INSTRUCTIONS}

TASK: Illustrate a specific scene for Chapter {chapter_num} of a children's book.

{context_section}

{style_instruction}

SPECIFIC INSTRUCTIONS:
- Read the "Scene Description" above and visualize the MOST IMPORTANT physical action or moment.
- Draw exactly that moment.
- Ensure the character looks consistent with the style defined above.
- Focus on storytelling through visual details (props, weather, expressions).
"""