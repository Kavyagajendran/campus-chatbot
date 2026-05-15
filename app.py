import os
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv

# Import LlamaIndex components based on your simple code
from llama_index.llms.groq import Groq
from llama_index.core import VectorStoreIndex
from llama_index.core.readers import SimpleDirectoryReader
from llama_index.embeddings.fastembed import FastEmbedEmbedding

# Load environment variables from .env file
load_dotenv()

# Create Flask application
app = Flask(__name__)

# Setup Groq LLM
print("Loading AI Models... Please wait.")
llm = Groq(model="llama-3.1-8b-instant")

# Setup Embedding Model
embed_model = FastEmbedEmbedding(model_name="BAAI/bge-small-en-v1.5")
print("AI Models loaded!")

# Simple function to find which department the user is asking about
def find_department_file(user_message):
    message = user_message.lower()
    
    # Check for greeting keywords
    clean_message = ''.join(e for e in message if e.isalnum() or e.isspace()).strip()
    if clean_message in ["hi", "hello", "hey", "good morning", "good afternoon", "good evening", "greetings"]:
        return "Greeting", "greeting"
    
    # Check for Admission keywords
    if "fee" in message or "admission" in message or "apply" in message:
        return "Admission Staff", "admission.txt"
        
    # Check for Placement keywords
    elif "placement" in message or "package" in message or "company" in message or "salary" in message:
        return "Placement Coordinator", "placement.txt"
        
    # Check for Mentor keywords
    elif "mentor" in message or "career" in message or "guidance" in message:
        return "Student Mentor", "mentor.txt"
        
    # Check for AIML keywords
    elif "aiml" in message or "ai" in message or "machine learning" in message or "artificial intelligence" in message:
        return "AIML Department", "aiml.txt"
        
    # Check for CSE keywords
    elif "cse" in message or "computer science" in message or "software" in message:
        return "CSE Department", "cse.txt"
        
    # Check for Department keywords
    elif "faculty" in message or "hod" in message or "department" in message:
        return "Department Staff", "department.txt"
        
    # Check for Hostel keywords
    elif "hostel" in message or "food" in message or "mess" in message or "room" in message:
        return "Hostel Assistant", "hostel.txt"
        
    # Check for Exam keywords
    elif "exam" in message or "result" in message or "hall ticket" in message:
        return "Exam Cell Assistant", "examcell.txt"
        
    # Check for Event keywords
    elif "event" in message or "fest" in message or "sports" in message:
        return "Event Coordinator", "events.txt"
        
    # Check for Rules keywords
    elif "rule" in message or "regulation" in message or "dress code" in message or "discipline" in message or "timing" in message:
        return "Discipline Committee", "rules_and_regulation.txt"
        
    # If no keyword matches, return default
    else:
        return "Campus Assistant", None


# ----- FLASK ROUTES -----

# 1. Home Page Route
@app.route("/")
def home():
    return render_template("index.html")

# 2. Admin Page Route
@app.route("/admin")
def admin():
    return render_template("admin.html")

# 3. Chat API Route
@app.route("/chat", methods=["POST"])
def chat():
    # Get user message from frontend
    user_data = request.json
    user_message = user_data.get("message")
    
    # Find which file to read
    role, file_name = find_department_file(user_message)
    
    # Check if it's a greeting
    if role == "Greeting":
        return jsonify({
            "response": "Hi welcome to KIT-Kalaignarkarunanidhi Institute of Technology\n\nHow may i help you today?",
            "role": "Campus Assistant"
        })
    
    # Check if a file was found
    if file_name == None:
        return jsonify({
            "response": "Sorry, I am not available with the specific detail. I will provide you after some times.",
            "role": role
        })
        
    # Create the correct file path (e.g., data/admission.txt)
    file_path = "data/" + file_name
    
    # Check if file exists
    if not os.path.exists(file_path):
        return jsonify({
            "response": "Sorry, I am not available with the specific detail. I will provide you after some times.",
            "role": role
        })

    try:
        # 1. Load data from the file
        documents = SimpleDirectoryReader(input_files=[file_path]).load_data()
        
        # 2. Create Vector Index
        index = VectorStoreIndex.from_documents(documents, embed_model=embed_model)
        
        # 3. Setup AI prompt rules
        ai_rules = f"""
        You are a college assistant acting as '{role}'.
        Answer the user's question ONLY based on the context.
        Format your response clearly using bullet points and keep the points concise and crispy.
        If the answer is not in the context, return EXACTLY: 
        "Sorry, I am not available with the specific detail. I will provide you after some times."
        """
        
        # 4. Create Query Engine
        query_engine = index.as_query_engine(llm=llm)
        
        # 5. Get answer from LlamaIndex
        response = query_engine.query(ai_rules + "\n\nQuestion: " + user_message)
        
        # Convert response to string
        ai_answer = str(response)
        
        # Send response back to frontend
        return jsonify({
            "response": ai_answer,
            "role": role
        })
        
    except Exception as e:
        print("Error with LlamaIndex:", e)
        return jsonify({
            "response": "Sorry, I am not available with the specific detail. I will provide you after some times.",
            "role": role
        })


# 4. API to get files for Admin Page
@app.route("/api/files", methods=["GET"])
def get_files():
    files_list = []
    
    file_names = [
        "admission.txt", "placement.txt", "mentor.txt", 
        "department.txt", "hostel.txt", "examcell.txt", "events.txt",
        "aiml.txt", "cse.txt", "rules_and_regulation.txt"
    ]
    
    for name in file_names:
        file_path = "data/" + name
        if os.path.exists(file_path):
            file = open(file_path, "r", encoding="utf-8")
            content = file.read()
            file.close()
            
            files_list.append({
                "name": name,
                "content": content
            })
            
    return jsonify(files_list)


# 5. API to save file from Admin Page
@app.route("/api/files", methods=["POST"])
def save_file():
    data = request.json
    name = data.get("name")
    content = data.get("content")
    
    file_path = "data/" + name
    
    # Write new content to file
    file = open(file_path, "w", encoding="utf-8")
    file.write(content)
    file.close()
    
    return jsonify({"status": "success"})


# Start the application server
if __name__ == "__main__":
    app.run(debug=True, port=5000)
