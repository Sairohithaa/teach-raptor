import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def generate_teaching_guide(query: str, context: str) -> str:
    print("Generating teaching guide...")

    prompt = f"""You are an expert educator helping a teacher understand and teach a chapter completely.

Below is content from the textbook AND related info from outside sources.

{context}

Teacher's Request: {query}

Your job is to generate a COMPLETE and DETAILED Teacher Learning Guide.

Follow this structure STRICTLY:

## 📚 Chapter Overview
Give a complete overview of what this chapter covers.

## 📖 Topic-by-Topic Explanation
For EVERY topic and subtopic mentioned in the chapter:

### [Topic Name]
- **Core Explanation**: Explain the concept in detail using the textbook content
- **Real World Example**: Give a practical real world example students can relate to
- **Key Formula/Definition** (if any): Write any important formulas or definitions
- **Related Info**: Add any relevant extra information that helps understand this topic better

(Repeat this for EVERY topic and subtopic in the chapter)

## 🎯 How to Teach This Chapter
Step by step guide on how to teach this chapter to students effectively.

## ✅ Key Points Students Must Remember
List all the important points students should remember from this chapter.

## ❓ Possible Exam Questions
List 5 likely exam questions from this chapter.

Be thorough and detailed. Cover EVERY topic and subtopic. Do not skip anything."""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=4096
    )

    return response.choices[0].message.content.strip()