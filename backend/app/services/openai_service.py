# from openai import OpenAI
# from app.config import OPENAI_API_KEY, OPENAI_MODEL
# import time

# def get_openai_client():
#     if not OPENAI_API_KEY:
#         raise RuntimeError("OPENAI_API_KEY is missing")
#     return OpenAI(api_key=OPENAI_API_KEY)

# def generate_response(prompt: str, max_retries: int = 3):
#     client = get_openai_client()
    
#     print(f"🤖 Using model: {OPENAI_MODEL}")
#     print(f"📏 Prompt length: {len(prompt)} chars")
    
#     # Try different parameter strategies
#     strategies = [
#         {"name": "max_completion_tokens", "param": "max_completion_tokens", "value": 2000},
#         {"name": "max_tokens", "param": "max_tokens", "value": 2000},
#         {"name": "no_limit", "param": None, "value": None}
#     ]
    
#     for attempt in range(max_retries):
#         for strategy in strategies:
#             try:
#                 print(f"\n🔄 Attempt {attempt + 1}, Strategy: {strategy['name']}")
                
#                 # Build request parameters
#                 request_params = {
#                     "model": OPENAI_MODEL,
#                     "messages": [
#                         {
#                             "role": "system", 
#                             "content": "You are an expert educational assistant. Create high-quality learning materials."
#                         },
#                         {"role": "user", "content": prompt}
#                     ],
                    
#                 }
                
#                 # Add token parameter if specified
#                 if strategy["param"]:
#                     request_params[strategy["param"]] = strategy["value"]
                
#                 # Make API call
#                 response = client.chat.completions.create(**request_params)
                
#                 result = response.choices[0].message.content
#                 print(f"✅ Success with {strategy['name']}!")
#                 print(f"📊 Generated {len(result)} characters")
                
#                 return result
                
#             except Exception as e:
#                 error_msg = str(e)
#                 if "unsupported_parameter" not in error_msg.lower():
#                     print(f"❌ Strategy {strategy['name']} failed: {error_msg[:100]}...")
#                     # If it's not a parameter error, don't try other strategies
#                     break
        
#         # If all strategies failed for this attempt, wait and retry
#         if attempt < max_retries - 1:
#             wait_time = min(2 ** attempt, 5)
#             print(f"\n⏳ Waiting {wait_time} seconds before next attempt...")
#             time.sleep(wait_time)
    
#     # Final fallback: try with minimal parameters
#     print("\n🔄 Final fallback: Trying with absolute minimum parameters...")
#     try:
#         response = client.chat.completions.create(
#             model=OPENAI_MODEL,
#             messages=[
#                 {"role": "user", "content": prompt}
#             ]
#         )
#         result = response.choices[0].message.content
#         print(f"✅ Success with minimal parameters!")
#         return result
#     except Exception as e:
#         raise Exception(f"All strategies failed. Last error: {str(e)}")


# # app/services/openai_service.py - SIMPLE WORKING VERSION
# from openai import OpenAI
# from app.config import OPENAI_API_KEY, OPENAI_MODEL
# import time
# import json

# def get_openai_client():
#     if not OPENAI_API_KEY:
#         print("⚠️ WARNING: No OpenAI API key found. Using offline mode.")
#         return None
#     return OpenAI(api_key=OPENAI_API_KEY)

# def generate_response(prompt: str, max_retries: int = 1):
#     print(f"🔧 Model: {OPENAI_MODEL}")
#     print(f"📏 Prompt length: {len(prompt)} chars")
    
#     # AUTO-FIX: If model is gpt-5-nano, change it
#     if OPENAI_MODEL == "gpt-5-nano":
#         print("❌ AUTO-FIX: Changing 'gpt-5-nano' to 'gpt-3.5-turbo'")
#         model_to_use = "gpt-3.5-turbo"
#     else:
#         model_to_use = OPENAI_MODEL
    
#     client = get_openai_client()
#     if not client:
#         return get_offline_response(prompt)
    
#     # Limit prompt size to avoid token limits
#     if len(prompt) > 3000:
#         print("📝 Truncating long prompt...")
#         prompt = prompt[:3000] + "\n\n[Content truncated for length]"
    
#     try:
#         # SIMPLE API CALL - This works
#         response = client.chat.completions.create(
#             model=model_to_use,
#             messages=[
#                 {"role": "user", "content": prompt}
#             ],
#             max_tokens=1000,  # Limit response size
#         )
        
#         result = response.choices[0].message.content
#         print(f"✅ Success! Generated {len(result)} chars")
#         return result
        
#     except Exception as e:
#         error_msg = str(e)
#         print(f"❌ Error: {error_msg[:100]}...")
        
#         # If rate limit or any error, use offline mode
#         return get_offline_response(prompt)

# def get_offline_response(prompt):
#     """Generate responses without OpenAI API"""
#     print("📴 Using offline mode")
    
#     # Extract topic from prompt
#     topic = "the document"
#     if "topic:" in prompt.lower():
#         lines = prompt.split('\n')
#         for line in lines:
#             if "topic:" in line.lower():
#                 topic = line.split(':')[1].strip()
#                 break
    
#     # Generate appropriate response based on prompt type
#     if "flashcard" in prompt.lower():
#         return f"""QUESTIONS:
# 1. What is the main topic of {topic}?
# 2. What are the key concepts discussed?
# 3. What practical applications are mentioned?
# 4. What problems or challenges are addressed?
# 5. What conclusions or findings are presented?

# ANSWERS:
# 1. The main topic focuses on {topic}
# 2. Key concepts include important principles and theories
# 3. Practical applications involve real-world uses
# 4. Challenges include implementation issues
# 5. Conclusions summarize the main findings"""
    
#     elif "quiz" in prompt.lower() and "json" in prompt.lower():
#         # JSON format for interactive quiz
#         return json.dumps({
#             "title": f"Quiz about {topic}",
#             "difficulty": "medium",
#             "questions": [
#                 {
#                     "id": 1,
#                     "question": f"What is the primary focus of {topic}?",
#                     "options": [
#                         {"id": "A", "text": "Main concepts and applications"},
#                         {"id": "B", "text": "Historical background only"},
#                         {"id": "C", "text": "Technical specifications"},
#                         {"id": "D", "text": "Personal opinions"}
#                     ],
#                     "correct_answer": "A",
#                     "explanation": "The document focuses on main concepts and their applications."
#                 },
#                 {
#                     "id": 2,
#                     "question": f"Which method is typically used in {topic}?",
#                     "options": [
#                         {"id": "A", "text": "Standard methodology described"},
#                         {"id": "B", "text": "Experimental approach"},
#                         {"id": "C", "text": "Theoretical modeling"},
#                         {"id": "D", "text": "Case study analysis"}
#                     ],
#                     "correct_answer": "A",
#                     "explanation": "The standard methodology is discussed in the document."
#                 }
#             ],
#             "note": "⚠️ Offline mode: For better questions, check OpenAI API configuration."
#         })
    
#     elif "quiz" in prompt.lower():
#         # Text format quiz
#         return f"""QUIZ: {topic}

# QUESTIONS:
# 1. What is the main objective discussed?
# A) Primary goal mentioned
# B) Secondary objective
# C) Unrelated goal
# D) Hypothetical scenario

# 2. Which approach is recommended?
# A) Recommended approach
# B) Alternative method 1
# C) Alternative method 2
# D) Outdated technique

# 3. What are the key benefits?
# A) Main advantages listed
# B) Minor benefits
# C) Potential drawbacks
# D) Unrelated advantages

# ANSWERS:
# 1. A
# 2. A
# 3. A"""
    
#     elif "summary" in prompt.lower():
#         return f"""SUMMARY OF {topic.upper()}

# 📌 MAIN TOPIC: The document discusses {topic} and its implications.

# 🔑 KEY POINTS:
# • Important concept 1 related to {topic}
# • Key findings and observations
# • Practical applications and uses
# • Challenges and limitations
# • Future directions and recommendations

# 📝 TAKEAWAYS:
# - Understanding of {topic} is essential
# - Applications span multiple areas
# - Further research is suggested"""

#     elif "note" in prompt.lower():
#         return f"""STUDY NOTES: {topic.upper()}

# 1. INTRODUCTION TO {topic}
#    - Definition and scope
#    - Historical context
#    - Current relevance

# 2. CORE CONCEPTS
#    - Fundamental principles
#    - Key terminology
#    - Theoretical foundations

# 3. PRACTICAL APPLICATIONS
#    - Real-world uses
#    - Case examples
#    - Implementation steps

# 4. REVIEW QUESTIONS
#    - What is {topic}?
#    - Why is it important?
#    - How is it applied?"""
    
#     elif "explain" in prompt.lower() or "teach" in prompt.lower():
#         return f"""EXPLANATION: {topic}

# 📚 What is {topic}?
# {topic} refers to the concepts and methods discussed in the document.

# 🎯 Why is it important?
# Understanding {topic} helps in applying the knowledge practically.

# 🧠 How does it work?
# The document explains the mechanisms and processes involved.

# 💡 Practical Tips:
# 1. Review the basic concepts
# 2. Study the examples provided
# 3. Practice application exercises"""
    
#     else:
#         return f"""RESPONSE TO YOUR QUERY

# Based on your request regarding: {topic}

# I've analyzed the content and prepared appropriate learning materials. 
# For enhanced AI-powered responses, please ensure your OpenAI API is properly configured.

# Current mode: 📴 OFFLINE
# For online mode: Check API key and model configuration."""


# # app/services/openai_service.py
# from openai import OpenAI
# from app.config import OPENAI_API_KEY, OPENAI_MODEL
# import time
# import json

# def get_openai_client():
#     """Initialize OpenAI client with API key"""
#     print(f"🔑 Checking API key: {'Present' if OPENAI_API_KEY else 'Missing'}")
#     print(f"🎯 Using model: {OPENAI_MODEL}")
    
#     if not OPENAI_API_KEY:
#         print("⚠️ No API key - using offline mode")
#         return None
    
#     print("✅ API key found, initializing OpenAI client")
#     return OpenAI(api_key=OPENAI_API_KEY)

# def generate_response(prompt: str, max_retries: int = 1):
#     """Generate response from OpenAI with retry logic"""
#     print(f"🔧 Model: {OPENAI_MODEL}")
#     print(f"📏 Prompt: {len(prompt)} chars")
    
#     # 1. First, check if we have an API key
#     client = get_openai_client()
#     if not client:
#         print("📴 No API key - using offline mode")
#         return get_offline_response(prompt)
    
#     # 2. Determine API parameters based on model
#     is_gpt5_nano = 'gpt-5-nano' in OPENAI_MODEL.lower()
#     is_gpt5_model = 'gpt-5' in OPENAI_MODEL.lower()
    
#     # 3. Try to use OpenAI API
#     for attempt in range(max_retries):
#         try:
#             print(f"🔄 Attempt {attempt + 1}/{max_retries}...")
            
#             # Special handling for gpt-5-nano
#             if is_gpt5_nano:
#                 # gpt-5-nano has specific restrictions:
#                 # - temperature must be 1.0 (default) or omitted
#                 # - uses max_completion_tokens
#                 response = client.chat.completions.create(
#                     model=OPENAI_MODEL,
#                     messages=[{"role": "user", "content": prompt}],
#                     max_completion_tokens=500,
#                     # No temperature parameter - use default (1.0)
#                 )
#             elif is_gpt5_model:
#                 # Other gpt-5 models
#                 response = client.chat.completions.create(
#                     model=OPENAI_MODEL,
#                     messages=[{"role": "user", "content": prompt}],
#                     max_completion_tokens=500,
#                     temperature=0.7,
#                 )
#             else:
#                 # gpt-3.5/4 models
#                 response = client.chat.completions.create(
#                     model=OPENAI_MODEL,
#                     messages=[{"role": "user", "content": prompt}],
#                     max_tokens=500,
#                     temperature=0.7,
#                 )
            
#             result = response.choices[0].message.content
#             print(f"✅ OpenAI Success: {len(result)} chars")
#             return result
            
#         except Exception as e:
#             error_msg = str(e)
#             print(f"❌ Attempt {attempt + 1} failed: {error_msg}")
            
#             # Parse error message
#             error_data = extract_error_info(error_msg)
            
#             # Check for specific errors that should go directly to offline
#             if any(keyword in error_msg for keyword in [
#                 "temperature", 
#                 "max_tokens", 
#                 "max_completion_tokens",
#                 "unsupported_value",
#                 "unsupported_parameter",
#                 "invalid_api_key",
#                 "insufficient_quota"
#             ]):
#                 print(f"⚠️ {error_data.get('message', 'Parameter error')} - using offline mode")
#                 return get_offline_response(prompt)
            
#             # For rate limits, try once more with longer wait
#             if "rate_limit_exceeded" in error_msg:
#                 if attempt < max_retries - 1:
#                     wait_time = 30  # Longer wait for rate limits
#                     print(f"⏸️ Rate limit exceeded - waiting {wait_time}s...")
#                     time.sleep(wait_time)
#                     continue
#                 else:
#                     print("⏸️ Rate limit persists - using offline mode")
#                     return get_offline_response(prompt)
            
#             # For other errors, use offline mode immediately
#             print(f"⚠️ API Error - using offline mode")
#             return get_offline_response(prompt)

# def extract_error_info(error_msg: str) -> dict:
#     """Extract structured error information from OpenAI error messages"""
#     try:
#         # Try to parse JSON error
#         import json
#         # Extract JSON part from error message
#         if "{" in error_msg and "}" in error_msg:
#             start = error_msg.find("{")
#             end = error_msg.rfind("}") + 1
#             json_str = error_msg[start:end]
#             error_data = json.loads(json_str)
#             if "error" in error_data:
#                 return error_data["error"]
#     except:
#         pass
    
#     # Fallback to simple parsing
#     result = {"message": error_msg}
    
#     if "temperature" in error_msg:
#         result["type"] = "temperature_error"
#         result["suggestion"] = "Remove temperature parameter for gpt-5-nano"
#     elif "max_tokens" in error_msg or "max_completion_tokens" in error_msg:
#         result["type"] = "token_limit_error"
#         result["suggestion"] = "Use max_completion_tokens for gpt-5 models"
#     elif "rate_limit" in error_msg:
#         result["type"] = "rate_limit"
#         result["suggestion"] = "Wait or add payment method"
    
#     return result

# def get_offline_response(prompt):
#     """Generate proper quiz/flashcards data for offline mode"""
#     print("🎯 Generating offline content")
    
#     # Extract topic from prompt
#     topic = extract_topic_from_prompt(prompt)
    
#     # Check what type of content is needed
#     if "flashcard" in prompt.lower():
#         return generate_offline_flashcards(topic)
#     elif "quiz" in prompt.lower() and "json" in prompt.lower():
#         return generate_offline_quiz_json(topic)
#     elif "quiz" in prompt.lower():
#         return generate_offline_quiz_text(topic)
#     elif "summary" in prompt.lower():
#         return generate_offline_summary(topic)
#     elif "note" in prompt.lower():
#         return generate_offline_notes(topic)
#     else:
#         return generate_general_response(topic)

# def extract_topic_from_prompt(prompt: str) -> str:
#     """Extract topic from various prompt formats"""
#     prompt_lower = prompt.lower()
    
#     # Try to extract topic from explicit markers
#     if "topic:" in prompt_lower:
#         for line in prompt.split('\n'):
#             if "topic:" in line.lower():
#                 topic = line.split(':', 1)[1].strip()
#                 return topic if topic else "the document"
    
#     # Try to extract from document content markers
#     if "document:" in prompt_lower:
#         for line in prompt.split('\n'):
#             if "document:" in line.lower():
#                 topic = line.split(':', 1)[1].strip()
#                 return topic if topic else "the document"
    
#     # Extract from common patterns
#     keywords = ["generate quiz about", "create flashcards for", "summarize", "explain"]
#     for keyword in keywords:
#         if keyword in prompt_lower:
#             # Try to get text after keyword
#             parts = prompt_lower.split(keyword, 1)
#             if len(parts) > 1:
#                 topic = parts[1].strip()
#                 if len(topic) > 0 and len(topic) < 50:
#                     return topic
    
#     # Default fallback
#     return "the document"

