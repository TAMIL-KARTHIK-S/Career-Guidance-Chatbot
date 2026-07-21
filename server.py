import os
from dotenv import load_dotenv
import google.generativeai as genai
from flask import Flask, request, jsonify
import mysql.connector
from flask_cors import CORS
import bcrypt
from flask import Flask, render_template
from flask import redirect, url_for
from flask import send_from_directory

app = Flask(__name__)

@app.route("/engineering.css")
def engineering_css():
    return send_from_directory(".", "engineering.css")


@app.route("/doctor.css")
def doctor_css():
    return send_from_directory(".", "doctor.css")


@app.route("/commerce.css")
def commerce_css():
    return send_from_directory(".", "commerce.css")


@app.route("/law.css")
def law_css():
    return send_from_directory(".", "law.css")

@app.route("/917560-removebg-preview.png")
def engineering_image():
    return send_from_directory(".", "917560-removebg-preview.png")


@app.route("/3304567-removebg-preview.png")
def doctor_image():
    return send_from_directory(".", "3304567-removebg-preview.png")


@app.route("/1208147-removebg-preview.png")
def law_image():
    return send_from_directory(".", "1208147-removebg-preview.png")


@app.route("/57589-removebg-preview.png")
def commerce_image():
    return send_from_directory(".", "57589-removebg-preview.png")


@app.route("/ICON.png")
def icon():
    return send_from_directory(".", "ICON.png")

@app.route("/styles.css")
def styles():
    return send_from_directory(".", "styles.css")

@app.route("/")
def home():
    return send_from_directory(".", "index.html")

@app.route("/login")
def login_page():
    return render_template("login.html")   # login.html is inside templates

@app.route("/engineering")
def engineering():
    return send_from_directory(".", "engineering.html")

@app.route("/doctor")
def doctor():
    return send_from_directory(".", "doctor.html")

@app.route("/law")
def law():
    return send_from_directory(".", "law.html")

@app.route("/commerce")
def commerce():
    return send_from_directory(".", "commerce.html")

@app.route('/chatbot.html')
def chatbot_ui():
    return render_template('chatbot.html')  

# Configure CORS
CORS(app, resources={
    r"/*": {
        "origins": "*",
        "methods": ["GET", "POST"],
        "allow_headers": ["Content-Type", "Authorization"]  
    }
})

# Load environment variables
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Google Gemini API Key is missing. Set GEMINI_API_KEY in .env file.")

# Configure Google Gemini AI
genai.configure(api_key=api_key)
print("Available Models:")
for m in genai.list_models():
    if "generateContent" in m.supported_generation_methods:
        print(m.name)
model = genai.GenerativeModel("gemini-pro-latest")

# Database connection function
def connect_db():
    """Establish a connection to the MySQL database."""
    try:
        return mysql.connector.connect(
            host="localhost",
            user="root",
            password="skcet0520f",
            database="bit_hack",
            port=3305
        )
    except mysql.connector.Error as err:
        print("Database Error:", err)
        return None

