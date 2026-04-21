import os
import gradio as gr
import google.generativeai as genai

# Configure the Gemini API Key
api_key = "AIzaSyDgMwqLjBnyRhDhJ8qqZQ3nQs-QDZ8gSVQ"
genai.configure(api_key=api_key)

SYSTEM_PROMPT = """You are an AI Study Smart Assistant. Your goal is to help students learn effectively. You can:
Summarize notes
Generate quizzes
Create flashcards
Answer doubts
Suggest revision strategies
Always stay within the education domain. Keep responses clear, structured, and student-friendly."""

WELCOME_MESSAGE = """👋 **Welcome to the Study Smart Platform!** I'm your AI Study Smart Assistant. 
I can help you learn effectively. Here are my advanced commands, or you can just **ask me anything freely**:

• **summarize** [text] - Summarize your notes
• **quiz** [topic] - Generate a quiz based on the content
• **flashcards** [topic] - Create flashcards from key concepts
• **doubt** [question] - Answer your doubts clearly
• **revision** [subject] - Suggest effective revision strategies
• **reset** - Clear the conversation history and start over

What would you like to learn about today?"""

def get_action_prompt(action, content):
    """
    Format the user prompt with specific instructions based on the selected action.
    """
    if action == "summarize":
        return f"User Input: summarize {content}\n\nTask: Read the provided text carefully. Create a concise, well-structured summary. Use bullet points for key ideas. Keep it to 3–5 main points. Do not add opinions or external information.\n\nText to summarize:\n{content}"
    elif action == "quiz":
        return f"User Input: quiz {content}\n\nTask: Generate 5 multiple-choice questions based on the content. After the questions, provide an answer key with explanations. Each question should test an important concept. Keep the language simple.\n\nTopic/Notes:\n{content}"
    elif action == "flashcards":
        return f"User Input: flashcards {content}\n\nTask: Extract 5–7 key concepts. For each, create a question-answer pair. Format each flashcard as:\nQ: [question]\nA: [answer]\n\nSeparate flashcards with a blank line.\n\nTopic/Notes:\n{content}"
    elif action == "doubt":
        return f"User Input: doubt {content}\n\nTask: Provide a clear, accurate, and helpful explanation. Use examples or analogies if helpful. If the question is unclear, ask for clarification. Do not guess; if unsure, say 'I don't know, but let me help you find the answer.'\n\nQuestion:\n{content}"
    elif action == "revision":
        return f"User Input: revision {content}\n\nTask: Suggest 3–5 effective study strategies tailored to that subject. Include techniques like spaced repetition, practice testing, mind maps, summarization, or active recall. Explain briefly how each technique works.\n\nSubject/Topic:\n{content}"
    else:
        return None

def extract_text(msg_content):
    """
    Safely extract text from Gradio 6's complex message content structures 
    (which can be strings, lists of dicts, or tuples).
    """
    if isinstance(msg_content, str):
        return msg_content
    elif isinstance(msg_content, list):
        texts = []
        for obj in msg_content:
            if isinstance(obj, dict) and "text" in obj:
                texts.append(obj["text"])
            elif isinstance(obj, str):
                texts.append(obj)
        return " ".join(texts)
    elif isinstance(msg_content, tuple):
        return msg_content[0]
    return str(msg_content)

def chat(user_message, history):
    """
    Handle the conversation logic based on Gradio chatbot state.
    """
    if not user_message:
        return "", history
    
    if history is None:
        history = []
        
    if len(history) == 0:
        history.append({"role": "assistant", "content": WELCOME_MESSAGE})

    # Parse message command
    msg_lower = user_message.strip().lower()
    split_msg = msg_lower.split(" ", 1)
    command = split_msg[0]
    content = split_msg[1] if len(split_msg) > 1 else ""

    # Check for reset command
    if command == "reset":
        history = [{"role": "assistant", "content": WELCOME_MESSAGE}]
        return "", history

    valid_commands = ["summarize", "quiz", "flashcards", "doubt", "revision"]
    
    if command in valid_commands:
        action_prompt = get_action_prompt(command, content)
    else:
        # User is asking a free-form question (not using a specific prefix)
        action_prompt = user_message
        
    # Setup history for Gemini model avoiding Gradio list format issues
    gemini_history = []
    for turn in history:
        role = turn["role"]
        msg_text = extract_text(turn["content"])
        
        if role == "assistant":
            # Avoid sending the system's welcome message back as part of chat history
            if msg_text and "Welcome to the Study Smart Platform" not in msg_text:
                gemini_history.append({"role": "model", "parts": [msg_text]})
        elif role == "user":
            gemini_history.append({"role": "user", "parts": [msg_text]})
            
    history.append({"role": "user", "content": user_message})

    try:
        model = genai.GenerativeModel("gemini-flash-latest", system_instruction=SYSTEM_PROMPT)
        chat_session = model.start_chat(history=gemini_history)
        
        response = chat_session.send_message(action_prompt)
        bot_response = response.text
        
    except Exception as e:
        bot_response = f"⚠️ An error occurred while communicating with Gemini API:\n```\n{str(e)}\n```"
        
    history.append({"role": "assistant", "content": bot_response})
    return "", history