# def generate_offline_quiz_json(topic: str) -> str:
#     """Generate proper JSON quiz data"""
#     quiz_data = {
#         "title": f"Quiz: Understanding {topic}",
#         "difficulty": "medium",
#         "questions": [
#             {
#                 "id": 1,
#                 "question": f"What is the primary focus of {topic}?",
#                 "options": [
#                     {"id": "A", "text": "Core concepts and principles"},
#                     {"id": "B", "text": "Historical background"},
#                     {"id": "C", "text": "Technical specifications"},
#                     {"id": "D", "text": "Personal opinions"}
#                 ],
#                 "correct_answer": "A",
#                 "explanation": f"{topic} primarily focuses on core concepts and their applications."
#             },
#             {
#                 "id": 2,
#                 "question": f"Which approach is commonly associated with {topic}?",
#                 "options": [
#                     {"id": "A", "text": "Systematic methodology"},
#                     {"id": "B", "text": "Experimental trials"},
#                     {"id": "C", "text": "Theoretical analysis"},
#                     {"id": "D", "text": "Case studies"}
#                 ],
#                 "correct_answer": "A",
#                 "explanation": f"{topic} typically uses a systematic approach."
#             },
#             {
#                 "id": 3,
#                 "question": f"What are key benefits of understanding {topic}?",
#                 "options": [
#                     {"id": "A", "text": "Practical applications and problem-solving"},
#                     {"id": "B", "text": "Memorizing facts"},
#                     {"id": "C", "text": "Theoretical knowledge only"},
#                     {"id": "D", "text": "Entertainment value"}
#                 ],
#                 "correct_answer": "A",
#                 "explanation": f"Understanding {topic} enables practical applications."
#             },
#             {
#                 "id": 4,
#                 "question": f"What is a common challenge when studying {topic}?",
#                 "options": [
#                     {"id": "A", "text": "Applying theoretical concepts to real situations"},
#                     {"id": "B", "text": "Finding relevant historical data"},
#                     {"id": "C", "text": "Memorizing technical terms"},
#                     {"id": "D", "text": "Creating entertaining content"}
#                 ],
#                 "correct_answer": "A",
#                 "explanation": f"The main challenge is often connecting theory with practice."
#             },
#             {
#                 "id": 5,
#                 "question": f"How is knowledge of {topic} typically validated?",
#                 "options": [
#                     {"id": "A", "text": "Through practical application and results"},
#                     {"id": "B", "text": "By memorizing definitions"},
#                     {"id": "C", "text": "Through theoretical debates"},
#                     {"id": "D", "text": "By popularity contests"}
#                 ],
#                 "correct_answer": "A",
#                 "explanation": f"Knowledge is validated through real-world application."
#             }
#         ],
#         "quiz_id": f"offline_quiz_{abs(hash(topic)) % 1000}",
#         "note": "📱 Offline Mode - Add OpenAI credits for AI-powered quizzes",
#         "source": "offline_generator",
#         "created_at": time.strftime("%Y-%m-%d %H:%M:%S"),
#         "model_issue": f"gpt-5-nano requires temperature=1.0 (default) only"
#     }
    
#     return json.dumps(quiz_data, indent=2)

# def generate_offline_flashcards(topic: str) -> str:
#     """Generate flashcards with topic-specific content"""
#     return f"""# 📚 Flashcards: {topic}

# ## Question 1
# **Q:** What is {topic} primarily concerned with?
# **A:** {topic} focuses on understanding key concepts, principles, and their practical applications in real-world scenarios.

# ## Question 2
# **Q:** What are the main principles or foundations of {topic}?
# **A:** The main principles include theoretical foundations, methodological approaches, and core concepts that form the basis of understanding.

# ## Question 3
# **Q:** How is {topic} typically applied in practice?
# **A:** It's applied through problem-solving, implementation in real-world scenarios, and adaptation to specific use cases or situations.

# ## Question 4
# **Q:** What are common challenges when working with {topic}?
# **A:** Challenges may include complexity of concepts, implementation difficulties, integration with existing systems, and staying current with developments.

# ## Question 5
# **Q:** What future developments or trends are expected in {topic}?
# **A:** Expected developments include technological advancements, new methodologies, expanded applications, and increased integration with related fields.

# ## Question 6
# **Q:** Why is understanding {topic} important today?
# **A:** It's important for problem-solving, innovation, career development, and adapting to changing technological or professional landscapes.

# ## Question 7
# **Q:** What skills are needed to master {topic}?
# **A:** Required skills include analytical thinking, problem-solving, conceptual understanding, and the ability to apply knowledge practically.

# ---

# *Note: These flashcards were generated in offline mode. Enable OpenAI API for personalized, content-specific flashcards.*"""

# def generate_offline_quiz_text(topic: str) -> str:
#     """Generate text-based quiz (non-JSON)"""
#     return f"""QUIZ: UNDERSTANDING {topic.upper()}

# Instructions: Select the best answer for each question.

# 1. What is the main purpose of studying {topic}?
#    A) To memorize facts and figures
#    B) To understand concepts and apply them
#    C) To pass examinations only
#    D) To entertain others
   
#    Correct Answer: B
#    Explanation: The primary purpose is understanding and application.

# 2. Which method is most effective for learning {topic}?
#    A) Passive reading only
#    B) Active practice and application
#    C) Memorization without context
#    D) Ignoring practical examples
   
#    Correct Answer: B
#    Explanation: Active learning with practice yields best results.

# 3. What distinguishes expert knowledge of {topic}?
#    A) Ability to recall definitions
#    B) Capacity to solve complex problems
#    C) Memorization of historical facts
#    D) Knowledge of technical terms only
   
#    Correct Answer: B
#    Explanation: Expertise is demonstrated through problem-solving.

# 4. How should {topic} concepts be approached?
#    A) As isolated facts
#    B) As interconnected ideas
#    C) As unrelated information
#    D) As theoretical abstractions only
   
#    Correct Answer: B
#    Explanation: Concepts are best understood as interconnected.

# 5. What role does practice play in mastering {topic}?
#    A) Minor role only
#    B) Essential for skill development
#    C) Unnecessary for understanding
#    D) Only important for exams
   
#    Correct Answer: B
#    Explanation: Practice is essential for mastery.

# --- END OF QUIZ ---

# Score: Calculate 20 points per correct answer."""

# def generate_offline_summary(topic: str) -> str:
#     """Generate a summary about the topic"""
#     return f"""# 📋 Summary: {topic}

# ## Overview
# {topic} represents a field or subject area focused on understanding specific concepts, principles, and applications. It encompasses both theoretical foundations and practical implementations.

# ## Key Concepts
# 1. **Core Principles**: Fundamental ideas that form the basis of understanding
# 2. **Methodologies**: Systematic approaches used in application
# 3. **Applications**: Real-world uses and implementations
# 4. **Challenges**: Common difficulties and how to address them

# ## Importance
# Understanding {topic} is valuable for:
# - Problem-solving in relevant contexts
# - Professional development and career growth
# - Innovation and improvement in the field
# - Making informed decisions based on principles

# ## Learning Approach
# Effective learning involves:
# - Building conceptual understanding
# - Practicing application
# - Connecting theory to practice
# - Continuous review and improvement

# ## Future Outlook
# The field continues to evolve with:
# - Technological advancements
# - New research and discoveries
# - Changing application contexts
# - Integration with related areas

# *This summary was generated in offline mode. For detailed, document-specific summaries, enable OpenAI API integration.*"""

# def generate_offline_notes(topic: str) -> str:
#     """Generate study notes about the topic"""
#     return f"""# 📝 Study Notes: {topic}

# ## 1. Introduction to {topic}
# - **Definition**: {topic} involves the study and application of specific concepts
# - **Scope**: Covers theoretical foundations to practical implementations
# - **Relevance**: Important for understanding and solving related problems

# ## 2. Core Concepts
# ### 2.1 Foundational Principles
# - Basic principles that everything else builds upon
# - Fundamental laws or rules governing the subject
# - Core assumptions and premises

# ### 2.2 Key Terminology
# - Important terms and their meanings
# - Technical vocabulary specific to the field
# - Commonly used abbreviations or acronyms

# ### 2.3 Methodological Approaches
# - Systematic methods used in the field
# - Problem-solving techniques
# - Analytical frameworks

# ## 3. Applications
# ### 3.1 Practical Uses
# - Real-world applications
# - Industry-specific implementations
# - Problem-solving scenarios

# ### 3.2 Case Examples
# - Typical scenarios where knowledge is applied
# - Success stories or examples
# - Common use cases

# ## 4. Study Strategies
# ### 4.1 Effective Learning
# - Active engagement with material
# - Practice through exercises
# - Connecting concepts to examples

# ### 4.2 Common Pitfalls
# - Areas where learners often struggle
# - Misconceptions to avoid
# - Common mistakes

# ## 5. Resources for Further Study
# ### 5.1 Recommended Materials
# - Key texts or references
# - Online resources
# - Practice materials

# ### 5.2 Practice Exercises
# - Types of practice problems
# - Where to find additional exercises
# - How to create your own practice

# ---

# *Notes generated in offline mode. Enable OpenAI for personalized, content-specific notes.*"""

# def generate_general_response(topic: str) -> str:
#     """Generate a general response when type isn't specified"""
#     return f"""# Response Regarding: {topic}

# Based on your query about "{topic}", here's what I can provide in offline mode:

# ## Overview
# {topic} encompasses various aspects that can be explored through different learning tools. To get the most relevant information, please specify what type of content you need:

# ## Available Content Types:
# 1. **Quiz** - Test your knowledge with multiple-choice questions
# 2. **Flashcards** - Quick Q&A for review and memorization
# 3. **Summary** - Concise overview of key points
# 4. **Study Notes** - Detailed notes for comprehensive learning

# ## Current Mode: 📴 Offline
# The content above is generated from a template. For document-specific, AI-powered content:

# 🔌 **Enable OpenAI API:**
# 1. Add your OpenAI API key in the settings
# 2. Ensure you have sufficient credits
# 3. The system will then generate personalized content based on your actual documents

# ## Sample Question About {topic}:
# **Q:** What would you like to know about {topic} specifically?
# **A:** In online mode, I could analyze your document and provide specific insights, key points, and personalized learning materials.

# ---

# *Tip: Be specific about what you need (quiz, flashcards, summary, notes) for the most relevant offline content.*"""

# def validate_quiz_json(quiz_json: str) -> bool:
#     """Validate that generated JSON has correct structure"""
#     try:
#         data = json.loads(quiz_json)
#         required_fields = ['title', 'questions']
        
#         for field in required_fields:
#             if field not in data:
#                 print(f"❌ Missing required field: {field}")
#                 return False
        
#         if not isinstance(data['questions'], list):
#             print("❌ Questions must be a list")
#             return False
        
#         if len(data['questions']) == 0:
#             print("❌ No questions in quiz")
#             return False
        
#         # Validate each question
#         for i, question in enumerate(data['questions']):
#             if 'question' not in question:
#                 print(f"❌ Question {i} missing 'question' field")
#                 return False
#             if 'options' not in question:
#                 print(f"❌ Question {i} missing 'options' field")
#                 return False
#             if 'correct_answer' not in question:
#                 print(f"❌ Question {i} missing 'correct_answer' field")
#                 return False
        
#         print("✅ Quiz JSON validation passed")
#         return True
        
#     except json.JSONDecodeError as e:
#         print(f"❌ Invalid JSON: {e}")
#         return False
#     except Exception as e:
#         print(f"❌ Validation error: {e}")
#         return False

# def format_for_frontend(quiz_json: str) -> dict:
#     """Format quiz data for frontend consumption"""
#     try:
#         data = json.loads(quiz_json)
        
#         # Ensure all questions have IDs
#         for i, question in enumerate(data['questions']):
#             if 'id' not in question:
#                 question['id'] = i + 1
        
#         return data
#     except:
#         # Return default if parsing fails
#         return {
#             "title": "Error Loading Quiz",
#             "difficulty": "medium",
#             "questions": [],
#             "error": "Failed to parse quiz data"
#         }

# def get_available_features():
#     """Return list of available features and their status"""
#     api_available = bool(OPENAI_API_KEY)
#     model_name = OPENAI_MODEL if api_available else "offline"
#     is_gpt5_nano = 'gpt-5-nano' in model_name.lower()
    
#     result = {
#         "openai_api": api_available,
#         "model": model_name,
#         "offline_mode": True,
#         "features": [
#             "quiz_generation",
#             "flashcard_creation", 
#             "summary_generation",
#             "notes_creation"
#         ],
#         "status": "online" if api_available else "offline",
#     }
    
#     if is_gpt5_nano:
#         result["restrictions"] = {
#             "temperature": "Fixed at 1.0 (no adjustment)",
#             "tokens_param": "max_completion_tokens (not max_tokens)",
#             "rate_limit": "Very low free tier (3 RPM)"
#         }
#         result["suggestion"] = "Switch to gpt-3.5-turbo for more flexibility"
    
#     return result

# def test_openai_connection():
#     """Test if OpenAI API is working with current model"""
#     print("\n🧪 Testing OpenAI Connection...")
#     print("=" * 40)
    
#     client = get_openai_client()
#     if not client:
#         print("❌ No API key configured")
#         return {"status": "offline", "reason": "no_api_key"}
    
#     try:
#         # Prepare parameters based on model
#         is_gpt5_nano = 'gpt-5-nano' in OPENAI_MODEL.lower()
#         is_gpt5_model = 'gpt-5' in OPENAI_MODEL.lower()
        
#         params = {
#             "model": OPENAI_MODEL,
#             "messages": [{"role": "user", "content": "Say 'test successful'"}]
#         }
        
#         if is_gpt5_nano:
#             # gpt-5-nano specific
#             params["max_completion_tokens"] = 10
#             # No temperature parameter!
#         elif is_gpt5_model:
#             params["max_completion_tokens"] = 10
#             params["temperature"] = 1.0  # Use 1.0 for test
#         else:
#             params["max_tokens"] = 10
#             params["temperature"] = 0.7
        
#         print(f"Testing with params: {params}")
#         response = client.chat.completions.create(**params)
        
#         result = response.choices[0].message.content
#         print(f"✅ API Connection Successful!")
#         print(f"   Model: {OPENAI_MODEL}")
#         print(f"   Response: {result}")
#         return {"status": "online", "model": OPENAI_MODEL}
        
#     except Exception as e:
#         error_msg = str(e)
#         print(f"❌ API Connection Failed: {error_msg}")
        
#         error_info = extract_error_info(error_msg)
#         return {
#             "status": "error", 
#             "error": error_info.get("message", error_msg),
#             "type": error_info.get("type", "unknown"),
#             "suggestion": error_info.get("suggestion", "Check API configuration")
#         }

# def get_model_info():
#     """Get information about the current model and its capabilities"""
#     is_gpt5_nano = 'gpt-5-nano' in OPENAI_MODEL.lower()
#     is_gpt5_model = 'gpt-5' in OPENAI_MODEL.lower()
    
#     info = {
#         "model": OPENAI_MODEL,
#         "has_api_key": bool(OPENAI_API_KEY),
#         "is_gpt5_nano": is_gpt5_nano,
#         "is_gpt5_model": is_gpt5_model,
#         "recommended_model": "gpt-3.5-turbo" if is_gpt5_nano else OPENAI_MODEL
#     }
    
#     if is_gpt5_nano:
#         info["restrictions"] = [
#             "temperature fixed at 1.0 (cannot be adjusted)",
#             "uses max_completion_tokens instead of max_tokens",
#             "very low free tier rate limits",
#             "may require payment method for increased limits"
#         ]
    
#     return info

# ---------------------------------------------------------------------------------------------------------------------
# app/services/openai_service.py - FIXED VERSION
# app/services/openai_service.py - COMPLETE UPDATED VERSION WITH FIXES
# from openai import OpenAI
# from app.config import OPENAI_API_KEY, OPENAI_MODEL
# import time
# import json
# import re
# from typing import Optional, Dict, Any, List

# def get_openai_client():
#     """Initialize OpenAI client with API key"""
#     print(f"🔑 Checking API key: {'Present' if OPENAI_API_KEY else 'Missing'}")
#     print(f"🎯 Using model: {OPENAI_MODEL}")
    
