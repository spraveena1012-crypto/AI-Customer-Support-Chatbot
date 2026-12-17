
import os
import json
import re

from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
from google import genai


# --------------------------------------------------
# 1. INITIALIZATION
# --------------------------------------------------

load_dotenv()

app = Flask(__name__)
CORS(app)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
KNOWLEDGE_FILE = os.path.join(BASE_DIR, "knowledge_base.json")

with open(KNOWLEDGE_FILE, "r", encoding="utf-8") as file:
    knowledge_base = json.load(file)

company = knowledge_base.get("company", {})

api_key = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=api_key) if api_key else None

GEMINI_MODEL = "gemini-3.5-flash-lite"

conversation_history = []


# --------------------------------------------------
# 2. HELPER FUNCTIONS
# --------------------------------------------------

def normalize(text):
    """Normalize text for keyword matching."""

    return re.sub(
        r"[^a-z0-9\s]",
        " ",
        str(text).lower()
    ).strip()


def save_message(role, message):
    """Save conversation history."""

    conversation_history.append({
        "role": role,
        "message": message
    })

    if len(conversation_history) > 30:
        del conversation_history[:-30]


def support_details():
    """Get support details safely from knowledge base."""

    return {
        "support_email": company.get("email", ""),
        "support_phone": company.get("phone", "")
    }


def create_response(answer, human_support=False):
    """Create a consistent API response."""

    return jsonify({
        "answer": answer,
        "human_support": human_support,
        **support_details()
    })


def save_and_respond(question, answer, human_support=False):
    """Save messages and return the response."""

    save_message("user", question)
    save_message("assistant", answer)

    return create_response(answer, human_support)


# --------------------------------------------------
# 3. GREETING AND FAREWELL DETECTION
# --------------------------------------------------

def handle_greeting(question):

    normalized = normalize(question)
    words = normalized.split()

    if not words:
        return None

    # Farewell messages
    farewell_phrases = [
        "goodbye",
        "good bye",
        "good night",
        "see you",
        "see ya",
        "take care",
        "farewell"
    ]

    if any(
        phrase in normalized
        for phrase in farewell_phrases
    ):
        return (
            "Goodbye! Thank you for contacting "
            "TechNova Solutions. Have a great day!"
        )

    # Handle bye, bye bye, byeeeeeeee
    if all(
        re.fullmatch(r"bye+", word)
        or word in ["ok", "okay", "then"]
        for word in words
    ):
        if any(re.fullmatch(r"bye+", word) for word in words):
            return (
                "Goodbye! Thank you for contacting "
                "TechNova Solutions. Have a great day!"
            )

    # Greeting messages
    greeting_phrases = {
        "good morning":
            "Good morning! Welcome to TechNova Solutions. How may I help you?",

        "good afternoon":
            "Good afternoon! Welcome to TechNova Solutions. How can I assist you?",

        "good evening":
            "Good evening! Welcome to TechNova Solutions. How may I help you?"
    }

    for phrase, answer in greeting_phrases.items():
        if phrase in normalized:
            return answer

    greeting_words = {
        "hi", "hello", "hey", "there",
        "ok", "okay", "good", "morning",
        "afternoon", "evening"
    }

    # Supports: hi, hello there, ok hi, okay hello
    if all(word in greeting_words for word in words):
        if any(word in ["hi", "hello", "hey"] for word in words):
            return (
                "Hello! Welcome to TechNova Solutions. "
                "How can I help you today?"
            )

    # Thank-you messages
    if normalized in ["thank you", "thanks", "thank you so much"]:
        return (
            "You're most welcome! "
            "I'm happy to assist you."
        )

    return None


# --------------------------------------------------
# 4. HUMAN SUPPORT DETECTION
# --------------------------------------------------

def is_human_support_request(question):

    question = normalize(question)

    patterns = [
        "human",
        "human agent",
        "human assistant",
        "real person",
        "live agent",
        "customer support",
        "customer care",
        "talk to someone",
        "talk to a person",
        "talk to human",
        "speak to someone",
        "speak to a person",
        "speak with someone",
        "speak with human",
        "connect me",
        "connect to support",
        "contact support",
        "contact a person",
        "support agent",
        "real agent",
        "live support",
        "representative",
        "talk with agent"
    ]

    return any(pattern in question for pattern in patterns)


# --------------------------------------------------
# 5. INTERNSHIP DETECTION
# --------------------------------------------------

def is_internship_question(question):

    question = normalize(question)

    keywords = [
        "intern",
        "internship",
        "internships",
        "stipend",
        "career opportunity",
        "job vacancy",
        "job opening",
        "join your company",
        "work at your company"
    ]

    return any(keyword in question for keyword in keywords)


# --------------------------------------------------
# 6. KNOWLEDGE BASE RETRIEVAL
# --------------------------------------------------

STOP_WORDS = {
    "what", "is", "the", "of", "your", "you",
    "how", "can", "i", "do", "a", "an", "to",
    "for", "does", "are", "me", "please", "tell",
    "about", "give", "my", "much", "long", "more",
    "explain", "information", "details", "kind",
    "which", "who", "where", "when", "with",
    "this", "that", "these", "those", "and",
    "or", "in", "on", "at", "it", "we",
    "company", "provide", "provides", "offered",
    "do", "they", "their", "there", "would",
    "could", "should", "want", "like"
}