# --- Premium UI/UX Customizations ---
custom_css = """
/* Background and Base Styling */
body {
    background: linear-gradient(135deg, #090B10 0%, #171B36 100%);
    font-family: 'Inter', system-ui, sans-serif;
    color: #E2E8F0;
}

/* Main Container tweaks */
.gradio-container {
    background: transparent !important;
    max-width: 950px !important;
    margin: auto;
}

/* Header Aesthetics */
h1#maintitle {
    color: #38BDF8 !important;
    text-align: center;
    font-size: 2.5em;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 2px;
    text-shadow: 0 0 20px rgba(56, 189, 248, 0.5);
    margin-bottom: 0px;
    margin-top: 10px;
}
.subtitle {
    text-align: center;
    color: #94A3B8;
    margin-bottom: 25px;
    font-size: 1.1em;
}

/* Chatbot Styles */
.chatbot {
    border-radius: 16px !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    background: rgba(15, 23, 42, 0.4) !important;
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.4) !important;
    backdrop-filter: blur(12px) !important;
}

/* Input Row Styles */
#chat-row {
    margin-top: 15px !important;
    background: rgba(30, 41, 59, 0.6);
    border-radius: 16px;
    padding: 10px;
    border: 1px solid rgba(255, 255, 255, 0.05);
    box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2);
}

textarea {
    font-size: 1.1em !important;
}

/* Button Glow Effect */
button.primary {
    background: linear-gradient(90deg, #0284C7 0%, #38BDF8 100%) !important;
    color: #FFF !important;
    border: none !important;
    font-weight: 700 !important;
    font-size: 1.1em !important;
    border-radius: 12px !important;
    box-shadow: 0px 4px 15px rgba(56, 189, 248, 0.4) !important;
    transition: all 0.25s ease !important;
}
button.primary:hover {
    transform: translateY(-2px);
    box-shadow: 0px 6px 20px rgba(56, 189, 248, 0.7) !important;
}
"""

with gr.Blocks() as demo:
    gr.HTML("<h1 id='maintitle'>🧠 Study Smart AI</h1>")
    gr.HTML("<div class='subtitle'>Premium learning assistant. Experience dynamic problem-solving.</div>")
    
    chatbot = gr.Chatbot(
        value=[{"role": "assistant", "content": WELCOME_MESSAGE}],
        height=600
    )
    
    with gr.Row(elem_id="chat-row"):
        msg = gr.Textbox(
            placeholder="Ask me anything or use a command (e.g., 'summarize', 'quiz', 'doubt', 'reset')...",
            scale=5,
            show_label=False,
            container=False
        )
        submit_btn = gr.Button("Send ✨", variant="primary", scale=1)
        
    gr.Examples(
        examples=[
            "I want to learn about human anatomy",
            "summarize Mitochondria is the powerhouse of the cell. It generates most of the chemical energy needed.",
            "quiz photosynthesis and its light dependent reactions",
            "flashcards Key elements of the periodic table",
            "doubt Why is the sky blue?",
            "revision Mathematics exam tomorrow"
        ],
        inputs=msg
    )
    
    # Event listeners
    msg.submit(chat, [msg, chatbot], [msg, chatbot])
    submit_btn.click(chat, [msg, chatbot], [msg, chatbot])

if __name__ == "__main__":
    demo.launch(inbrowser=True, css=custom_css, theme=gr.themes.Base())