#     if not OPENAI_API_KEY:
#         print("⚠️ No API key - using offline mode")
#         return None
    
#     print("✅ API key found, initializing OpenAI client")
#     return OpenAI(api_key=OPENAI_API_KEY)

# def generate_response(prompt: str, response_format: str = "text", max_retries: int = 1) -> str:
#     """Generate response from OpenAI with retry logic"""
#     print(f"🔧 Model: {OPENAI_MODEL}")
#     print(f"📏 Prompt: {len(prompt)} chars")
#     print(f"📝 Response format: {response_format}")
    
#     client = get_openai_client()
#     if not client:
#         print("📴 No API key - using offline mode")
#         return get_offline_response(prompt)
    
#     for attempt in range(max_retries):
#         try:
#             print(f"🔄 Attempt {attempt + 1}/{max_retries}...")
            
#             # Prepare parameters
#             params = {
#                 "model": OPENAI_MODEL,
#                 "messages": [{"role": "user", "content": prompt}],
#                 "max_tokens": 2000,
#                 "temperature": 0.7,
#             }
            
#             # Add response format for JSON
#             if response_format == "json":
#                 params["response_format"] = {"type": "json_object"}
            
#             response = client.chat.completions.create(**params)
            
#             result = response.choices[0].message.content
            
#             if not result:
#                 print("⚠️ Empty response - using offline mode")
#                 return get_offline_response(prompt)
            
#             print(f"✅ OpenAI Success: {len(result)} chars")
            
#             # Debug preview
#             if len(result) > 300:
#                 print(f"📄 Response preview: {result[:300]}...")
            
#             return result
            
#         except Exception as e:
#             error_msg = str(e)
#             print(f"❌ Attempt {attempt + 1} failed: {error_msg}")
            
#             if attempt < max_retries - 1:
#                 wait_time = 2 * (attempt + 1)
#                 print(f"⏳ Waiting {wait_time}s before retry...")
#                 time.sleep(wait_time)
#             else:
#                 print("⚠️ All API attempts failed, falling back to offline mode")
#                 return get_offline_response(prompt)

# def get_offline_response(prompt):
#     """Generate proper quiz/flashcards data for offline mode"""
#     print("🎯 Generating offline content")
    
#     # Extract topic from prompt
#     topic = extract_topic_from_prompt(prompt)
    
#     # Check what type of content is needed
#     if "flashcard" in prompt.lower():
#         return generate_offline_flashcards(topic)
#     elif "quiz" in prompt.lower() and "json" in prompt.lower():
#         return generate_offline_quiz_json(topic)
#     elif "quiz" in prompt.lower():
#         return generate_offline_quiz_text(topic)
#     elif "summary" in prompt.lower():
#         return generate_offline_summary(topic)
#     elif "note" in prompt.lower():
#         return generate_offline_notes(topic)
#     else:
#         return generate_general_response(topic)

# def extract_topic_from_prompt(prompt: str) -> str:
#     """Extract topic from various prompt formats"""
#     prompt_lower = prompt.lower()
    
#     # Try to extract topic from explicit markers
#     if "topic:" in prompt_lower:
#         for line in prompt.split('\n'):
#             if "topic:" in line.lower():
#                 topic = line.split(':', 1)[1].strip()
#                 return topic if topic else "the document"
    
#     # Try to extract from document content markers
#     if "document:" in prompt_lower:
#         for line in prompt.split('\n'):
#             if "document:" in line.lower():
#                 topic = line.split(':', 1)[1].strip()
#                 return topic if topic else "the document"
    
#     # Extract from common patterns
#     keywords = ["generate quiz about", "create flashcards for", "summarize", "explain"]
#     for keyword in keywords:
#         if keyword in prompt_lower:
#             # Try to get text after keyword
#             parts = prompt_lower.split(keyword, 1)
#             if len(parts) > 1:
#                 topic = parts[1].strip()
#                 if len(topic) > 0 and len(topic) < 50:
#                     return topic
    
#     # Default fallback
#     return "the document"

# def generate_quiz_from_document(document_content: str, topic: str = None, num_questions: int = 5) -> Dict[str, Any]:
#     """Generate a quiz from document content with proper JSON handling"""
#     print(f"🎯 Generating quiz with {num_questions} questions...")
    
#     # FIXED: More explicit prompt that matches validation
#     prompt = f"""Generate a multiple-choice quiz based on this content:

# CONTENT:
# {document_content[:1500]}

# Create {num_questions} multiple-choice questions. Return ONLY a JSON object (no markdown, no extra text) with this EXACT structure:

# {{
#   "title": "Quiz about the topic",
#   "difficulty": "medium",
#   "questions": [
#     {{
#       "id": 1,
#       "question": "Question text here?",
#       "options": [
#         {{"id": "A", "text": "First option"}},
#         {{"id": "B", "text": "Second option"}},
#         {{"id": "C", "text": "Third option"}},
#         {{"id": "D", "text": "Fourth option"}}
#       ],
#       "correct_answer": "A",
#       "explanation": "Why this is correct"
#     }}
#   ]
# }}

# CRITICAL: 
# - Use "questions" not "quiz" as the array key
# - Each option must have "id" and "text" fields
# - correct_answer must be A, B, C, or D
# - Return ONLY the JSON, nothing else"""

#     # Get AI response with JSON format
#     raw_response = generate_response(prompt, response_format="json")
    
#     print(f"📄 Raw response length: {len(raw_response)}")
#     print(f"📄 First 200 chars: {raw_response[:200]}")
    
#     # Parse and validate
#     quiz_data = parse_and_validate_quiz_json(raw_response)
    
#     if quiz_data:
#         print(f"✅ Quiz JSON parsed successfully with {len(quiz_data.get('questions', []))} questions!")
#         return quiz_data
#     else:
#         print("⚠️ Failed to parse quiz JSON, creating default quiz")
#         return create_default_quiz(topic, num_questions)

# def parse_and_validate_quiz_json(raw_response: str) -> Optional[Dict[str, Any]]:
#     """Parse and validate quiz JSON from AI response"""
#     print("🔄 Parsing quiz JSON...")
    
#     if not raw_response:
#         print("❌ Empty response")
#         return None
    
#     # Clean the response first
#     cleaned_response = clean_json_response(raw_response)
#     print(f"🧹 Cleaned response first 200 chars: {cleaned_response[:200]}")
    
#     # Try to parse JSON
#     try:
#         data = json.loads(cleaned_response)
#         print("✅ JSON parsed successfully")
#         print(f"📊 Keys in parsed data: {list(data.keys())}")
        
#     except json.JSONDecodeError as e:
#         print(f"❌ JSON parsing failed: {e}")
#         print(f"📝 Failed text: {cleaned_response[:500]}")
#         return None
    
#     # FIX: Handle both "quiz" and "questions" keys
#     if "quiz" in data and "questions" not in data:
#         print("🔄 Converting 'quiz' key to 'questions'")
#         data["questions"] = data.pop("quiz")
    
#     # Validate the structure
#     if not validate_quiz_structure(data):
#         print("⚠️ Invalid quiz structure, attempting to fix...")
#         data = fix_quiz_structure(data)
        
#         # Try validation again after fix
#         if not validate_quiz_structure(data):
#             print("❌ Could not fix quiz structure")
#             return None
    
#     return data

# def clean_json_response(response: str) -> str:
#     """Clean JSON response from AI - improved version"""
#     print(f"🧹 Cleaning response (length: {len(response)})")
    
#     # Remove markdown code blocks - all variations
#     response = re.sub(r'```json\s*', '', response, flags=re.IGNORECASE)
#     response = re.sub(r'```\s*', '', response)
    
#     # Remove any leading/trailing whitespace
#     response = response.strip()
    
#     # Find the actual JSON object
#     start = response.find('{')
#     end = response.rfind('}') + 1
    
#     if start != -1 and end > start:
#         response = response[start:end]
#         print(f"✂️ Extracted JSON from position {start} to {end}")
#     else:
#         print("⚠️ Could not find JSON boundaries")
    
#     # Additional cleanup
#     response = response.strip()
    
#     # Debug output
#     if len(response) < 200:
#         print(f"🔍 Cleaned result: {response}")
#     else:
#         print(f"🔍 Cleaned result preview: {response[:100]}...{response[-100:]}")
    
#     return response

# def extract_json_from_text(text: str) -> Optional[str]:
#     """Extract JSON from text using regex patterns"""
#     patterns = [
#         r'(\{.*\})',  # Any JSON object
#         r'(\[\{.*\}\])',  # Array of objects
#     ]
    
#     for pattern in patterns:
#         match = re.search(pattern, text, re.DOTALL)
#         if match:
#             return match.group(1)
    
#     return None

# def validate_quiz_structure(data: Dict[str, Any]) -> bool:
#     """Validate quiz data structure - improved with better logging"""
#     print("✅ Starting quiz validation...")
    
#     if not isinstance(data, dict):
#         print("❌ Data is not a dictionary")
#         return False
    
#     print(f"📊 Data keys: {list(data.keys())}")
    
#     # Check required fields
#     if 'questions' not in data:
#         print("❌ Missing 'questions' field")
#         return False
    
#     # Title is optional but good to have
#     if 'title' not in data:
#         print("⚠️ Missing 'title' field (will add default)")
#         data['title'] = "Generated Quiz"
    
#     # Check questions
#     if not isinstance(data['questions'], list):
#         print("❌ 'questions' is not a list")
#         return False
    
#     if len(data['questions']) == 0:
#         print("❌ No questions in array")
#         return False
    
#     print(f"📝 Validating {len(data['questions'])} questions...")
    
#     # Validate each question
#     for i, q in enumerate(data['questions']):
#         print(f"  Checking question {i+1}...")
        
#         if not isinstance(q, dict):
#             print(f"  ❌ Question {i+1} is not a dict")
#             return False
        
#         # Check required fields
#         required = ['question', 'options', 'correct_answer']
#         for field in required:
#             if field not in q:
#                 print(f"  ❌ Question {i+1} missing '{field}'")
#                 return False
        
#         # Validate options
#         if not isinstance(q['options'], list):
#             print(f"  ❌ Question {i+1} options is not a list")
#             return False
            
#         if len(q['options']) != 4:
#             print(f"  ❌ Question {i+1} has {len(q['options'])} options (need 4)")
#             return False
        
#         # Validate each option
#         for j, opt in enumerate(q['options']):
#             if not isinstance(opt, dict):
#                 print(f"  ❌ Question {i+1}, option {j+1} is not a dict")
#                 return False
#             if 'id' not in opt or 'text' not in opt:
#                 print(f"  ❌ Question {i+1}, option {j+1} missing id or text")
#                 print(f"     Option data: {opt}")
#                 return False
        
#         # Validate correct_answer
#         valid_answers = ['A', 'B', 'C', 'D']
#         if q['correct_answer'] not in valid_answers:
#             print(f"  ❌ Question {i+1} has invalid correct_answer: {q['correct_answer']}")
#             return False
        
#         print(f"  ✅ Question {i+1} valid")
    
#     print("✅ All quiz validation passed!")
#     return True

# def fix_quiz_structure(data: Dict[str, Any]) -> Dict[str, Any]:
#     """Fix common quiz structure issues"""
#     if not isinstance(data, dict):
#         data = {}
    
#     # Ensure required fields
#     if 'title' not in data:
#         data['title'] = "Quiz"
    
#     if 'difficulty' not in data:
#         data['difficulty'] = "medium"
    
#     # Ensure questions is a list
#     if 'questions' not in data or not isinstance(data['questions'], list):
#         data['questions'] = []
    
#     # Fix each question
#     for i, q in enumerate(data['questions']):
#         if not isinstance(q, dict):
#             data['questions'][i] = {}
#             q = data['questions'][i]
        
#         # Ensure question has id
#         if 'id' not in q:
#             q['id'] = i + 1
        
#         # Ensure question has text
#         if 'question' not in q:
#             q['question'] = f"Question {i+1}"
        
#         # Ensure options is a list
#         if 'options' not in q or not isinstance(q['options'], list):
#             q['options'] = []
        
#         # Ensure exactly 4 options
#         while len(q['options']) < 4:
#             opt_id = chr(65 + len(q['options']))  # A, B, C, D
#             q['options'].append({
#                 "id": opt_id,
#                 "text": f"Option {opt_id}"
#             })
        
#         # Truncate if more than 4 options
#         if len(q['options']) > 4:
#             q['options'] = q['options'][:4]
        
#         # Ensure correct_answer exists
#         if 'correct_answer' not in q:
#             q['correct_answer'] = q['options'][0]['id'] if q['options'] else 'A'
        
#         # Ensure explanation exists
#         if 'explanation' not in q:
#             q['explanation'] = "No explanation provided"
    
#     return data

# def create_default_quiz(topic: str = None, num_questions: int = 5) -> Dict[str, Any]:
#     """Create a default quiz"""
#     print(f"🔄 Creating default quiz: {topic}")
    
#     questions = []
#     for i in range(num_questions):
#         questions.append({
#             "id": i + 1,
#             "question": f"Question {i+1} about {topic or 'the document'}?",
#             "options": [
#                 {"id": "A", "text": "Correct answer"},
#                 {"id": "B", "text": "Incorrect option"},
#                 {"id": "C", "text": "Another incorrect option"},
#                 {"id": "D", "text": "Also incorrect"}
#             ],
#             "correct_answer": "A",
#             "explanation": f"This is the correct answer for question {i+1}."
#         })
    
#     return {
#         "title": f"Quiz: {topic or 'General Knowledge'}",
#         "difficulty": "medium",
#         "questions": questions,
#         "note": "Default quiz generated",
#         "source": "system"
#     }

# def generate_offline_quiz_json(topic: str) -> str:
#     """Generate offline quiz JSON"""
#     quiz_data = create_default_quiz(topic, 5)
#     return json.dumps(quiz_data, indent=2)

# def generate_flashcards_from_document(document_content: str, topic: str = None, num_cards: int = 5) -> Dict[str, Any]:
#     """Generate flashcards from document content"""
#     print(f"🎯 Generating {num_cards} flashcards...")
    
#     prompt = f"""Create {num_cards} flashcards in JSON format based on this content:

# CONTENT:
# {document_content[:1500]}

# INSTRUCTIONS:
# - Create {num_cards} question-answer pairs
# - Focus on key concepts and definitions
# - Return ONLY valid JSON with this structure:
# {{
#   "title": "Flashcards Title",
#   "cards": [
#     {{
#       "id": 1,
#       "question": "Question text?",
#       "answer": "Answer text"
#     }}
#   ]
# }}"""

#     raw_response = generate_response(prompt, response_format="json")
    
#     try:
#         data = json.loads(clean_json_response(raw_response))
#         return data
#     except:
#         # Create default flashcards
#         cards = []
#         for i in range(num_cards):
#             cards.append({
#                 "id": i + 1,
#                 "question": f"What is key concept {i+1} about {topic or 'the topic'}?",
#                 "answer": f"Answer for concept {i+1}."
#             })
        
#         return {
#             "title": f"Flashcards: {topic or 'Study Material'}",
#             "cards": cards
#         }

# def generate_offline_flashcards(topic: str) -> str:
#     """Generate flashcards"""
#     return f"""# 📚 Flashcards: {topic}

# ## Question 1
# **Q:** What is {topic} primarily concerned with?
# **A:** {topic} focuses on understanding key concepts, principles, and their practical applications in real-world scenarios.

# ## Question 2
# **Q:** What are the main principles or foundations of {topic}?
# **A:** The main principles include theoretical foundations, methodological approaches, and core concepts that form the basis of understanding.

# ## Question 3
# **Q:** How is {topic} typically applied in practice?
# **A:** It's applied through problem-solving, implementation in real-world scenarios, and adaptation to specific use cases or situations.

# ## Question 4
# **Q:** What are common challenges when working with {topic}?
# **A:** Challenges may include complexity of concepts, implementation difficulties, integration with existing systems, and staying current with developments.

# ## Question 5
# **Q:** What future developments or trends are expected in {topic}?
# **A:** Expected developments include technological advancements, new methodologies, expanded applications, and increased integration with related fields.

# ---

# *Note: These flashcards were generated in offline mode. Enable OpenAI API for personalized, content-specific flashcards.*"""

