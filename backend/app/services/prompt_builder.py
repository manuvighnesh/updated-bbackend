def build_prompt(feature: str, context: str, level=None, goal=None):
    base = f"""
Use ONLY the following context.
If information is missing, clearly say so.

Context:
{context}
"""

    if feature == "summary":
        return base + """
Create a structured summary.
Use bullet points.
Keep it concise and exam-oriented.
"""

    if feature == "notes":
        return base + """
Create detailed study notes.
Use headings and subpoints.
"""

    if feature == "flashcards":
        return base + """
Generate flashcards in strict Q&A format.
Keep answers short.
"""

    if feature == "quiz":
        return base + """
Create MCQs with 4 options.
Mention correct answer and explanation.
"""

    if feature == "explanation":
        level_text = level or "beginner"
        return base + f"""
Explain the topic clearly for a {level_text} learner.
Use examples.
"""

    if feature == "practice":
        return base + """
Generate practice questions.
Do not include answers.
"""

    return base + "\nNo specific instructions provided."