# ------------------ Authentication Routes ------------------
@app.route("/register", methods=["POST"])
def register():
    """Handle user registration with password hashing"""
    data = request.json  # Use request.json for JSON data

    email = data.get("email")
    password = data.get("password")

    if not email or not password:
        return jsonify({"error": "Missing email or password"}), 400

    try:
        hashed_pw = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

        conn = connect_db()
        if conn is None:
            return jsonify({"error": "Database connection failed"}), 500

        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO users (email, password_hash) VALUES (%s, %s)",
            (email, hashed_pw.decode('utf-8'))
        )
        user_id = cursor.lastrowid
        print("Stored Hash:", hashed_pw.decode('utf-8'))
        print("Password Entered:", password)

        conn.commit()
        cursor.close()
        conn.close()

        # Send JSON response instead of redirecting in Flask
        return jsonify({
        "success": True,
        "message": "User registered successfully",
        "user_id": user_id
        }), 201

    except mysql.connector.IntegrityError:
        return jsonify({"error": "Email already exists"}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        if 'cursor' in locals(): cursor.close()
        if 'conn' in locals(): conn.close()
@app.route("/script.html")
def script_page():
    return render_template("script.html")  # Flask serves it from templates/

# ✅ Route for script.html (Ensure function name is unique)
@app.route("/script")
def script():
    return render_template("script.html")  # Ensure script.html is inside templates/

@app.route("/login", methods=["POST"])
def login():
    """Authenticate users and return session data"""
    try:
        data = request.json
        email = data.get("email")
        password = data.get("password")

        if not email or not password:
            return jsonify({"error": "Email and password are required"}), 400

        conn = connect_db()
        if conn is None:
            return jsonify({"error": "Database connection failed"}), 500

        cursor = conn.cursor(dictionary=True, buffered=True)
        cursor.execute("SELECT id, password_hash FROM users WHERE email = %s", (email,))
        user = cursor.fetchone()

        if not user:
            return jsonify({"error": "Invalid credentials"}), 401

        print("Stored Hash:", user["password_hash"])  # Retrieved hash from DB
        print("Entered Password:", password)  # Password user entered
        print("Encoded Password:", password.encode('utf-8'))
        print("Password Match:", bcrypt.checkpw(password.encode('utf-8'), user["password_hash"].encode('utf-8')))

        # ✅ Use bcrypt correctly
        if bcrypt.checkpw(password.encode('utf-8'), user["password_hash"].encode('utf-8')):
            print("Login Successful!")
            return jsonify({"success": True, "user_id": user["id"]})  # ✅ Send user_id instead of redirect

        return jsonify({"error": "Invalid credentials"}), 401

    except Exception as e:
        print(f"Login Error: {str(e)}")  
        return jsonify({"error": "Internal server error"}), 500

    finally:
        if 'cursor' in locals() and cursor:
            cursor.close()
        if 'conn' in locals() and conn:
            conn.close()



@app.route("/check_profile/<int:user_id>")
def check_profile(user_id):
    """Check if user has completed their profile"""
    try:
        conn = connect_db()
        if conn is None:
            return jsonify({"error": "Database connection failed"}), 500
            
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM students WHERE user_id = %s", (user_id,))
        exists = cursor.fetchone() is not None
        return jsonify({"hasProfile": exists})
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        if 'cursor' in locals(): cursor.close()
        if 'conn' in locals(): conn.close()

# ------------------ Modified Existing Routes ------------------

@app.route("/api/user/<int:user_id>")
def get_user(user_id):
    try:
        conn = connect_db()
        if not conn:
            return jsonify({"error": "Database connection failed"}), 500
            
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT students.*, users.email 
            FROM students 
            JOIN users ON students.user_id = users.id 
            WHERE students.user_id = %s
        """, (user_id,))
        
        user_data = cursor.fetchone()
        if not user_data:
            return jsonify({"error": "User not found"}), 404
            
        return jsonify(user_data)
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        if 'cursor' in locals(): cursor.close()
        if 'conn' in locals(): conn.close()
        
@app.route("/submit", methods=["POST"]) 
def submit():
    """Save profile data with user association"""
    data = request.json
    print("Received Data:", data)  # Debugging

    if not data.get('user_id'):
        return jsonify({"error": "Unauthorized"}), 401

    try:
        conn = connect_db()
        if conn is None:
            print("Database connection failed!")  # Debugging
            return jsonify({"error": "Database connection failed"}), 500
            
        cursor = conn.cursor()

        # Check for existing profile
        cursor.execute("SELECT id FROM students WHERE user_id = %s", (data['user_id'],))
        result = cursor.fetchone()
        print("Existing Profile Check:", result)  # Debugging

        if result:
            sql = '''
                UPDATE students SET 
                name=%s, email=%s, highest_qualification=%s, field_of_study=%s, 
                known_skills=%s, career_interests=%s, expected_salary=%s, 
                preferred_job_location=%s, strengths=%s, long_term_goals=%s
                WHERE user_id=%s
            '''
            values = (
                data["name"], data["email"], data["highest_qualification"],
                data["field_of_study"], data["known_skills"], data["career_interests"],
                data["expected_salary"], data["preferred_job_location"],
                data["strengths"], data["long_term_goals"], data["user_id"]
            )
            cursor.execute(sql, values)
            conn.commit()
            message = "Profile updated successfully!"
        else:
            # Insert new profile
            sql = '''
                INSERT INTO students (
                    name, email, highest_qualification, field_of_study, known_skills,
                    career_interests, expected_salary, preferred_job_location,
                    strengths, long_term_goals, user_id
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            '''
            values = (
                data["name"], data["email"], data["highest_qualification"],
                data["field_of_study"], data["known_skills"], data["career_interests"],
                data["expected_salary"], data["preferred_job_location"],
                data["strengths"], data["long_term_goals"], data["user_id"]
            )

            try:
                cursor.execute(sql, values)
                conn.commit()
                print("SQL Query Executed Successfully")  # Debugging
                message = "Profile created successfully!"
            except Exception as e:
                conn.rollback()
                print(f"SQL Error: {str(e)}")  # Debugging
                return jsonify({"error": "Database error", "details": str(e)}), 500

        # Generate career analysis safely
        try:
            career_advice = analyze_career_path(data)
        except Exception as e:
            print(f"Career Analysis Error: {str(e)}")  # Debugging
            career_advice = "Could not generate career summary. Please try asking questions directly."

        return jsonify({
            "message": message,
            "career_advice": career_advice,
            "redirect": "/chatbot.html"  # ✅ Directly redirect to chatbot.html
        }), 201

    except Exception as e:
        print(f"Server Error: {str(e)}")  # Debugging
        return jsonify({"error": str(e)}), 500
    finally:
        if 'cursor' in locals(): cursor.close()
        if 'conn' in locals(): conn.close()


@app.route("/career_summary", methods=["POST"])
def career_summary():
    """Generate career summary with user context"""
    data = request.json
    try:
        conn = connect_db()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT * FROM students 
            WHERE user_id = %s
        """, (data['user_id'],))
        student_data = cursor.fetchone()
        
        if not student_data:
            return jsonify({"error": "Profile not found"}), 404
            
        career_summary = analyze_career_path(student_data)
        return jsonify({"summary": career_summary})
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        if 'cursor' in locals(): cursor.close()
        if 'conn' in locals(): conn.close()