# def generate_offline_quiz_text(topic: str) -> str:
#     """Generate text-based quiz (non-JSON)"""
#     return f"""QUIZ: UNDERSTANDING {topic.upper()}

# Instructions: Select the best answer for each question.

# 1. What is the main purpose of studying {topic}?
#    A) To memorize facts and figures
#    B) To understand concepts and apply them
#    C) To pass examinations only
#    D) To entertain others
   
#    Correct Answer: B
#    Explanation: The primary purpose is understanding and application.

# 2. Which method is most effective for learning {topic}?
#    A) Passive reading only
#    B) Active practice and application
#    C) Memorization without context
#    D) Ignoring practical examples
   
#    Correct Answer: B
#    Explanation: Active learning with practice yields best results.

# 3. What distinguishes expert knowledge of {topic}?
#    A) Ability to recall definitions
#    B) Capacity to solve complex problems
#    C) Memorization of historical facts
#    D) Knowledge of technical terms only
   
#    Correct Answer: B
#    Explanation: Expertise is demonstrated through problem-solving.

# 4. How should {topic} concepts be approached?
#    A) As isolated facts
#    B) As interconnected ideas
#    C) As unrelated information
#    D) As theoretical abstractions only
   
#    Correct Answer: B
#    Explanation: Concepts are best understood as interconnected.

# 5. What role does practice play in mastering {topic}?
#    A) Minor role only
#    B) Essential for skill development
#    C) Unnecessary for understanding
#    D) Only important for exams
   
#    Correct Answer: B
#    Explanation: Practice is essential for mastery.

# --- END OF QUIZ ---

# Score: Calculate 20 points per correct answer."""

# def generate_offline_summary(topic: str) -> str:
#     """Generate a summary about the topic"""
#     return f"""# 📋 Summary: {topic}

# ## Overview
# {topic} represents a field or subject area focused on understanding specific concepts, principles, and applications. It encompasses both theoretical foundations and practical implementations.

# ## Key Concepts
# 1. **Core Principles**: Fundamental ideas that form the basis of understanding
# 2. **Methodologies**: Systematic approaches used in application
# 3. **Applications**: Real-world uses and implementations
# 4. **Challenges**: Common difficulties and how to address them

# ## Importance
# Understanding {topic} is valuable for:
# - Problem-solving in relevant contexts
# - Professional development and career growth
# - Innovation and improvement in the field
# - Making informed decisions based on principles

# ## Learning Approach
# Effective learning involves:
# - Building conceptual understanding
# - Practicing application
# - Connecting theory to practice
# - Continuous review and improvement

# ## Future Outlook
# The field continues to evolve with:
# - Technological advancements
# - New research and discoveries
# - Changing application contexts
# - Integration with related areas

# *This summary was generated in offline mode. For detailed, document-specific summaries, enable OpenAI API integration.*"""

# def generate_offline_notes(topic: str) -> str:
#     """Generate study notes about the topic"""
#     return f"""# 📝 Study Notes: {topic}

# ## 1. Introduction to {topic}
# - **Definition**: {topic} involves the study and application of specific concepts
# - **Scope**: Covers theoretical foundations to practical implementations
# - **Relevance**: Important for understanding and solving related problems

# ## 2. Core Concepts
# ### 2.1 Foundational Principles
# - Basic principles that everything else builds upon
# - Fundamental laws or rules governing the subject
# - Core assumptions and premises

# ### 2.2 Key Terminology
# - Important terms and their meanings
# - Technical vocabulary specific to the field
# - Commonly used abbreviations or acronyms

# ### 2.3 Methodological Approaches
# - Systematic methods used in the field
# - Problem-solving techniques
# - Analytical frameworks

# ## 3. Applications
# ### 3.1 Practical Uses
# - Real-world applications
# - Industry-specific implementations
# - Problem-solving scenarios

# ### 3.2 Case Examples
# - Typical scenarios where knowledge is applied
# - Success stories or examples
# - Common use cases

# ## 4. Study Strategies
# ### 4.1 Effective Learning
# - Active engagement with material
# - Practice through exercises
# - Connecting concepts to examples

# ### 4.2 Common Pitfalls
# - Areas where learners often struggle
# - Misconceptions to avoid
# - Common mistakes

# ## 5. Resources for Further Study
# ### 5.1 Recommended Materials
# - Key texts or references
# - Online resources
# - Practice materials

# ### 5.2 Practice Exercises
# - Types of practice problems
# - Where to find additional exercises
# - How to create your own practice

# ---

# *Notes generated in offline mode. Enable OpenAI for personalized, content-specific notes.*"""

# def generate_general_response(topic: str) -> str:
#     """Generate a general response when type isn't specified"""
#     return f"""# Response Regarding: {topic}

# Based on your query about "{topic}", here's what I can provide in offline mode:

# ## Overview
# {topic} encompasses various aspects that can be explored through different learning tools. To get the most relevant information, please specify what type of content you need:

# ## Available Content Types:
# 1. **Quiz** - Test your knowledge with multiple-choice questions
# 2. **Flashcards** - Quick Q&A for review and memorization
# 3. **Summary** - Concise overview of key points
# 4. **Study Notes** - Detailed notes for comprehensive learning

# ## Current Mode: 📴 Offline
# The content above is generated from a template. For document-specific, AI-powered content:

# 🔌 **Enable OpenAI API:**
# 1. Add your OpenAI API key in the settings
# 2. Ensure you have sufficient credits
# 3. The system will then generate personalized content based on your actual documents

# ## Sample Question About {topic}:
# **Q:** What would you like to know about {topic} specifically?
# **A:** In online mode, I could analyze your document and provide specific insights, key points, and personalized learning materials.

# ---

# *Tip: Be specific about what you need (quiz, flashcards, summary, notes) for the most relevant offline content.*"""

# def validate_quiz_json(quiz_json: str) -> bool:
#     """Validate that generated JSON has correct structure"""
#     try:
#         data = json.loads(quiz_json)
#         required_fields = ['title', 'questions']
        
#         for field in required_fields:
#             if field not in data:
#                 print(f"❌ Missing required field: {field}")
#                 return False
        
#         if not isinstance(data['questions'], list):
#             print("❌ Questions must be a list")
#             return False
        
#         if len(data['questions']) == 0:
#             print("❌ No questions in quiz")
#             return False
        
#         # Validate each question
#         for i, question in enumerate(data['questions']):
#             if 'question' not in question:
#                 print(f"❌ Question {i} missing 'question' field")
#                 return False
#             if 'options' not in question:
#                 print(f"❌ Question {i} missing 'options' field")
#                 return False
#             if 'correct_answer' not in question:
#                 print(f"❌ Question {i} missing 'correct_answer' field")
#                 return False
        
#         print("✅ Quiz JSON validation passed")
#         return True
        
#     except json.JSONDecodeError as e:
#         print(f"❌ Invalid JSON: {e}")
#         return False
#     except Exception as e:
#         print(f"❌ Validation error: {e}")
#         return False

# def format_for_frontend(quiz_json: str) -> dict:
#     """Format quiz data for frontend consumption"""
#     try:
#         data = json.loads(quiz_json)
        
#         # Ensure all questions have IDs
#         for i, question in enumerate(data['questions']):
#             if 'id' not in question:
#                 question['id'] = i + 1
        
#         return data
#     except:
#         # Return default if parsing fails
#         return {
#             "title": "Error Loading Quiz",
#             "difficulty": "medium",
#             "questions": [],
#             "error": "Failed to parse quiz data"
#         }

# def get_available_features():
#     """Return list of available features and their status"""
#     api_available = bool(OPENAI_API_KEY)
#     model_name = OPENAI_MODEL if api_available else "offline"
    
#     return {
#         "openai_api": api_available,
#         "model": model_name,
#         "offline_mode": True,
#         "features": [
#             "quiz_generation",
#             "flashcard_creation", 
#             "summary_generation",
#             "notes_creation"
#         ],
#         "status": "online" if api_available else "offline",
#         "rate_limit_info": "Add payment method to increase limits" if 'gpt-5' in model_name else "Standard limits apply"
#     }

# def test_openai_connection():
#     """Test if OpenAI API is working with current model"""
#     print("\n🧪 Testing OpenAI Connection...")
#     print("=" * 40)
    
#     client = get_openai_client()
#     if not client:
#         print("❌ No API key configured")
#         return {"status": "offline", "reason": "no_api_key"}
    
#     try:
#         # Prepare parameters based on model
#         params = {
#             "model": OPENAI_MODEL,
#             "messages": [{"role": "user", "content": "Say 'test successful'"}],
#             "max_tokens": 10,
#             "temperature": 0.7,
#         }
        
#         response = client.chat.completions.create(**params)
        
#         result = response.choices[0].message.content
#         print(f"✅ API Connection Successful!")
#         print(f"   Model: {OPENAI_MODEL}")
#         print(f"   Response: {result}")
#         return {"status": "online", "model": OPENAI_MODEL}
        
#     except Exception as e:
#         error_msg = str(e)
#         print(f"❌ API Connection Failed: {error_msg}")
        
#         return {
#             "status": "error", 
#             "error": error_msg,
#             "suggestion": "Check API configuration"
#         }

# def test_quiz_generation():
#     """Test quiz generation"""
#     print("\n🧪 Testing Quiz Generation")
#     print("=" * 50)
    
#     sample_content = """
#     Machine learning is a subset of artificial intelligence that enables systems to learn and improve from experience without being explicitly programmed. It focuses on developing computer programs that can access data and use it to learn for themselves.
    
#     There are three main types of machine learning: supervised learning, unsupervised learning, and reinforcement learning. Supervised learning uses labeled data, unsupervised learning finds patterns in unlabeled data, and reinforcement learning learns through trial and error.
#     """
    
#     quiz = generate_quiz_from_document(sample_content, "Machine Learning", 3)
    
#     print(f"\n📊 Generated Quiz:")
#     print(f"  Title: {quiz.get('title')}")
#     print(f"  Difficulty: {quiz.get('difficulty')}")
#     print(f"  Questions: {len(quiz.get('questions', []))}")
    
#     for q in quiz.get('questions', []):
#         print(f"  Q{q['id']}: {q['question'][:50]}...")
#         print(f"     Answer: {q['correct_answer']}")
    
#     return quiz

# def test_flashcards_generation():
#     """Test flashcards generation"""
#     print("\n🧪 Testing Flashcards Generation")
#     print("=" * 50)
    
#     sample_content = """
#     Artificial intelligence is the simulation of human intelligence processes by machines, especially computer systems. These processes include learning, reasoning, and self-correction.
#     """
    
#     flashcards = generate_flashcards_from_document(sample_content, "Artificial Intelligence", 3)
    
#     print(f"\n📊 Generated Flashcards:")
#     print(f"  Title: {flashcards.get('title')}")
#     print(f"  Cards: {len(flashcards.get('cards', []))}")
    
#     for card in flashcards.get('cards', []):
#         print(f"  Card {card['id']}: {card['question'][:50]}...")
    
#     return flashcards

# # Run tests if this file is executed directly
# if __name__ == "__main__":
#     print("🚀 OpenAI Service Tests")
#     print("=" * 60)
    
#     # Test 1: Connection
#     status = test_openai_connection()
#     print(f"\nStatus: {status}")
    
#     # Test 2: Quiz Generation
#     if status.get("status") == "online":
#         quiz = test_quiz_generation()
#         print(f"\nQuiz test completed")
        
#         # Test 3: Flashcards
#         flashcards = test_flashcards_generation()
#         print(f"\nFlashcards test completed")
#     else:
#         print("\n⚠️ Skipping quiz/flashcards tests due to API issue")


# -------------------------------------------------------------------------------------------------------------------------------------















# # app/services/openai_service.py - COMPLETE UPDATED VERSION WITH ALL FIXES
# from openai import OpenAI
# from app.config import OPENAI_API_KEY, OPENAI_MODEL
# import time
# import json
# import re
# from typing import Optional, Dict, Any, List, Union

# def get_openai_client():
#     """Initialize OpenAI client with API key"""
#     print(f"🔑 Checking API key: {'Present' if OPENAI_API_KEY else 'Missing'}")
#     print(f"🎯 Using model: {OPENAI_MODEL}")
    
#     if not OPENAI_API_KEY:
#         print("⚠️ No API key - using offline mode")
#         return None
    
#     print("✅ API key found, initializing OpenAI client")
#     return OpenAI(api_key=OPENAI_API_KEY)

# def generate_response(prompt: str, response_format: str = "text", max_retries: int = 3) -> str:
#     """Generate response from OpenAI with retry logic"""
#     print(f"🔧 Model: {OPENAI_MODEL}")
#     print(f"📏 Prompt: {len(prompt)} chars")
#     print(f"📝 Response format: {response_format}")
    
#     client = get_openai_client()
#     if not client:
#         print("📴 No API key - using offline mode")
#         return get_offline_response(prompt)
    
#     for attempt in range(max_retries):
#         try:
#             print(f"🔄 Attempt {attempt + 1}/{max_retries}...")
            
#             # Prepare parameters
#             params = {
#                 "model": OPENAI_MODEL,
#                 "messages": [{"role": "user", "content": prompt}],
#                 "max_tokens": 4000,
#                 "temperature": 0.7,
#             }
            
#             # Add response format for JSON
#             if response_format == "json":
#                 params["response_format"] = {"type": "json_object"}
            
#             response = client.chat.completions.create(**params)
            
#             result = response.choices[0].message.content
            
#             if not result:
#                 print("⚠️ Empty response - using offline mode")
#                 return get_offline_response(prompt)
            
#             print(f"✅ OpenAI Success: {len(result)} chars")
            
#             # Debug preview
#             if len(result) > 300:
#                 print(f"📄 Response preview: {result[:300]}...")
            
#             return result
            
#         except Exception as e:
#             error_msg = str(e)
#             print(f"❌ Attempt {attempt + 1} failed: {error_msg}")
            
#             if "rate limit" in error_msg.lower():
#                 wait_time = 10 * (attempt + 1)
#                 print(f"⏰ Rate limit hit, waiting {wait_time}s...")
#                 time.sleep(wait_time)
#             elif attempt < max_retries - 1:
#                 wait_time = 2 * (attempt + 1)
#                 print(f"⏳ Waiting {wait_time}s before retry...")
#                 time.sleep(wait_time)
#             else:
#                 print("⚠️ All API attempts failed, falling back to offline mode")
#                 return get_offline_response(prompt)

# def get_offline_response(prompt):
#     """Generate proper quiz/flashcards data for offline mode"""
#     print("🎯 Generating offline content")
    
#     # Extract topic from prompt
#     topic = extract_topic_from_prompt(prompt)
    
#     # Check what type of content is needed
#     if "flashcard" in prompt.lower():
#         return generate_offline_flashcards(topic)
#     elif "quiz" in prompt.lower() and "json" in prompt.lower():
#         return generate_offline_quiz_json(topic)
#     elif "quiz" in prompt.lower():
#         return generate_offline_quiz_text(topic)
#     elif "summary" in prompt.lower():
#         return generate_offline_summary(topic)
#     elif "note" in prompt.lower():
#         return generate_offline_notes(topic)
#     else:
#         return generate_general_response(topic)

# def extract_topic_from_prompt(prompt: str) -> str:
#     """Extract topic from various prompt formats"""
#     prompt_lower = prompt.lower()
    
#     # Try to extract topic from explicit markers
#     if "topic:" in prompt_lower:
#         for line in prompt.split('\n'):
#             if "topic:" in line.lower():
#                 topic = line.split(':', 1)[1].strip()
#                 return topic if topic else "the document"
    
#     # Try to extract from document content markers
#     if "document:" in prompt_lower:
#         for line in prompt.split('\n'):
#             if "document:" in line.lower():
#                 topic = line.split(':', 1)[1].strip()
#                 return topic if topic else "the document"
    
#     # Extract from common patterns
#     keywords = ["generate quiz about", "create flashcards for", "summarize", "explain", "quiz about"]
#     for keyword in keywords:
#         if keyword in prompt_lower:
#             # Try to get text after keyword
#             parts = prompt_lower.split(keyword, 1)
#             if len(parts) > 1:
#                 topic = parts[1].strip().split('\n')[0].strip(' "\'.,:;')
#                 if len(topic) > 0 and len(topic) < 50:
#                     return topic
    