def build_knowledge_entries():

    entries = []

    # Company information
    company_data = knowledge_base.get("company", {})

    if company_data:
        entries.append({
            "category": "Company Information",
            "content": json.dumps(
                company_data,
                ensure_ascii=False
            )
        })

    # Products
    for product in knowledge_base.get("products", []):

        entries.append({
            "category": "Products and Pricing",
            "content": json.dumps(
                product,
                ensure_ascii=False
            )
        })

    # Services
    for service in knowledge_base.get("services", []):

        entries.append({
            "category": "Services",
            "content": json.dumps(
                service,
                ensure_ascii=False
            )
        })

    # FAQs
    for faq in knowledge_base.get("faqs", []):

        entries.append({
            "category": "Frequently Asked Questions",
            "content": json.dumps(
                faq,
                ensure_ascii=False
            )
        })

    # Policies
    for key, value in knowledge_base.get("policies", {}).items():

        entries.append({
            "category": "Company Policies",
            "content": f"{key}: {json.dumps(value, ensure_ascii=False)}"
        })

    # Internship and career information
    for key in ["internships", "careers"]:

        career_data = knowledge_base.get(key)

        if career_data:

            entries.append({
                "category": "Internship and Career Information",
                "content": json.dumps(
                    career_data,
                    ensure_ascii=False
                )
            })

    return entries


def search_knowledge(question):

    normalized_question = normalize(question)

    question_words = {
        word for word in normalized_question.split()
        if word not in STOP_WORDS and len(word) > 1
    }

    if not question_words:
        return "No relevant information found."

    entries = build_knowledge_entries()

    # Intent keywords
    intent_groups = {

        "pricing": [
            "price", "pricing", "cost", "plan",
            "plans", "starter", "professional",
            "enterprise", "payment", "fee"
        ],

        "services": [
            "service", "services", "software",
            "development", "solution", "solutions",
            "cloud", "application", "website",
            "business", "technology"
        ],

        "refund": [
            "refund", "return", "money", "reimbursement"
        ],

        "delivery": [
            "delivery", "deliver", "shipping",
            "timeline", "duration"
        ],

        "cancellation": [
            "cancel", "cancellation"
        ],

        "payment": [
            "payment", "pay", "transaction", "method"
        ],

        "contact": [
            "contact", "email", "phone", "address"
        ],

        "company": [
            "technova", "organization", "about"
        ],

        "internship": [
            "intern", "internship", "internships",
            "stipend", "career", "vacancy"
        ]
    }

    matched_intents = []

    for intent, keywords in intent_groups.items():

        if any(
            keyword in normalized_question
            for keyword in keywords
        ):
            matched_intents.append(intent)

    # Score knowledge entries
    scored_results = []

    for entry in entries:

        content = normalize(
            entry["category"] + " " + entry["content"]
        )

        content_words = set(content.split())

        score = len(question_words & content_words)

        category = entry["category"].lower()

        # Additional intent scoring
        for intent in matched_intents:

            if intent == "pricing" and "pricing" in category:
                score += 4

            elif intent == "services" and "services" in category:
                score += 4

            elif intent == "refund" and "refund" in content:
                score += 5

            elif intent == "delivery" and "delivery" in content:
                score += 5

            elif intent == "cancellation" and "cancellation" in content:
                score += 5

            elif intent == "payment" and "payment" in content:
                score += 5

            elif intent == "company" and "company information" in category:
                score += 2

            elif intent == "internship" and (
                "internship" in category or "career" in category
            ):
                score += 5

        if score > 0:
            scored_results.append((score, entry))

    scored_results.sort(
        key=lambda item: item[0],
        reverse=True
    )

    if not scored_results:
        return "No relevant information found."

    selected = [
        entry for score, entry in scored_results[:6]
        if score > 0
    ]

    return "\n\n".join(
        f"Category: {entry['category']}\n"
        f"Information: {entry['content']}"
        for entry in selected
    )


# --------------------------------------------------
# 7. FOLLOW-UP QUESTION HANDLING
# --------------------------------------------------

def get_search_question(question):

    follow_up_keywords = [
        "explain more",
        "tell me more",
        "more details",
        "elaborate",
        "what about it",
        "what about those",
        "mention those",
        "which ones",
        "can you explain",
        "explain that",
        "more information",
        "in detail",
        "those services",
        "these services",
        "their details"
    ]

    normalized = normalize(question)

    is_follow_up = any(
        keyword in normalized
        for keyword in follow_up_keywords
    )

    if is_follow_up:

        # Find the previous meaningful user question
        for message in reversed(conversation_history):

            if message["role"] == "user":

                previous_question = message["message"]

                if handle_greeting(previous_question):
                    continue

                if is_human_support_request(previous_question):
                    continue

                return previous_question + " " + question

    return question


# --------------------------------------------------
# 8. HUMAN SUPPORT RESPONSE
# --------------------------------------------------

