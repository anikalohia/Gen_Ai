
import google.generativeai as genai
from flask import Flask,render_template,request,redirect, url_for
from pymongo import MongoClient
import bcrypt
import json
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
client = MongoClient("mongodb://localhost:27017/")

genai.configure(api_key="AIzaSyDzauNBuDf90hFfjT-lKceeKY34nx3U0uw")
model = genai.GenerativeModel("gemini-2.0-flash")

test_db = client['test_db']
test_collection =test_db['test_collection']

@app.route("/",methods=["GET","POST"])
def signup():
    if request.method=="POST":
        
        user_name = request.form["username"]
        email=request.form["email"]
        pass_word = request.form["password"]
        existing_user = test_collection.find_one({"email":email})
        
        if existing_user:
            print("User already exists try login either")
            return redirect("/login")
        hashed_pass = bcrypt.hashpw(pass_word.encode('utf-8'),bcrypt.gensalt())
        try:
            test_collection.insert_one({'username':user_name,'email':email,'password':hashed_pass})
            return redirect("/home")
        except  Exception as e:
            print(f"Error inserting user data: {e}")
            return "An error occurred while signing up. Please try again later."
    return render_template("signup.html")


@app.route("/login",methods=["GET","POST"])
def login():
    if request.method=="POST":
        user_name = request.form["username"]
        email=request.form["email"]
        pass_word = request.form["password"]
        
        userexist = test_collection.find_one({"email":email})
        
        if userexist:
            storedPass = userexist["password"]
            if bcrypt.checkpw(pass_word.encode('utf-8'),storedPass):
                print("Password matched , Login successfull")
                return redirect('/home')
            else:
                print("Password incorrest Try Again!")
                return redirect('/login')
        else:
            print("User not found")
            return redirect('/')
    return render_template("login.html")       
            



@app.route("/home", methods=["GET", "POST"])
def home():
    mcqs = None
    topic=None
    name = request.args.get("username", "User")

    if request.method == "POST":
        topic = request.form["topic"]
        num_questions = request.form["questions"]

        prompt = f"""
            You are an expert educator.

            Generate {num_questions} multiple-choice questions (MCQs) on the topic "{topic}".

            Return the only output in the following JSON format without any explanation:
            
            [
              {{
                "question": "Question text?",
                "options": {{
                  "a": "Option A text",
                  "b": "Option B text",
                  "c": "Option C text",
                  "d": "Option D text"
                }},
                "answer": "b"
              }},
              ...
            ]
            
            Do not include explanations or any text before or after the JSON also do not add Gemini raw output as well.
            """

        # response = model.generate_content(prompt)
        # mcqs = response.text
        # response = model.generate_content(prompt)
        # print(f"Gemini raw output:\n{response.text}\n")
        # try:
        #     mcqs = json.loads(response.text)
        # except json.JSONDecodeError as e:
        #     print(f"Error parsing Gemini JSON: {e}")
        #     mcqs = None 
        response = model.generate_content(prompt)
        raw_output = response.text.strip()
        
        print("========== Gemini Debug ==========")
        print(f"{raw_output}")
        print(f"Length of raw output: {len(raw_output)}")
        print("===================================")
        
        raw_output = raw_output.lstrip("\ufeff").strip()
        
        if not raw_output:
            print("Gemini returned an empty string.")
            
        else:
            try:
                mcqs = json.loads(raw_output)
            except json.JSONDecodeError as e:
                print(f"Error parsing Gemini JSON: {e}")
                mcqs=None
        
        
    return render_template("index.html", name=name, topic=topic, mcqs=mcqs)
    




if __name__ == '__main__':
    app.run(debug=True)