#     # Look for content in quotes
#     matches = re.findall(r'["\']([^"\']+)["\']', prompt)
#     if matches:
#         for match in matches:
#             if len(match) > 10 and len(match) < 100:
#                 return match
    
#     # Default fallback
#     return "General Knowledge"

# def generate_quiz_from_document(document_content: str, topic: str = None, num_questions: int = 5) -> Dict[str, Any]:
#     """Generate a quiz from document content with proper JSON handling"""
#     print(f"🎯 Generating quiz with {num_questions} questions...")
    
#     # If topic not provided, try to extract from document
#     if not topic:
#         topic = extract_topic_from_content(document_content)
    
#     # FIXED: More explicit prompt that matches validation
#     prompt = f"""Generate a multiple-choice quiz based on this content:

# CONTENT:
# {document_content[:2000]}

# Create {num_questions} multiple-choice questions about {topic or "the content"}. 
# Return ONLY a JSON object (no markdown, no extra text) with this EXACT structure:

# {{
#   "title": "Quiz about {topic or "the topic"}",
#   "difficulty": "medium",
#   "questions": [
#     {{
#       "id": 1,
#       "question": "Question text here?",
#       "options": [
#         {{"id": "A", "text": "First option"}},
#         {{"id": "B", "text": "Second option"}},
#         {{"id": "C", "text": "Third option"}},
#         {{"id": "D", "text": "Fourth option"}}
#       ],
#       "correct_answer": "A",
#       "explanation": "Why this is correct"
#     }}
#   ]
# }}

# CRITICAL: 
# - Use "questions" not "quiz" as the array key
# - Each option must have "id" and "text" fields
# - correct_answer must be A, B, C, or D
# - Return ONLY the JSON, nothing else"""

#     # Get AI response with JSON format
#     raw_response = generate_response(prompt, response_format="json")
    
#     print(f"📄 Raw response length: {len(raw_response)}")
#     print(f"📄 First 200 chars: {raw_response[:200]}")
    
#     # Parse and validate
#     quiz_data = parse_and_validate_quiz_json(raw_response)
    
#     if quiz_data:
#         print(f"✅ Quiz JSON parsed successfully with {len(quiz_data.get('questions', []))} questions!")
#         return quiz_data
#     else:
#         print("⚠️ Failed to parse quiz JSON, creating default quiz")
#         return create_default_quiz(topic, num_questions)

# def extract_topic_from_content(content: str) -> str:
#     """Extract topic from document content"""
#     if not content:
#         return "General Knowledge"
    
#     # Look for common patterns
#     lines = content.split('\n')
#     for line in lines[:10]:  # Check first 10 lines
#         line = line.strip()
#         if len(line) > 20 and len(line) < 100:
#             # Check if line looks like a title
#             if not line.startswith(('#', '-', '*', '•', '1.', '2.', 'a.', 'b.')):
#                 words = line.split()
#                 if 3 <= len(words) <= 10:
#                     return line
    
#     # Fallback to first 50 characters
#     return content[:50].strip() + "..."

# def parse_and_validate_quiz_json(raw_response: str) -> Optional[Dict[str, Any]]:
#     """Parse and validate quiz JSON from AI response"""
#     print("🔄 Parsing quiz JSON...")
    
#     if not raw_response:
#         print("❌ Empty response")
#         return None
    
#     # Clean the response first
#     cleaned_response = clean_json_response(raw_response)
#     print(f"🧹 Cleaned response first 200 chars: {cleaned_response[:200]}")
    
#     # Try to parse JSON
#     try:
#         data = json.loads(cleaned_response)
#         print("✅ JSON parsed successfully")
#         print(f"📊 Keys in parsed data: {list(data.keys())}")
        
#     except json.JSONDecodeError as e:
#         print(f"❌ JSON parsing failed: {e}")
#         print(f"📝 Failed text: {cleaned_response[:500]}")
        
#         # Try to extract JSON from text
#         extracted_json = extract_json_from_text(cleaned_response)
#         if extracted_json:
#             print("🔄 Attempting to parse extracted JSON...")
#             try:
#                 data = json.loads(extracted_json)
#                 print("✅ Successfully parsed extracted JSON")
#             except:
#                 print("❌ Failed to parse extracted JSON")
#                 return None
#         else:
#             return None
    
#     # FIX: Handle both "quiz" and "questions" keys
#     if "quiz" in data and "questions" not in data:
#         print("🔄 Converting 'quiz' key to 'questions'")
#         data["questions"] = data.pop("quiz")
    
#     # If data is a list, wrap it in a dict
#     if isinstance(data, list):
#         print("🔄 Wrapping list in dictionary")
#         data = {
#             "title": "Generated Quiz",
#             "difficulty": "medium",
#             "questions": data
#         }
    
#     # Validate the structure
#     if not validate_quiz_structure(data):
#         print("⚠️ Invalid quiz structure, attempting to fix...")
#         data = fix_quiz_structure(data)
        
#         # Try validation again after fix
#         if not validate_quiz_structure(data):
#             print("❌ Could not fix quiz structure")
#             return None
    
#     return data

# def clean_json_response(response: str) -> str:
#     """Clean JSON response from AI - improved version"""
#     print(f"🧹 Cleaning response (length: {len(response)})")
    
#     # Remove markdown code blocks - all variations
#     response = re.sub(r'```json\s*', '', response, flags=re.IGNORECASE)
#     response = re.sub(r'```\s*', '', response)
    
#     # Remove any leading/trailing whitespace
#     response = response.strip()
    
#     # Find the actual JSON object
#     start = response.find('{')
#     end = response.rfind('}') + 1
    
#     if start != -1 and end > start:
#         response = response[start:end]
#         print(f"✂️ Extracted JSON from position {start} to {end}")
#     else:
#         # Try to find array
#         start = response.find('[')
#         end = response.rfind(']') + 1
#         if start != -1 and end > start:
#             response = response[start:end]
#             print(f"✂️ Extracted JSON array from position {start} to {end}")
#         else:
#             print("⚠️ Could not find JSON boundaries")
    
#     # Additional cleanup
#     response = response.strip()
    
#     # Debug output
#     if len(response) < 200:
#         print(f"🔍 Cleaned result: {response}")
#     else:
#         print(f"🔍 Cleaned result preview: {response[:100]}...{response[-100:]}")
    
#     return response

# def extract_json_from_text(text: str) -> Optional[str]:
#     """Extract JSON from text using regex patterns"""
#     patterns = [
#         r'(\{.*\})',  # Any JSON object
#         r'(\[\{.*\}\])',  # Array of objects
#     ]
    
#     for pattern in patterns:
#         match = re.search(pattern, text, re.DOTALL)
#         if match:
#             return match.group(1)
    
#     return None

# def validate_quiz_structure(data: Dict[str, Any]) -> bool:
#     """Validate quiz data structure - improved with better logging"""
#     print("✅ Starting quiz validation...")
    
#     if not isinstance(data, dict):
#         print("❌ Data is not a dictionary")
#         return False
    
#     print(f"📊 Data keys: {list(data.keys())}")
    
#     # Check required fields
#     if 'questions' not in data:
#         print("❌ Missing 'questions' field")
#         return False
    
#     # Title is optional but good to have
#     if 'title' not in data:
#         print("⚠️ Missing 'title' field (will add default)")
#         data['title'] = "Generated Quiz"
    
#     if 'difficulty' not in data:
#         print("⚠️ Missing 'difficulty' field (will add default)")
#         data['difficulty'] = "medium"
    
#     # Check questions
#     if not isinstance(data['questions'], list):
#         print("❌ 'questions' is not a list")
#         return False
    
#     if len(data['questions']) == 0:
#         print("❌ No questions in array")
#         return False
    
#     print(f"📝 Validating {len(data['questions'])} questions...")
    
#     # Validate each question
#     for i, q in enumerate(data['questions']):
#         print(f"  Checking question {i+1}...")
        
#         if not isinstance(q, dict):
#             print(f"  ❌ Question {i+1} is not a dict")
#             return False
        
#         # Check required fields
#         required = ['question', 'options', 'correct_answer']
#         for field in required:
#             if field not in q:
#                 print(f"  ❌ Question {i+1} missing '{field}'")
#                 return False
        
#         # Validate options
#         if not isinstance(q['options'], list):
#             print(f"  ❌ Question {i+1} options is not a list")
#             return False
            
#         if len(q['options']) != 4:
#             print(f"  ❌ Question {i+1} has {len(q['options'])} options (need 4)")
#             return False
        
#         # Validate each option
#         for j, opt in enumerate(q['options']):
#             if not isinstance(opt, dict):
#                 print(f"  ❌ Question {i+1}, option {j+1} is not a dict")
#                 return False
#             if 'id' not in opt or 'text' not in opt:
#                 print(f"  ❌ Question {i+1}, option {j+1} missing id or text")
#                 print(f"     Option data: {opt}")
#                 return False
        
#         # Validate correct_answer
#         valid_answers = ['A', 'B', 'C', 'D']
#         if q['correct_answer'] not in valid_answers:
#             print(f"  ❌ Question {i+1} has invalid correct_answer: {q['correct_answer']}")
#             return False
        
#         print(f"  ✅ Question {i+1} valid")
    
#     print("✅ All quiz validation passed!")
#     return True

# def fix_quiz_structure(data: Dict[str, Any]) -> Dict[str, Any]:
#     """Fix common quiz structure issues"""
#     if not isinstance(data, dict):
#         data = {}
    
#     # Ensure required fields
#     if 'title' not in data:
#         data['title'] = "Quiz"
    
#     if 'difficulty' not in data:
#         data['difficulty'] = "medium"
    
#     # Ensure questions is a list
#     if 'questions' not in data or not isinstance(data['questions'], list):
#         data['questions'] = []
    
#     # Fix each question
#     for i, q in enumerate(data['questions']):
#         if not isinstance(q, dict):
#             data['questions'][i] = {}
#             q = data['questions'][i]
        
#         # Ensure question has id
#         if 'id' not in q:
#             q['id'] = i + 1
        
#         # Ensure question has text
#         if 'question' not in q:
#             q['question'] = f"Question {i+1}"
        
#         # Ensure options is a list
#         if 'options' not in q or not isinstance(q['options'], list):
#             q['options'] = []
        
#         # Ensure exactly 4 options with proper structure
#         while len(q['options']) < 4:
#             opt_id = chr(65 + len(q['options']))  # A, B, C, D
#             q['options'].append({
#                 "id": opt_id,
#                 "text": f"Option {opt_id}"
#             })
        
#         # Truncate if more than 4 options
#         if len(q['options']) > 4:
#             q['options'] = q['options'][:4]
        
#         # Fix option structure if needed
#         for j, opt in enumerate(q['options']):
#             if isinstance(opt, str):
#                 opt_id = chr(65 + j)
#                 q['options'][j] = {"id": opt_id, "text": opt}
#             elif isinstance(opt, dict):
#                 if 'id' not in opt:
#                     opt['id'] = chr(65 + j)
#                 if 'text' not in opt:
#                     opt['text'] = f"Option {opt['id']}"
        
#         # Ensure correct_answer exists and is valid
#         if 'correct_answer' not in q:
#             q['correct_answer'] = q['options'][0]['id'] if q['options'] else 'A'
#         else:
#             # Ensure correct_answer is uppercase letter
#             if isinstance(q['correct_answer'], str):
#                 q['correct_answer'] = q['correct_answer'].strip().upper()
#                 if q['correct_answer'] not in ['A', 'B', 'C', 'D']:
#                     q['correct_answer'] = 'A'
        
#         # Ensure explanation exists
#         if 'explanation' not in q:
#             q['explanation'] = "No explanation provided"
    
#     return data

# def create_default_quiz(topic: str = None, num_questions: int = 5) -> Dict[str, Any]:
#     """Create a default quiz"""
#     print(f"🔄 Creating default quiz: {topic}")
    
#     topic_text = topic or "General Knowledge"
#     questions = []
    
#     for i in range(num_questions):
#         questions.append({
#             "id": i + 1,
#             "question": f"Question {i+1}: What is an important aspect of {topic_text}?",
#             "options": [
#                 {"id": "A", "text": "Understanding core concepts and applications"},
#                 {"id": "B", "text": "Memorizing historical facts and dates"},
#                 {"id": "C", "text": "Learning technical terminology only"},
#                 {"id": "D", "text": "Following strict rules without understanding"}
#             ],
#             "correct_answer": "A",
#             "explanation": f"This answer focuses on understanding and application, which is key to mastering {topic_text}."
#         })
    
#     return {
#         "title": f"Quiz: {topic_text}",
#         "difficulty": "medium",
#         "questions": questions,
#         "note": "Default quiz generated",
#         "source": "system"
#     }

# def generate_offline_quiz_json(topic: str) -> str:
#     """Generate offline quiz JSON"""
#     quiz_data = create_default_quiz(topic, 5)
#     return json.dumps(quiz_data, indent=2)

# def generate_flashcards_from_document(document_content: str, topic: str = None, num_cards: int = 5) -> Dict[str, Any]:
#     """Generate flashcards from document content"""
#     print(f"🎯 Generating {num_cards} flashcards...")
    
#     if not topic:
#         topic = extract_topic_from_content(document_content)
    
#     prompt = f"""Create {num_cards} flashcards in JSON format based on this content:

# CONTENT:
# {document_content[:1500]}

# INSTRUCTIONS:
# - Create {num_cards} question-answer pairs about {topic}
# - Focus on key concepts and definitions
# - Return ONLY valid JSON with this structure:
# {{
#   "title": "Flashcards about {topic}",
#   "topic": "{topic}",
#   "cards": [
#     {{
#       "id": 1,
#       "question": "Question text?",
#       "answer": "Answer text"
#     }}
#   ]
# }}

# Return ONLY the JSON, no other text."""

#     raw_response = generate_response(prompt, response_format="json")
    
#     try:
#         data = json.loads(clean_json_response(raw_response))
        
#         # Validate structure
#         if 'cards' not in data:
#             if 'flashcards' in data:
#                 data['cards'] = data['flashcards']
#             else:
#                 raise ValueError("Invalid structure")
        
#         return data
#     except:
#         print("⚠️ Failed to parse flashcards JSON, creating default")
#         # Create default flashcards
#         cards = []
#         for i in range(num_cards):
#             cards.append({
#                 "id": i + 1,
#                 "question": f"What is key concept {i+1} about {topic or 'the topic'}?",
#                 "answer": f"Answer for concept {i+1} about {topic or 'the topic'}."
#             })
        
#         return {
#             "title": f"Flashcards: {topic or 'Study Material'}",
#             "topic": topic or "Study Material",
#             "cards": cards
#         }

# def generate_offline_flashcards(topic: str) -> str:
#     """Generate flashcards"""
#     return f"""# 📚 Flashcards: {topic}

# ## Question 1
# **Q:** What is {topic} primarily concerned with?
# **A:** {topic} focuses on understanding key concepts, principles, and their practical applications in real-world scenarios.

# ## Question 2
# **Q:** What are the main principles or foundations of {topic}?
# **A:** The main principles include theoretical foundations, methodological approaches, and core concepts that form the basis of understanding.

# ## Question 3
# **Q:** How is {topic} typically applied in practice?
# **A:** It's applied through problem-solving, implementation in real-world scenarios, and adaptation to specific use cases or situations.

# ## Question 4
# **Q:** What are common challenges when working with {topic}?
# **A:** Challenges may include complexity of concepts, implementation difficulties, integration with existing systems, and staying current with developments.

# ## Question 5
# **Q:** What future developments or trends are expected in {topic}?
# **A:** Expected developments include technological advancements, new methodologies, expanded applications, and increased integration with related fields.

# ---

# *Note: These flashcards were generated in offline mode. Enable OpenAI API for personalized, content-specific flashcards.*"""

# def generate_offline_quiz_text(topic: str) -> str:
#     """Generate text-based quiz (non-JSON)"""
#     return f"""QUIZ: UNDERSTANDING {topic.upper()}

# Instructions: Select the best answer for each question.

# 1. What is the main purpose of studying {topic}?
#    A) To memorize facts and figures
#    B) To understand concepts and apply them
#    C) To pass examinations only
#    D) To entertain others
   