@app.route("/chatbot", methods=["POST"])
def chatbot():
    """Handle chatbot requests with user context"""
    data = request.json
    email = data.get("email")  
    user_message = data.get("message", "").strip()

    print("Received Data:", data)

    if not email:
        print("Error: Email missing")
        return jsonify({"response": "Email is missing or invalid."}), 401

    try:
        conn = connect_db()
        cursor = conn.cursor(dictionary=True)

        # Fetch user_id from users table
        cursor.execute("SELECT id FROM users WHERE email = %s", (email,))
        user = cursor.fetchone()

        if not user:
            print("Error: No user found with this email")
            return jsonify({"response": "User not found."}), 404

        user_id = user["id"]
        print(f"Fetched user_id: {user_id}")

        # Fetch user profile data from students table
        cursor.execute("""
            SELECT s.*, u.email 
            FROM students s
            JOIN users u ON s.user_id = u.id
            WHERE s.user_id = %s
        """, (user_id,))
        user_data = cursor.fetchone()

        if not user_data:
            return jsonify({
                "response": "No student profile found. Please complete your profile first."
            }), 404

        prompt = f"""
        You are DESTINY, a career guidance chatbot.

        Student Profile:
        Name: {user_data['name']}
        Highest Qualification: {user_data['highest_qualification']}
        Field of Study: {user_data['field_of_study']}
        Known Skills: {user_data['known_skills']}
        Career Interests: {user_data['career_interests']}
        Expected Salary: {user_data['expected_salary']}
        Preferred Job Location: {user_data['preferred_job_location']}
        Strengths: {user_data['strengths']}
        Long Term Goals: {user_data['long_term_goals']}

        User Question:
        {user_message}

        Answer the user's question naturally based on the profile.
        If the question is general, answer it normally.
        """

        response = model.generate_content(prompt)

        return jsonify({
            "response": response.text
        })
        # AI Processing...
        return jsonify({
            "response": "AI response here",
            "user_id": user_id,
            "user_data": user_data
        })

    except Exception as e:
        print("Server Error:", str(e))
        return jsonify({"response": f"Error: {str(e)}"}), 500

    finally:
        if 'cursor' in locals(): cursor.close()
        if 'conn' in locals(): conn.close()


# ------------------ Helper Functions ------------------
def analyze_career_path(student_data):
    """Generate career advice using Gemini AI"""
    prompt = f"""
    Analyze this student profile and provide career recommendations:
    {student_data}
    Focus on matching skills to industries. Keep response under 100 words.
    """
    try:
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        return f"Career analysis error: {str(e)}"

if __name__ == "__main__":
    app.run(debug=True, port=5001)