def human_support_response(question):

    answer = (
        "Certainly! I understand that you would like "
        "assistance from our human support team.\n\n"
        "Please contact our support team using the "
        "details below. They will be happy to assist you."
    )

    return save_and_respond(
        question,
        answer,
        human_support=True
    )


# --------------------------------------------------
# 9. INTERNSHIP FALLBACK RESPONSE
# --------------------------------------------------

def internship_fallback_response(question):

    answer = (
        "Thank you for your interest in joining "
        "TechNova Solutions!\n\n"
        "Information about current internship opportunities, "
        "eligibility, application procedures and stipend details "
        "is currently unavailable in our knowledge base.\n\n"
        "For accurate information, please contact our HR team "
        "through the official support channels below."
    )

    return save_and_respond(
        question,
        answer,
        human_support=True
    )


# --------------------------------------------------
# 10. UNKNOWN QUESTION FALLBACK
# --------------------------------------------------

def unknown_question_response(question):

    answer = (
        "Thank you for your question. "
        "I currently don't have this information "
        "in our knowledge base. Please contact our "
        "human support team for further assistance."
    )

    return save_and_respond(
        question,
        answer,
        human_support=True
    )


# --------------------------------------------------
# 11. CHAT API
# --------------------------------------------------

@app.route("/api/chat", methods=["POST"])
def chat():

    # Validate request
    data = request.get_json(silent=True) or {}

    question = data.get("message", "")

    if not isinstance(question, str) or not question.strip():

        return jsonify({
            "error": "Message cannot be empty."
        }), 400

    question = question.strip()

    # Direct human support
    if is_human_support_request(question):

        return human_support_response(question)

    # Greeting, farewell and thank-you handling
    greeting_response = handle_greeting(question)

    if greeting_response:

        return save_and_respond(
            question,
            greeting_response,
            human_support=False
        )

    # Retrieve relevant knowledge
    search_question = get_search_question(question)

    context = search_knowledge(search_question)

    # Internship fallback when no career information exists
    if (
        is_internship_question(question)
        and context == "No relevant information found."
    ):

        return internship_fallback_response(question)

    # Unknown information fallback
    if context == "No relevant information found.":

        return unknown_question_response(question)

    # Check Gemini API key
    if not client:

        return jsonify({
            "error": "Gemini API key is missing. Please configure your .env file."
        }), 500

    # Previous conversation context
    recent_history = conversation_history[-10:]

    # Professional Gemini prompt
    prompt = f"""
You are TechNova AI, a professional customer support
assistant for TechNova Solutions.

YOUR PERSONALITY:

- Professional, polite and friendly.
- Clear and confident.
- Helpful and customer-focused.
- Natural business English.
- Avoid robotic or repetitive responses.

RESPONSE RULES:

1. Answer the customer's actual question directly.

2. Use ONLY the supplied knowledge base information.

3. Never invent products, services, prices,
   policies, internship vacancies, stipend amounts,
   eligibility or company details.

4. For greetings, respond naturally and professionally.

5. For product questions, explain available products
   and their descriptions.

6. For service questions, explain only services
   explicitly listed in the knowledge base.

7. For pricing questions, provide exact available
   plan names and prices.

8. For refund, cancellation, payment and delivery
   questions, use only corresponding policy details.

9. For follow-up questions, understand previous
   conversation and explain relevant information.

10. If requested information is missing from the
    supplied knowledge base, clearly say it is unavailable
    and recommend contacting human support.

11. Do not repeat the same information unnecessarily.

12. Do not claim that a support ticket was created
    or that a human agent was connected.

13. Use bullet points when explaining multiple
    products, services or plans.

14. Keep responses concise but informative.

15. Never begin every response with "Hello".

16. Do not treat information from general knowledge
    as official TechNova company information.

KNOWLEDGE BASE INFORMATION:

{context}

PREVIOUS CONVERSATION:

{json.dumps(recent_history, ensure_ascii=False)}

CURRENT CUSTOMER QUESTION:

{question}

Provide a professional and accurate customer support response.
"""

    try:

        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt
        )

        answer = response.text

        if not answer:

            return jsonify({
                "error": "Unable to generate a response. Please try again."
            }), 500

        return save_and_respond(
            question,
            answer,
            human_support=False
        )

    except Exception as error:

        print("Gemini API Error:", error)

        return jsonify({
            "error": "Our AI assistant is temporarily unavailable. Please try again."
        }), 500


# --------------------------------------------------
# 12. GET CONVERSATION HISTORY
# --------------------------------------------------

@app.route("/api/history", methods=["GET"])
def history():

    return jsonify({
        "history": conversation_history
    })


# --------------------------------------------------
# 13. CLEAR CHAT
# --------------------------------------------------

@app.route("/api/clear", methods=["POST"])
def clear_chat():

    conversation_history.clear()

    return jsonify({
        "message": "Chat history cleared successfully."
    })


# --------------------------------------------------
# 14. RUN FLASK SERVER
# --------------------------------------------------

if __name__ == "__main__":

    app.run(
        debug=True,
        port=5000
    )