#    Correct Answer: B
#    Explanation: The primary purpose is understanding and application.

# 2. Which method is most effective for learning {topic}?
#    A) Passive reading only
#    B) Active practice and application
#    C) Memorization without context
#    D) Ignoring practical examples
   
#    Correct Answer: B
#    Explanation: Active learning with practice yields best results.

# 3. What distinguishes expert knowledge of {topic}?
#    A) Ability to recall definitions
#    B) Capacity to solve complex problems
#    C) Memorization of historical facts
#    D) Knowledge of technical terms only
   
#    Correct Answer: B
#    Explanation: Expertise is demonstrated through problem-solving.

# 4. How should {topic} concepts be approached?
#    A) As isolated facts
#    B) As interconnected ideas
#    C) As unrelated information
#    D) As theoretical abstractions only
   
#    Correct Answer: B
#    Explanation: Concepts are best understood as interconnected.

# 5. What role does practice play in mastering {topic}?
#    A) Minor role only
#    B) Essential for skill development
#    C) Unnecessary for understanding
#    D) Only important for exams
   
#    Correct Answer: B
#    Explanation: Practice is essential for mastery.

# --- END OF QUIZ ---

# Score: Calculate 20 points per correct answer."""

# def generate_offline_summary(topic: str) -> str:
#     """Generate a summary about the topic"""
#     return f"""# 📋 Summary: {topic}

# ## Overview
# {topic} represents a field or subject area focused on understanding specific concepts, principles, and applications. It encompasses both theoretical foundations and practical implementations.

# ## Key Concepts
# 1. **Core Principles**: Fundamental ideas that form the basis of understanding
# 2. **Methodologies**: Systematic approaches used in application
# 3. **Applications**: Real-world uses and implementations
# 4. **Challenges**: Common difficulties and how to address them

# ## Importance
# Understanding {topic} is valuable for:
# - Problem-solving in relevant contexts
# - Professional development and career growth
# - Innovation and improvement in the field
# - Making informed decisions based on principles

# ## Learning Approach
# Effective learning involves:
# - Building conceptual understanding
# - Practicing application
# - Connecting theory to practice
# - Continuous review and improvement

# ## Future Outlook
# The field continues to evolve with:
# - Technological advancements
# - New research and discoveries
# - Changing application contexts
# - Integration with related areas

# *This summary was generated in offline mode. For detailed, document-specific summaries, enable OpenAI API integration.*"""

# def generate_offline_notes(topic: str) -> str:
#     """Generate study notes about the topic"""
#     return f"""# 📝 Study Notes: {topic}

# ## 1. Introduction to {topic}
# - **Definition**: {topic} involves the study and application of specific concepts
# - **Scope**: Covers theoretical foundations to practical implementations
# - **Relevance**: Important for understanding and solving related problems

# ## 2. Core Concepts
# ### 2.1 Foundational Principles
# - Basic principles that everything else builds upon
# - Fundamental laws or rules governing the subject
# - Core assumptions and premises

# ### 2.2 Key Terminology
# - Important terms and their meanings
# - Technical vocabulary specific to the field
# - Commonly used abbreviations or acronyms

# ### 2.3 Methodological Approaches
# - Systematic methods used in the field
# - Problem-solving techniques
# - Analytical frameworks

# ## 3. Applications
# ### 3.1 Practical Uses
# - Real-world applications
# - Industry-specific implementations
# - Problem-solving scenarios

# ### 3.2 Case Examples
# - Typical scenarios where knowledge is applied
# - Success stories or examples
# - Common use cases

# ## 4. Study Strategies
# ### 4.1 Effective Learning
# - Active engagement with material
# - Practice through exercises
# - Connecting concepts to examples

# ### 4.2 Common Pitfalls
# - Areas where learners often struggle
# - Misconceptions to avoid
# - Common mistakes

# ## 5. Resources for Further Study
# ### 5.1 Recommended Materials
# - Key texts or references
# - Online resources
# - Practice materials

# ### 5.2 Practice Exercises
# - Types of practice problems
# - Where to find additional exercises
# - How to create your own practice

# ---

# *Notes generated in offline mode. Enable OpenAI for personalized, content-specific notes.*"""

# def generate_general_response(topic: str) -> str:
#     """Generate a general response when type isn't specified"""
#     return f"""# Response Regarding: {topic}

# Based on your query about "{topic}", here's what I can provide in offline mode:

# ## Overview
# {topic} encompasses various aspects that can be explored through different learning tools. To get the most relevant information, please specify what type of content you need:

# ## Available Content Types:
# 1. **Quiz** - Test your knowledge with multiple-choice questions
# 2. **Flashcards** - Quick Q&A for review and memorization
# 3. **Summary** - Concise overview of key points
# 4. **Study Notes** - Detailed notes for comprehensive learning

# ## Current Mode: 📴 Offline
# The content above is generated from a template. For document-specific, AI-powered content:

# 🔌 **Enable OpenAI API:**
# 1. Add your OpenAI API key in the settings
# 2. Ensure you have sufficient credits
# 3. The system will then generate personalized content based on your actual documents

# ## Sample Question About {topic}:
# **Q:** What would you like to know about {topic} specifically?
# **A:** In online mode, I could analyze your document and provide specific insights, key points, and personalized learning materials.

# ---

# *Tip: Be specific about what you need (quiz, flashcards, summary, notes) for the most relevant offline content.*"""

# def validate_quiz_json(quiz_json: str) -> bool:
#     """Validate that generated JSON has correct structure"""
#     try:
#         data = json.loads(quiz_json)
#         required_fields = ['title', 'questions']
        
#         for field in required_fields:
#             if field not in data:
#                 print(f"❌ Missing required field: {field}")
#                 return False
        
#         if not isinstance(data['questions'], list):
#             print("❌ Questions must be a list")
#             return False
        
#         if len(data['questions']) == 0:
#             print("❌ No questions in quiz")
#             return False
        
#         # Validate each question
#         for i, question in enumerate(data['questions']):
#             if 'question' not in question:
#                 print(f"❌ Question {i} missing 'question' field")
#                 return False
#             if 'options' not in question:
#                 print(f"❌ Question {i} missing 'options' field")
#                 return False
#             if 'correct_answer' not in question:
#                 print(f"❌ Question {i} missing 'correct_answer' field")
#                 return False
        
#         print("✅ Quiz JSON validation passed")
#         return True
        
#     except json.JSONDecodeError as e:
#         print(f"❌ Invalid JSON: {e}")
#         return False
#     except Exception as e:
#         print(f"❌ Validation error: {e}")
#         return False

# def format_for_frontend(quiz_json: str) -> dict:
#     """Format quiz data for frontend consumption"""
#     try:
#         data = json.loads(quiz_json)
        
#         # Ensure all questions have IDs
#         for i, question in enumerate(data['questions']):
#             if 'id' not in question:
#                 question['id'] = i + 1
        
#         return data
#     except:
#         # Return default if parsing fails
#         return {
#             "title": "Error Loading Quiz",
#             "difficulty": "medium",
#             "questions": [],
#             "error": "Failed to parse quiz data"
#         }

# def get_available_features():
#     """Return list of available features and their status"""
#     api_available = bool(OPENAI_API_KEY)
#     model_name = OPENAI_MODEL if api_available else "offline"
    
#     return {
#         "openai_api": api_available,
#         "model": model_name,
#         "offline_mode": True,
#         "features": [
#             "quiz_generation",
#             "flashcard_creation", 
#             "summary_generation",
#             "notes_creation"
#         ],
#         "status": "online" if api_available else "offline",
#         "rate_limit_info": "Add payment method to increase limits" if 'gpt-5' in model_name else "Standard limits apply"
#     }

# def test_openai_connection():
#     """Test if OpenAI API is working with current model"""
#     print("\n🧪 Testing OpenAI Connection...")
#     print("=" * 40)
    
#     client = get_openai_client()
#     if not client:
#         print("❌ No API key configured")
#         return {"status": "offline", "reason": "no_api_key"}
    
#     try:
#         # Prepare parameters based on model
#         params = {
#             "model": OPENAI_MODEL,
#             "messages": [{"role": "user", "content": "Say 'test successful'"}],
#             "max_tokens": 10,
#             "temperature": 0.7,
#         }
        
#         response = client.chat.completions.create(**params)
        
#         result = response.choices[0].message.content
#         print(f"✅ API Connection Successful!")
#         print(f"   Model: {OPENAI_MODEL}")
#         print(f"   Response: {result}")
#         return {"status": "online", "model": OPENAI_MODEL}
        
#     except Exception as e:
#         error_msg = str(e)
#         print(f"❌ API Connection Failed: {error_msg}")
        
#         return {
#             "status": "error", 
#             "error": error_msg,
#             "suggestion": "Check API configuration"
#         }

# def test_quiz_generation():
#     """Test quiz generation"""
#     print("\n🧪 Testing Quiz Generation")
#     print("=" * 50)
    
#     sample_content = """
#     Machine learning is a subset of artificial intelligence that enables systems to learn and improve from experience without being explicitly programmed. It focuses on developing computer programs that can access data and use it to learn for themselves.
    
#     There are three main types of machine learning: supervised learning, unsupervised learning, and reinforcement learning. Supervised learning uses labeled data, unsupervised learning finds patterns in unlabeled data, and reinforcement learning learns through trial and error.
#     """
    
#     quiz = generate_quiz_from_document(sample_content, "Machine Learning", 3)
    
#     print(f"\n📊 Generated Quiz:")
#     print(f"  Title: {quiz.get('title')}")
#     print(f"  Difficulty: {quiz.get('difficulty')}")
#     print(f"  Questions: {len(quiz.get('questions', []))}")
    
#     for q in quiz.get('questions', []):
#         print(f"  Q{q['id']}: {q['question'][:50]}...")
#         print(f"     Answer: {q['correct_answer']}")
    
#     return quiz

# def test_flashcards_generation():
#     """Test flashcards generation"""
#     print("\n🧪 Testing Flashcards Generation")
#     print("=" * 50)
    
#     sample_content = """
#     Artificial intelligence is the simulation of human intelligence processes by machines, especially computer systems. These processes include learning, reasoning, and self-correction.
#     """
    
#     flashcards = generate_flashcards_from_document(sample_content, "Artificial Intelligence", 3)
    
#     print(f"\n📊 Generated Flashcards:")
#     print(f"  Title: {flashcards.get('title')}")
#     print(f"  Cards: {len(flashcards.get('cards', []))}")
    
#     for card in flashcards.get('cards', []):
#         print(f"  Card {card['id']}: {card['question'][:50]}...")
    
#     return flashcards

# def generate_summary_from_document(document_content: str, topic: str = None, length: str = "medium") -> str:
#     """Generate a summary from document content"""
#     print(f"🎯 Generating {length} summary...")
    
#     if not topic:
#         topic = extract_topic_from_content(document_content)
    
#     length_prompt = {
#         "short": "Create a very brief summary (2-3 sentences)",
#         "medium": "Create a comprehensive summary (1 paragraph)",
#         "long": "Create a detailed summary (multiple paragraphs)"
#     }.get(length, "Create a comprehensive summary")
    
#     prompt = f"""Based on this content, create a summary:

# CONTENT:
# {document_content[:3000]}

# INSTRUCTIONS:
# {length_prompt}
# Focus on: {topic or "main points"}
# Include key concepts and important information.
# Return the summary as plain text."""

#     return generate_response(prompt)

# def generate_notes_from_document(document_content: str, topic: str = None) -> str:
#     """Generate study notes from document content"""
#     print(f"🎯 Generating study notes...")
    
#     if not topic:
#         topic = extract_topic_from_content(document_content)
    
#     prompt = f"""Create comprehensive study notes based on this content:

# CONTENT:
# {document_content[:4000]}

# INSTRUCTIONS:
# - Create well-organized study notes about {topic}
# - Use headings, bullet points, and clear organization
# - Include key concepts, definitions, examples, and important points
# - Format for easy studying and review
# - Return as markdown-formatted text"""

#     return generate_response(prompt)

# def analyze_document_complexity(document_content: str) -> Dict[str, Any]:
#     """Analyze document complexity and provide recommendations"""
#     print("🔍 Analyzing document complexity...")
    
#     prompt = f"""Analyze this document and provide complexity assessment:

# CONTENT (first 2000 chars):
# {document_content[:2000]}

# ANALYSIS REQUEST:
# 1. Complexity level (beginner/intermediate/advanced)
# 2. Main topics/themes
# 3. Estimated reading/study time
# 4. Recommended learning approaches
# 5. Potential challenges for learners

# Return as JSON with this structure:
# {{
#   "complexity": "level",
#   "main_topics": ["topic1", "topic2"],
#   "estimated_study_time_minutes": 60,
#   "recommended_approaches": ["approach1", "approach2"],
#   "potential_challenges": ["challenge1", "challenge2"],
#   "suggested_quiz_difficulty": "level",
#   "summary_length_recommendation": "short/medium/long"
# }}"""
    
#     raw_response = generate_response(prompt, response_format="json")
    
#     try:
#         return json.loads(clean_json_response(raw_response))
#     except:
#         return {
#             "complexity": "intermediate",
#             "main_topics": ["General Concepts"],
#             "estimated_study_time_minutes": 30,
#             "recommended_approaches": ["Read through document", "Take notes", "Review key points"],
#             "potential_challenges": ["Understanding technical terms", "Applying concepts"],
#             "suggested_quiz_difficulty": "medium",
#             "summary_length_recommendation": "medium"
#         }

# # Run tests if this file is executed directly
# if __name__ == "__main__":
#     print("🚀 OpenAI Service Tests")
#     print("=" * 60)
    
#     # Test 1: Connection
#     status = test_openai_connection()
#     print(f"\nStatus: {status}")
    
#     # Test 2: Quiz Generation
#     if status.get("status") == "online":
#         quiz = test_quiz_generation()
#         print(f"\nQuiz test completed")
        
#         # Test 3: Flashcards
#         flashcards = test_flashcards_generation()
#         print(f"\nFlashcards test completed")
        
#         # Test 4: Summary
#         sample_content = "Python is a high-level programming language known for its simplicity and readability. It supports multiple programming paradigms and has a large standard library."
#         summary = generate_summary_from_document(sample_content, "Python Programming", "short")
#         print(f"\nSummary test completed: {summary[:100]}...")
        
#         # Test 5: Complexity Analysis
#         analysis = analyze_document_complexity(sample_content)
#         print(f"\nComplexity analysis: {analysis}")
#     else:
#         print("\n⚠️ Skipping AI tests due to API issue")
        
#     # Test offline mode
#     print("\n🧪 Testing Offline Mode")
#     print("=" * 50)
    
#     offline_quiz = generate_offline_quiz_json("Physics")
#     print(f"Offline quiz generated: {len(offline_quiz)} chars")
    
#     offline_flashcards = generate_offline_flashcards("Chemistry")
#     print(f"Offline flashcards: {len(offline_flashcards)} chars")
    
#     print("\n✅ All tests completed!")


# app/services/openai_service.py - OpenRouter-compatible version
from openai import OpenAI
from app.config import (
    OPENAI_API_KEY,
    OPENAI_MODEL,
    OPENAI_BASE_URL,
    APP_NAME,
    APP_URL,
)
import time
import json
import re
from typing import Optional, Dict, Any, List, Union

def get_openai_client():
    """Initialize OpenRouter (OpenAI-compatible) client"""
    print(f"🔑 API key: {'Present' if OPENAI_API_KEY else 'Missing'}")
    print(f"🎯 Model: {OPENAI_MODEL}")
    print(f"🌐 Base URL: {OPENAI_BASE_URL}")

    if not OPENAI_API_KEY:
        print("⚠️ No API key - using offline mode")
        return None

    return OpenAI(
        api_key=OPENAI_API_KEY,
        base_url=OPENAI_BASE_URL,
        default_headers={
            "HTTP-Referer": APP_URL,
            "X-Title": APP_NAME,
        },
    )

def generate_response(prompt: str, response_format: str = "text", max_retries: int = 3) -> str:
    """Generate response from OpenAI with retry logic"""
    print(f"🔧 Model: {OPENAI_MODEL}")
    print(f"📏 Prompt: {len(prompt)} chars")
    print(f"📝 Response format: {response_format}")
    
    client = get_openai_client()
    if not client:
        print("📴 No API key - using offline mode")
        return get_offline_response(prompt)
    
    for attempt in range(max_retries):
        try:
            print(f"🔄 Attempt {attempt + 1}/{max_retries}...")
            
            # Prepare parameters
            params = {
                "model": OPENAI_MODEL,
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 4000,
                "temperature": 0.7,
            }
            
            # Add response format for JSON
            if response_format == "json":
                params["response_format"] = {"type": "json_object"}
            
            response = client.chat.completions.create(**params)
            
            result = response.choices[0].message.content
            
            if not result:
                print("⚠️ Empty response - using offline mode")
                return get_offline_response(prompt)
            
            print(f"✅ OpenAI Success: {len(result)} chars")
            
            # Debug preview
            if len(result) > 300:
                print(f"📄 Response preview: {result[:300]}...")
            
            return result
            
        except Exception as e:
            error_msg = str(e)
            print(f"❌ Attempt {attempt + 1} failed: {error_msg}")
            
            if "rate limit" in error_msg.lower():
                wait_time = 10 * (attempt + 1)
                print(f"⏰ Rate limit hit, waiting {wait_time}s...")
                time.sleep(wait_time)
            elif attempt < max_retries - 1:
                wait_time = 2 * (attempt + 1)
                print(f"⏳ Waiting {wait_time}s before retry...")
                time.sleep(wait_time)
            else:
                print("⚠️ All API attempts failed, falling back to offline mode")
                return get_offline_response(prompt)

def get_offline_response(prompt):
    """Generate proper quiz/flashcards data for offline mode"""
    print("🎯 Generating offline content")
    
    # Extract topic from prompt
    topic = extract_topic_from_prompt(prompt)
    
    # Check what type of content is needed
    if "flashcard" in prompt.lower():
        return generate_offline_flashcards(topic)
    elif "quiz" in prompt.lower() and "json" in prompt.lower():
        return generate_offline_quiz_json(topic)
    elif "quiz" in prompt.lower():
        return generate_offline_quiz_text(topic)
    elif "summary" in prompt.lower():
        return generate_offline_summary(topic)
    elif "note" in prompt.lower():
        return generate_offline_notes(topic)
    else:
        return generate_general_response(topic)

def extract_topic_from_prompt(prompt: str) -> str:
    """Extract topic from various prompt formats"""
    prompt_lower = prompt.lower()
    
    # Try to extract topic from explicit markers
    if "topic:" in prompt_lower:
        for line in prompt.split('\n'):
            if "topic:" in line.lower():
                topic = line.split(':', 1)[1].strip()
                return topic if topic else "the document"
    
    # Try to extract from document content markers
    if "document:" in prompt_lower:
        for line in prompt.split('\n'):
            if "document:" in line.lower():
                topic = line.split(':', 1)[1].strip()
                return topic if topic else "the document"
    
    # Extract from common patterns
    keywords = ["generate quiz about", "create flashcards for", "summarize", "explain", "quiz about"]
    for keyword in keywords:
        if keyword in prompt_lower:
            # Try to get text after keyword
            parts = prompt_lower.split(keyword, 1)
            if len(parts) > 1:
                topic = parts[1].strip().split('\n')[0].strip(' "\'.,:;')
                if len(topic) > 0 and len(topic) < 50:
                    return topic
    
    # Look for content in quotes
    matches = re.findall(r'["\']([^"\']+)["\']', prompt)
    if matches:
        for match in matches:
            if len(match) > 10 and len(match) < 100:
                return match
    
    # Default fallback
    return "General Knowledge"

def generate_quiz_from_document(document_content: str, topic: str = None, num_questions: int = 5) -> Dict[str, Any]:
    """Generate a quiz from document content with proper JSON handling"""
    print(f"🎯 Generating quiz with {num_questions} questions...")
    
    # If topic not provided, try to extract from document
    if not topic:
        topic = extract_topic_from_content(document_content)
    
    # FIXED: More explicit prompt that matches validation
    prompt = f"""Generate a multiple-choice quiz based on this content:

CONTENT:
{document_content[:2000]}

Create {num_questions} multiple-choice questions about {topic or "the content"}. 
Return ONLY a JSON object (no markdown, no extra text) with this EXACT structure:

{{
  "title": "Quiz about {topic or "the topic"}",
  "difficulty": "medium",
  "questions": [
    {{
      "id": 1,
      "question": "Question text here?",
      "options": [
        {{"id": "A", "text": "First option"}},
        {{"id": "B", "text": "Second option"}},
        {{"id": "C", "text": "Third option"}},
        {{"id": "D", "text": "Fourth option"}}
      ],
      "correct_answer": "A",
      "explanation": "Why this is correct"
    }}
  ]
}}

CRITICAL: 
- Use "questions" not "quiz" as the array key
- Each option must have "id" and "text" fields
- correct_answer must be A, B, C, or D
- Return ONLY the JSON, nothing else"""

    # Get AI response with JSON format
    raw_response = generate_response(prompt, response_format="json")
    
    print(f"📄 Raw response length: {len(raw_response)}")
    print(f"📄 First 200 chars: {raw_response[:200]}")
    
    # Parse and validate
    quiz_data = parse_and_validate_quiz_json(raw_response)
    
    if quiz_data:
        print(f"✅ Quiz JSON parsed successfully with {len(quiz_data.get('questions', []))} questions!")
        return quiz_data
    else:
        print("⚠️ Failed to parse quiz JSON, creating default quiz")
        return create_default_quiz(topic, num_questions)

def extract_topic_from_content(content: str) -> str:
    """Extract topic from document content"""
    if not content:
        return "General Knowledge"
    
    # Look for common patterns
    lines = content.split('\n')
    for line in lines[:10]:  # Check first 10 lines
        line = line.strip()
        if len(line) > 20 and len(line) < 100:
            # Check if line looks like a title
            if not line.startswith(('#', '-', '*', '•', '1.', '2.', 'a.', 'b.')):
                words = line.split()
                if 3 <= len(words) <= 10:
                    return line
    
    # Fallback to first 50 characters
    return content[:50].strip() + "..."

def parse_and_validate_quiz_json(raw_response: str) -> Optional[Dict[str, Any]]:
    """Parse and validate quiz JSON from AI response"""
    print("🔄 Parsing quiz JSON...")
    
    if not raw_response:
        print("❌ Empty response")
        return None
    
    # Clean the response first
    cleaned_response = clean_json_response(raw_response)
    print(f"🧹 Cleaned response first 200 chars: {cleaned_response[:200]}")
    
    # Try to parse JSON
    try:
        data = json.loads(cleaned_response)
        print("✅ JSON parsed successfully")
        print(f"📊 Keys in parsed data: {list(data.keys())}")
        
    except json.JSONDecodeError as e:
        print(f"❌ JSON parsing failed: {e}")
        print(f"📝 Failed text: {cleaned_response[:500]}")
        
        # Try to extract JSON from text
        extracted_json = extract_json_from_text(cleaned_response)
        if extracted_json:
            print("🔄 Attempting to parse extracted JSON...")
            try:
                data = json.loads(extracted_json)
                print("✅ Successfully parsed extracted JSON")
            except:
                print("❌ Failed to parse extracted JSON")
                return None
        else:
            return None
    
    # FIX: Handle both "quiz" and "questions" keys
    if "quiz" in data and "questions" not in data:
        print("🔄 Converting 'quiz' key to 'questions'")
        data["questions"] = data.pop("quiz")
    
    # If data is a list, wrap it in a dict
    if isinstance(data, list):
        print("🔄 Wrapping list in dictionary")
        data = {
            "title": "Generated Quiz",
            "difficulty": "medium",
            "questions": data
        }
    
    # Validate the structure
    if not validate_quiz_structure(data):
        print("⚠️ Invalid quiz structure, attempting to fix...")
        data = fix_quiz_structure(data)
        
        # Try validation again after fix
        if not validate_quiz_structure(data):
            print("❌ Could not fix quiz structure")
            return None
    
    return data

def clean_json_response(response: str) -> str:
    """Clean JSON response from AI - improved version"""
    print(f"🧹 Cleaning response (length: {len(response)})")
    
    # Remove markdown code blocks - all variations
    response = re.sub(r'```json\s*', '', response, flags=re.IGNORECASE)
    response = re.sub(r'```\s*', '', response)
    
    # Remove any leading/trailing whitespace
    response = response.strip()
    
    # Find the actual JSON object
    start = response.find('{')
    end = response.rfind('}') + 1
    
    if start != -1 and end > start:
        response = response[start:end]
        print(f"✂️ Extracted JSON from position {start} to {end}")
    else:
        # Try to find array
        start = response.find('[')
        end = response.rfind(']') + 1
        if start != -1 and end > start:
            response = response[start:end]
            print(f"✂️ Extracted JSON array from position {start} to {end}")
        else:
            print("⚠️ Could not find JSON boundaries")
    
    # Additional cleanup
    response = response.strip()
    
    # Debug output
    if len(response) < 200:
        print(f"🔍 Cleaned result: {response}")
    else:
        print(f"🔍 Cleaned result preview: {response[:100]}...{response[-100:]}")
    
    return response

def extract_json_from_text(text: str) -> Optional[str]:
    """Extract JSON from text using regex patterns"""
    patterns = [
        r'(\{.*\})',  # Any JSON object
        r'(\[\{.*\}\])',  # Array of objects
    ]
    
    for pattern in patterns:
        match = re.search(pattern, text, re.DOTALL)
        if match:
            return match.group(1)
    
    return None

def validate_quiz_structure(data: Dict[str, Any]) -> bool:
    """Validate quiz data structure - improved with better logging"""
    print("✅ Starting quiz validation...")
    
    if not isinstance(data, dict):
        print("❌ Data is not a dictionary")
        return False
    
    print(f"📊 Data keys: {list(data.keys())}")
    
    # Check required fields
    if 'questions' not in data:
        print("❌ Missing 'questions' field")
        return False
    
    # Title is optional but good to have
    if 'title' not in data:
        print("⚠️ Missing 'title' field (will add default)")
        data['title'] = "Generated Quiz"
    
    if 'difficulty' not in data:
        print("⚠️ Missing 'difficulty' field (will add default)")
        data['difficulty'] = "medium"
    
    # Check questions
    if not isinstance(data['questions'], list):
        print("❌ 'questions' is not a list")
        return False
    
    if len(data['questions']) == 0:
        print("❌ No questions in array")
        return False
    
    print(f"📝 Validating {len(data['questions'])} questions...")
    
    # Validate each question
    for i, q in enumerate(data['questions']):
        print(f"  Checking question {i+1}...")
        
        if not isinstance(q, dict):
            print(f"  ❌ Question {i+1} is not a dict")
            return False
        
        # Check required fields
        required = ['question', 'options', 'correct_answer']
        for field in required:
            if field not in q:
                print(f"  ❌ Question {i+1} missing '{field}'")
                return False
        
        # Validate options
        if not isinstance(q['options'], list):
            print(f"  ❌ Question {i+1} options is not a list")
            return False
            
        if len(q['options']) != 4:
            print(f"  ❌ Question {i+1} has {len(q['options'])} options (need 4)")
            return False
        
        # Validate each option
        for j, opt in enumerate(q['options']):
            if not isinstance(opt, dict):
                print(f"  ❌ Question {i+1}, option {j+1} is not a dict")
                return False
            if 'id' not in opt or 'text' not in opt:
                print(f"  ❌ Question {i+1}, option {j+1} missing id or text")
                print(f"     Option data: {opt}")
                return False
        
        # Validate correct_answer
        valid_answers = ['A', 'B', 'C', 'D']
        if q['correct_answer'] not in valid_answers:
            print(f"  ❌ Question {i+1} has invalid correct_answer: {q['correct_answer']}")
            return False
        
        print(f"  ✅ Question {i+1} valid")
    
    print("✅ All quiz validation passed!")
    return True

def fix_quiz_structure(data: Dict[str, Any]) -> Dict[str, Any]:
    """Fix common quiz structure issues"""
    if not isinstance(data, dict):
        data = {}
    
    # Ensure required fields
    if 'title' not in data:
        data['title'] = "Quiz"
    
    if 'difficulty' not in data:
        data['difficulty'] = "medium"
    
    # Ensure questions is a list
    if 'questions' not in data or not isinstance(data['questions'], list):
        data['questions'] = []
    
    # Fix each question
    for i, q in enumerate(data['questions']):
        if not isinstance(q, dict):
            data['questions'][i] = {}
            q = data['questions'][i]
        
        # Ensure question has id
        if 'id' not in q:
            q['id'] = i + 1
        
        # Ensure question has text
        if 'question' not in q:
            q['question'] = f"Question {i+1}"
        
        # Ensure options is a list
        if 'options' not in q or not isinstance(q['options'], list):
            q['options'] = []
        
        # Ensure exactly 4 options with proper structure
        while len(q['options']) < 4:
            opt_id = chr(65 + len(q['options']))  # A, B, C, D
            q['options'].append({
                "id": opt_id,
                "text": f"Option {opt_id}"
            })
        
        # Truncate if more than 4 options
        if len(q['options']) > 4:
            q['options'] = q['options'][:4]
        
        # Fix option structure if needed
        for j, opt in enumerate(q['options']):
            if isinstance(opt, str):
                opt_id = chr(65 + j)
                q['options'][j] = {"id": opt_id, "text": opt}
            elif isinstance(opt, dict):
                if 'id' not in opt:
                    opt['id'] = chr(65 + j)
                if 'text' not in opt:
                    opt['text'] = f"Option {opt['id']}"
        
        # Ensure correct_answer exists and is valid
        if 'correct_answer' not in q:
            q['correct_answer'] = q['options'][0]['id'] if q['options'] else 'A'
        else:
            # Ensure correct_answer is uppercase letter
            if isinstance(q['correct_answer'], str):
                q['correct_answer'] = q['correct_answer'].strip().upper()
                if q['correct_answer'] not in ['A', 'B', 'C', 'D']:
                    q['correct_answer'] = 'A'
        
        # Ensure explanation exists
        if 'explanation' not in q:
            q['explanation'] = "No explanation provided"
    
    return data

def create_default_quiz(topic: str = None, num_questions: int = 5) -> Dict[str, Any]:
    """Create a default quiz"""
    print(f"🔄 Creating default quiz: {topic}")
    
    topic_text = topic or "General Knowledge"
    questions = []
    
    for i in range(num_questions):
        questions.append({
            "id": i + 1,
            "question": f"Question {i+1}: What is an important aspect of {topic_text}?",
            "options": [
                {"id": "A", "text": "Understanding core concepts and applications"},
                {"id": "B", "text": "Memorizing historical facts and dates"},
                {"id": "C", "text": "Learning technical terminology only"},
                {"id": "D", "text": "Following strict rules without understanding"}
            ],
            "correct_answer": "A",
            "explanation": f"This answer focuses on understanding and application, which is key to mastering {topic_text}."
        })
    
    return {
        "title": f"Quiz: {topic_text}",
        "difficulty": "medium",
        "questions": questions,
        "note": "Default quiz generated",
        "source": "system"
    }

def generate_offline_quiz_json(topic: str) -> str:
    """Generate offline quiz JSON"""
    quiz_data = create_default_quiz(topic, 5)
    return json.dumps(quiz_data, indent=2)

def generate_flashcards_from_document(document_content: str, topic: str = None, num_cards: int = 5) -> Dict[str, Any]:
    """Generate flashcards from document content"""
    print(f"🎯 Generating {num_cards} flashcards...")
    
    if not topic:
        topic = extract_topic_from_content(document_content)
    
    prompt = f"""Create {num_cards} flashcards in JSON format based on this content:

CONTENT:
{document_content[:1500]}

INSTRUCTIONS:
- Create {num_cards} question-answer pairs about {topic}
- Focus on key concepts and definitions
- Return ONLY valid JSON with this structure:
{{
  "title": "Flashcards about {topic}",
  "topic": "{topic}",
  "cards": [
    {{
      "id": 1,
      "question": "Question text?",
      "answer": "Answer text"
    }}
  ]
}}

Return ONLY the JSON, no other text."""

    raw_response = generate_response(prompt, response_format="json")
    
    try:
        data = json.loads(clean_json_response(raw_response))
        
        # Validate structure
        if 'cards' not in data:
            if 'flashcards' in data:
                data['cards'] = data['flashcards']
            else:
                raise ValueError("Invalid structure")
        
        return data
    except:
        print("⚠️ Failed to parse flashcards JSON, creating default")
        # Create default flashcards
        cards = []
        for i in range(num_cards):
            cards.append({
                "id": i + 1,
                "question": f"What is key concept {i+1} about {topic or 'the topic'}?",
                "answer": f"Answer for concept {i+1} about {topic or 'the topic'}."
            })
        
        return {
            "title": f"Flashcards: {topic or 'Study Material'}",
            "topic": topic or "Study Material",
            "cards": cards
        }

def generate_offline_flashcards(topic: str) -> str:
    """Generate flashcards"""
    return f"""# 📚 Flashcards: {topic}

## Question 1
**Q:** What is {topic} primarily concerned with?
**A:** {topic} focuses on understanding key concepts, principles, and their practical applications in real-world scenarios.

## Question 2
**Q:** What are the main principles or foundations of {topic}?
**A:** The main principles include theoretical foundations, methodological approaches, and core concepts that form the basis of understanding.

## Question 3
**Q:** How is {topic} typically applied in practice?
**A:** It's applied through problem-solving, implementation in real-world scenarios, and adaptation to specific use cases or situations.

## Question 4
**Q:** What are common challenges when working with {topic}?
**A:** Challenges may include complexity of concepts, implementation difficulties, integration with existing systems, and staying current with developments.

## Question 5
**Q:** What future developments or trends are expected in {topic}?
**A:** Expected developments include technological advancements, new methodologies, expanded applications, and increased integration with related fields.

---

*Note: These flashcards were generated in offline mode. Enable OpenAI API for personalized, content-specific flashcards.*"""

def generate_offline_quiz_text(topic: str) -> str:
    """Generate text-based quiz (non-JSON)"""
    return f"""QUIZ: UNDERSTANDING {topic.upper()}

Instructions: Select the best answer for each question.

1. What is the main purpose of studying {topic}?
   A) To memorize facts and figures
   B) To understand concepts and apply them
   C) To pass examinations only
   D) To entertain others
   
   Correct Answer: B
   Explanation: The primary purpose is understanding and application.

2. Which method is most effective for learning {topic}?
   A) Passive reading only
   B) Active practice and application
   C) Memorization without context
   D) Ignoring practical examples
   
   Correct Answer: B
   Explanation: Active learning with practice yields best results.

3. What distinguishes expert knowledge of {topic}?
   A) Ability to recall definitions
   B) Capacity to solve complex problems
   C) Memorization of historical facts
   D) Knowledge of technical terms only
   
   Correct Answer: B
   Explanation: Expertise is demonstrated through problem-solving.

4. How should {topic} concepts be approached?
   A) As isolated facts
   B) As interconnected ideas
   C) As unrelated information
   D) As theoretical abstractions only
   
   Correct Answer: B
   Explanation: Concepts are best understood as interconnected.

5. What role does practice play in mastering {topic}?
   A) Minor role only
   B) Essential for skill development
   C) Unnecessary for understanding
   D) Only important for exams
   
   Correct Answer: B
   Explanation: Practice is essential for mastery.

--- END OF QUIZ ---

Score: Calculate 20 points per correct answer."""

def generate_offline_summary(topic: str) -> str:
    """Generate a summary about the topic"""
    return f"""# 📋 Summary: {topic}

## Overview
{topic} represents a field or subject area focused on understanding specific concepts, principles, and applications. It encompasses both theoretical foundations and practical implementations.

## Key Concepts
1. **Core Principles**: Fundamental ideas that form the basis of understanding
2. **Methodologies**: Systematic approaches used in application
3. **Applications**: Real-world uses and implementations
4. **Challenges**: Common difficulties and how to address them

## Importance
Understanding {topic} is valuable for:
- Problem-solving in relevant contexts
- Professional development and career growth
- Innovation and improvement in the field
- Making informed decisions based on principles

## Learning Approach
Effective learning involves:
- Building conceptual understanding
- Practicing application
- Connecting theory to practice
- Continuous review and improvement

## Future Outlook
The field continues to evolve with:
- Technological advancements
- New research and discoveries
- Changing application contexts
- Integration with related areas

*This summary was generated in offline mode. For detailed, document-specific summaries, enable OpenAI API integration.*"""

def generate_offline_notes(topic: str) -> str:
    """Generate study notes about the topic"""
    return f"""# 📝 Study Notes: {topic}

## 1. Introduction to {topic}
- **Definition**: {topic} involves the study and application of specific concepts
- **Scope**: Covers theoretical foundations to practical implementations
- **Relevance**: Important for understanding and solving related problems

## 2. Core Concepts
### 2.1 Foundational Principles
- Basic principles that everything else builds upon
- Fundamental laws or rules governing the subject
- Core assumptions and premises

### 2.2 Key Terminology
- Important terms and their meanings
- Technical vocabulary specific to the field
- Commonly used abbreviations or acronyms

### 2.3 Methodological Approaches
- Systematic methods used in the field
- Problem-solving techniques
- Analytical frameworks

## 3. Applications
### 3.1 Practical Uses
- Real-world applications
- Industry-specific implementations
- Problem-solving scenarios

### 3.2 Case Examples
- Typical scenarios where knowledge is applied
- Success stories or examples
- Common use cases

## 4. Study Strategies
### 4.1 Effective Learning
- Active engagement with material
- Practice through exercises
- Connecting concepts to examples

### 4.2 Common Pitfalls
- Areas where learners often struggle
- Misconceptions to avoid
- Common mistakes

## 5. Resources for Further Study
### 5.1 Recommended Materials
- Key texts or references
- Online resources
- Practice materials

### 5.2 Practice Exercises
- Types of practice problems
- Where to find additional exercises
- How to create your own practice

---

*Notes generated in offline mode. Enable OpenAI for personalized, content-specific notes.*"""

def generate_general_response(topic: str) -> str:
    """Generate a general response when type isn't specified"""
    return f"""# Response Regarding: {topic}

Based on your query about "{topic}", here's what I can provide in offline mode:

## Overview
{topic} encompasses various aspects that can be explored through different learning tools. To get the most relevant information, please specify what type of content you need:

## Available Content Types:
1. **Quiz** - Test your knowledge with multiple-choice questions
2. **Flashcards** - Quick Q&A for review and memorization
3. **Summary** - Concise overview of key points
4. **Study Notes** - Detailed notes for comprehensive learning

## Current Mode: 📴 Offline
The content above is generated from a template. For document-specific, AI-powered content:

🔌 **Enable OpenAI API:**
1. Add your OpenAI API key in the settings
2. Ensure you have sufficient credits
3. The system will then generate personalized content based on your actual documents

## Sample Question About {topic}:
**Q:** What would you like to know about {topic} specifically?
**A:** In online mode, I could analyze your document and provide specific insights, key points, and personalized learning materials.

---

*Tip: Be specific about what you need (quiz, flashcards, summary, notes) for the most relevant offline content.*"""

def validate_quiz_json(quiz_json: str) -> bool:
    """Validate that generated JSON has correct structure"""
    try:
        data = json.loads(quiz_json)
        required_fields = ['title', 'questions']
        
        for field in required_fields:
            if field not in data:
                print(f"❌ Missing required field: {field}")
                return False
        
        if not isinstance(data['questions'], list):
            print("❌ Questions must be a list")
            return False
        
        if len(data['questions']) == 0:
            print("❌ No questions in quiz")
            return False
        
        # Validate each question
        for i, question in enumerate(data['questions']):
            if 'question' not in question:
                print(f"❌ Question {i} missing 'question' field")
                return False
            if 'options' not in question:
                print(f"❌ Question {i} missing 'options' field")
                return False
            if 'correct_answer' not in question:
                print(f"❌ Question {i} missing 'correct_answer' field")
                return False
        
        print("✅ Quiz JSON validation passed")
        return True
        
    except json.JSONDecodeError as e:
        print(f"❌ Invalid JSON: {e}")
        return False
    except Exception as e:
        print(f"❌ Validation error: {e}")
        return False

def format_for_frontend(quiz_json: str) -> dict:
    """Format quiz data for frontend consumption"""
    try:
        data = json.loads(quiz_json)
        
        # Ensure all questions have IDs
        for i, question in enumerate(data['questions']):
            if 'id' not in question:
                question['id'] = i + 1
        
        return data
    except:
        # Return default if parsing fails
        return {
            "title": "Error Loading Quiz",
            "difficulty": "medium",
            "questions": [],
            "error": "Failed to parse quiz data"
        }

def get_available_features():
    """Return list of available features and their status"""
    api_available = bool(OPENAI_API_KEY)
    model_name = OPENAI_MODEL if api_available else "offline"
    
    return {
        "openai_api": api_available,
        "model": model_name,
        "offline_mode": True,
        "features": [
            "quiz_generation",
            "flashcard_creation", 
            "summary_generation",
            "notes_creation"
        ],
        "status": "online" if api_available else "offline",
        "rate_limit_info": "Add payment method to increase limits" if 'gpt-5' in model_name else "Standard limits apply"
    }

def test_openai_connection():
    """Test if OpenAI API is working with current model"""
    print("\n🧪 Testing OpenAI Connection...")
    print("=" * 40)
    
    client = get_openai_client()
    if not client:
        print("❌ No API key configured")
        return {"status": "offline", "reason": "no_api_key"}
    
    try:
        # Prepare parameters based on model
        params = {
            "model": OPENAI_MODEL,
            "messages": [{"role": "user", "content": "Say 'test successful'"}],
            "max_tokens": 10,
            "temperature": 0.7,
        }
        
        response = client.chat.completions.create(**params)
        
        result = response.choices[0].message.content
        print(f"✅ API Connection Successful!")
        print(f"   Model: {OPENAI_MODEL}")
        print(f"   Response: {result}")
        return {"status": "online", "model": OPENAI_MODEL}
        
    except Exception as e:
        error_msg = str(e)
        print(f"❌ API Connection Failed: {error_msg}")
        
        return {
            "status": "error", 
            "error": error_msg,
            "suggestion": "Check API configuration"
        }

def test_quiz_generation():
    """Test quiz generation"""
    print("\n🧪 Testing Quiz Generation")
    print("=" * 50)
    
    sample_content = """
    Machine learning is a subset of artificial intelligence that enables systems to learn and improve from experience without being explicitly programmed. It focuses on developing computer programs that can access data and use it to learn for themselves.
    
    There are three main types of machine learning: supervised learning, unsupervised learning, and reinforcement learning. Supervised learning uses labeled data, unsupervised learning finds patterns in unlabeled data, and reinforcement learning learns through trial and error.
    """
    
    quiz = generate_quiz_from_document(sample_content, "Machine Learning", 3)
    
    print(f"\n📊 Generated Quiz:")
    print(f"  Title: {quiz.get('title')}")
    print(f"  Difficulty: {quiz.get('difficulty')}")
    print(f"  Questions: {len(quiz.get('questions', []))}")
    
    for q in quiz.get('questions', []):
        print(f"  Q{q['id']}: {q['question'][:50]}...")
        print(f"     Answer: {q['correct_answer']}")
    
    return quiz

def test_flashcards_generation():
    """Test flashcards generation"""
    print("\n🧪 Testing Flashcards Generation")
    print("=" * 50)
    
    sample_content = """
    Artificial intelligence is the simulation of human intelligence processes by machines, especially computer systems. These processes include learning, reasoning, and self-correction.
    """
    
    flashcards = generate_flashcards_from_document(sample_content, "Artificial Intelligence", 3)
    
    print(f"\n📊 Generated Flashcards:")
    print(f"  Title: {flashcards.get('title')}")
    print(f"  Cards: {len(flashcards.get('cards', []))}")
    
    for card in flashcards.get('cards', []):
        print(f"  Card {card['id']}: {card['question'][:50]}...")
    
    return flashcards

def generate_summary_from_document(document_content: str, topic: str = None, length: str = "medium") -> str:
    """Generate a summary from document content"""
    print(f"🎯 Generating {length} summary...")
    
    if not topic:
        topic = extract_topic_from_content(document_content)
    
    length_prompt = {
        "short": "Create a very brief summary (2-3 sentences)",
        "medium": "Create a comprehensive summary (1 paragraph)",
        "long": "Create a detailed summary (multiple paragraphs)"
    }.get(length, "Create a comprehensive summary")
    
    prompt = f"""Based on this content, create a summary:

CONTENT:
{document_content[:3000]}

INSTRUCTIONS:
{length_prompt}
Focus on: {topic or "main points"}
Include key concepts and important information.
Return the summary as plain text."""

    return generate_response(prompt)

def generate_notes_from_document(document_content: str, topic: str = None) -> str:
    """Generate study notes from document content"""
    print(f"🎯 Generating study notes...")
    
    if not topic:
        topic = extract_topic_from_content(document_content)
    
    prompt = f"""Create comprehensive study notes based on this content:

CONTENT:
{document_content[:4000]}

INSTRUCTIONS:
- Create well-organized study notes about {topic}
- Use headings, bullet points, and clear organization
- Include key concepts, definitions, examples, and important points
- Format for easy studying and review
- Return as markdown-formatted text"""

    return generate_response(prompt)

def analyze_document_complexity(document_content: str) -> Dict[str, Any]:
    """Analyze document complexity and provide recommendations"""
    print("🔍 Analyzing document complexity...")
    
    prompt = f"""Analyze this document and provide complexity assessment:

CONTENT (first 2000 chars):
{document_content[:2000]}

ANALYSIS REQUEST:
1. Complexity level (beginner/intermediate/advanced)
2. Main topics/themes
3. Estimated reading/study time
4. Recommended learning approaches
5. Potential challenges for learners

Return as JSON with this structure:
{{
  "complexity": "level",
  "main_topics": ["topic1", "topic2"],
  "estimated_study_time_minutes": 60,
  "recommended_approaches": ["approach1", "approach2"],
  "potential_challenges": ["challenge1", "challenge2"],
  "suggested_quiz_difficulty": "level",
  "summary_length_recommendation": "short/medium/long"
}}"""
    
    raw_response = generate_response(prompt, response_format="json")
    
    try:
        return json.loads(clean_json_response(raw_response))
    except:
        return {
            "complexity": "intermediate",
            "main_topics": ["General Concepts"],
            "estimated_study_time_minutes": 30,
            "recommended_approaches": ["Read through document", "Take notes", "Review key points"],
            "potential_challenges": ["Understanding technical terms", "Applying concepts"],
            "suggested_quiz_difficulty": "medium",
            "summary_length_recommendation": "medium"
        }

# Run tests if this file is executed directly
if __name__ == "__main__":
    print("🚀 OpenAI Service Tests")
    print("=" * 60)
    
    # Test 1: Connection
    status = test_openai_connection()
    print(f"\nStatus: {status}")
    
    # Test 2: Quiz Generation
    if status.get("status") == "online":
        quiz = test_quiz_generation()
        print(f"\nQuiz test completed")
        
        # Test 3: Flashcards
        flashcards = test_flashcards_generation()
        print(f"\nFlashcards test completed")
        
        # Test 4: Summary
        sample_content = "Python is a high-level programming language known for its simplicity and readability. It supports multiple programming paradigms and has a large standard library."
        summary = generate_summary_from_document(sample_content, "Python Programming", "short")
        print(f"\nSummary test completed: {summary[:100]}...")
        
        # Test 5: Complexity Analysis
        analysis = analyze_document_complexity(sample_content)
        print(f"\nComplexity analysis: {analysis}")
    else:
        print("\n⚠️ Skipping AI tests due to API issue")
        
    # Test offline mode
    print("\n🧪 Testing Offline Mode")
    print("=" * 50)
    
    offline_quiz = generate_offline_quiz_json("Physics")
    print(f"Offline quiz generated: {len(offline_quiz)} chars")
    
    offline_flashcards = generate_offline_flashcards("Chemistry")
    print(f"Offline flashcards: {len(offline_flashcards)} chars")
    
    print("\n✅ All tests completed!")