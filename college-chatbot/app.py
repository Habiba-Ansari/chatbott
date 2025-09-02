from flask import Flask, render_template, request, jsonify
import datetime
import random
import webbrowser
import threading
import time
import os

app = Flask(__name__)

class CollegeChatbot:
    def __init__(self):
        self.name = "RUIA College Bot"
        self.college_name = "RUIA College"
        self.college_website = "https://www.ruiacollege.edu/"
        
        self.responses = {
            "greeting": [
                f"Hello! Welcome to {self.college_name}! How can I help you today?",
                f"Hi there! I'm your assistant for {self.college_name}. What can I help you with?",
                f"Namaste! Welcome to {self.college_name}. How can I assist you today?"
            ],
            "farewell": [
                "Goodbye! Have a great day!",
                "See you later! Feel free to come back if you have more questions.",
                "Bye! Take care and good luck with your studies!"
            ],
            "thanks": [
                "You're welcome!",
                "Happy to help!",
                "Anytime! That's what I'm here for."
            ],
            "default": [
                "I'm not sure I understand. Could you rephrase that?",
                "I don't have information about that yet. Try asking something else.",
                "That's an interesting question. Let me connect you with a human representative for that query."
            ]
        }
        
        # Question patterns mapped to responses
        self.question_patterns = {
            # College Information
            "college_name": {
                "patterns": ["college name", "name of college", "what is this college", "which college"],
                "response": f"Our college is called {self.college_name}."
            },
            "college_website": {
                "patterns": ["website", "college website", "online portal", "web address", "url"],
                "response": f"You can visit our official website at {self.college_website}"
            },
            "college_address": {
                "patterns": ["address", "location", "where is college", "how to reach", "directions", 
                            "college address", "where are you located", "place", "where is uia"],
                "response": "RUIA College is located at 123 College Road, Matunga, Mumbai, Maharashtra 400019, India."
            },
            "established": {
                "patterns": ["established", "when founded", "year of establishment", "started", "founded"],
                "response": "RUIA College was established in 1937."
            },
            "naac_score": {
                "patterns": ["naac", "naac score", "accreditation", "grade", "rating"],
                "response": "Our college has been accredited with an 'A' grade by NAAC."
            },
            "principal_name": {
                "patterns": ["principal", "principal name", "who is principal", "college head", "director"],
                "response": "The current principal of RUIA College is Dr. Anil Karnik."
            },
            "contact_number": {
                "patterns": ["contact", "phone", "number", "call", "telephone", "contact number"],
                "response": "You can contact the college office at +91-22-2414-1234 during office hours."
            },
            "email": {
                "patterns": ["email", "email address", "mail", "e-mail"],
                "response": "The general inquiry email is info@ruiacollege.edu."
            },
            
            # Academic Information
            "courses": {
                "patterns": ["courses", "programs", "degrees", "what courses", "study options", "offerings"],
                "response": "We offer undergraduate and postgraduate courses in Arts, Science, Commerce, Management Studies, and Information Technology."
            },
            "popular_courses": {
                "patterns": ["popular courses", "best courses", "in demand", "most sought", "top programs"],
                "response": "Some of our popular courses include B.Com, B.Sc. IT, BMS, B.A.F, and B.M.M."
            },
            "departments": {
                "patterns": ["departments", "faculties", "schools", "divisions"],
                "response": "We have departments for Commerce, Arts, Science, IT, Management Studies, and many more."
            },
            "syllabus": {
                "patterns": ["syllabus", "curriculum", "course content", "subjects", "topics"],
                "response": "You can find the detailed syllabus for each course on our college website under the 'Academics' section."
            },
            "exam_schedule": {
                "patterns": ["exam schedule", "exam dates", "when exams", "exam timetable", "exam routine"],
                "response": "Exam schedules are published on the college notice board and website approximately one month before exams."
            },
            "exam_pattern": {
                "patterns": ["exam pattern", "exam format", "exam structure", "how exams conducted"],
                "response": "Exams typically consist of written papers, practicals (where applicable), and internal assessments."
            },
            "atkt": {
                "patterns": ["atkt", "backlog", "failed subjects", "reappear", "supplementary"],
                "response": "ATKT (Allowed To Keep Term) rules allow students to proceed to the next year with a maximum of 2 backlog subjects."
            },
            "revaluation": {
                "patterns": ["revaluation", "recheck", "review paper", "rechecking"],
                "response": "Revaluation of answer sheets is possible by applying within 15 days of result declaration."
            },
            
            # Admission Information
            "admission": {
                "patterns": ["admission", "admission start", "when admission", "admission dates"],
                "response": "Admissions typically begin in May-June each year. Check our website for exact dates."
            },
            "admission_process": {
                "patterns": ["admission process", "how to apply", "application process", "admission procedure"],
                "response": "The admission process involves online application, document verification, and fee payment."
            },
            "admission_requirements": {
                "patterns": ["admission requirements", "eligibility", "criteria", "qualification"],
                "response": "Admission requirements include passing 12th standard with minimum required percentage, depending on the course."
            },
            "admission_documents": {
                "patterns": ["documents", "required documents", "papers needed", "what documents"],
                "response": "Required documents include: 10th & 12th marksheets, transfer certificate, migration certificate, identity proof, and passport photos."
            },
            "entrance_exam": {
                "patterns": ["entrance exam", "entrance test", "admission test", "cet"],
                "response": "Most courses don't require entrance exams, but admission is based on 12th standard marks."
            },
            "cutoff": {
                "patterns": ["cutoff", "cut off", "minimum marks", "required percentage"],
                "response": "Cutoff percentages vary each year based on applications received. Generally, it ranges from 75-90% for popular courses."
            },
            "fees_structure": {
                "patterns": ["fees", "fee structure", "tuition", "cost", "how much fees"],
                "response": "Fee structure varies by course. You can find detailed fee information on our website or at the admission office."
            },
            "fees_payment": {
                "patterns": ["fee payment", "how to pay", "payment methods", "pay fees"],
                "response": "Fees can be paid online through our portal or via demand draft at the college office."
            },
            "installment": {
                "patterns": ["installment", "emi", "pay in parts", "installment payment"],
                "response": "Fee payment in installments may be available for deserving students. Contact the accounts office for details."
            },
            "scholarship": {
                "patterns": ["scholarship", "financial aid", "fee concession", "grant"],
                "response": "Various scholarships are available for meritorious and economically disadvantaged students. Check with the scholarship cell."
            },
            
            # Campus Facilities
            "library": {
                "patterns": ["library", "library timing", "library hours", "reading room"],
                "response": "The college library is open from 8:00 AM to 6:00 PM on weekdays and 9:00 AM to 1:00 PM on Saturdays."
            },
            "canteen": {
                "patterns": ["canteen", "canteen timing", "food", "mess", "eating place"],
                "response": "The college canteen is open from 8:00 AM to 5:00 PM and serves affordable meals and snacks."
            },
            "cafeteria": {
                "patterns": ["cafeteria", "snacks", "coffee", "tea"],
                "response": "We have a cafeteria serving snacks and beverages near the main building."
            },
            "computer_lab": {
                "patterns": ["computer lab", "lab", "computer", "systems", "practical lab"],
                "response": "Our computer labs are equipped with latest systems and are available from 9:00 AM to 5:00 PM."
            },
            "sports_facilities": {
                "patterns": ["sports", "sports facilities", "games", "playground", "sports ground"],
                "response": "We have facilities for cricket, football, basketball, table tennis, and indoor games."
            },
            "gym": {
                "patterns": ["gym", "gymnasium", "exercise", "workout"],
                "response": "The college has a well-equipped gymnasium open to students from 7:00 AM to 7:00 PM."
            },
            "auditorium": {
                "patterns": ["auditorium", "hall", "function hall", "event space"],
                "response": "Our auditorium has a capacity of 500 people and hosts various events throughout the year. you can visit the Auditorium on the main building third floor"
            },
            "classroom": {
                "patterns": ["classroom", "classes", "lecture hall", "teaching rooms"],
                "response": "Classrooms are equipped with projectors and smart boards for interactive learning."
            },
            
            # Student Life
            "id_card": {
                "patterns": ["id card", "identity card", "college id", "student card"],
                "response": "Student ID cards are issued during the first month of college. Report to the admin office if lost."
            },
            "clubs": {
                "patterns": ["clubs", "student clubs", "activities", "extracurricular"],
                "response": "We have various clubs including RSS, NCC, Natyalay, Reading Club, and Finearts."
            },
            "events": {
                "patterns": ["events", "college events", "fest", "festival", "functions"],
                "response": "College events include annual fest 'Arohan', Monsoon Sports, Annual Day, Sari Day, Traditional Day and DJ Night."
            },
            "ncc": {
                "patterns": ["ncc", "national cadet corps"],
                "response": "We have an active NCC unit for students interested in joining."
            },
            "nss": {
                "patterns": ["nss", "national service scheme"],
                "response": "The NSS (National Service Scheme) unit organizes various social service activities. Visit the Ncc Office on second floor main building"
            },
            "placement": {
                "patterns": ["placement", "jobs", "recruitment", "campus placement", "career"],
                "response": "No we dont have a placement cell."
            },
            "internship": {
                "patterns": ["internship", "training", "industrial training", "practical training"],
                "response": "The college assists students in finding internships through our industry connections."
            },
            "attendance": {
                "patterns": ["attendance", "presence", "absent", "leave"],
                "response": "Minimum 75% attendance is required to appear for exams. Medical leave is considered with proper documentation."
            },
            
            # Location & Transportation
            "nearest_station": {
                "patterns": ["nearest station", "railway station", "train station", "local train"],
                "response": "The nearest railway station is Matunga Station (Central Line), about 1 km from college."
            },
            "landmark": {
                "patterns": ["landmark", "nearby", "famous place", "how to identify"],
                "response": "The college is near Matunga Circle, opposite to Five Gardens."
            },
            "bus_routes": {
                "patterns": ["bus", "bus routes", "bus numbers", "public transport"],
                "response": "Buses 351, 352, and 357 stop near the college. Many other buses serve the Matunga area."
            },
            "parking": {
                "patterns": ["parking", "vehicle parking", "car parking", "bike parking"],
                "response": "Limited parking is available for students and staff with valid parking permits."
            },
            
            # Miscellaneous
            "timing": {
                "patterns": ["timing", "college timing", "college hours", "when college", "opening time"],
                "response": "College hours are typically from 7:30 AM to 4:00 PM, but may vary for different courses."
            },
            "holidays": {
                "patterns": ["holidays", "vacation", "break", "college closed"],
                "response": "Holiday list is published at the beginning of the academic year and is available on the notice board."
            },
            "ragging": {
                "patterns": ["ragging", "bullying", "harassment"],
                "response": "RUIA College has a strict anti-ragging policy. Any incidents can be reported to the anti-ragging committee."
            },
            "women_cell": {
                "patterns": ["women cell", "women development", "ladies cell", "female students"],
                "response": "The Women's Development Cell addresses issues related to female students and promotes gender sensitivity."
            },
            "grievance": {
                "patterns": ["grievance", "complaint", "problem", "issue", "redressal"],
                "response": "The Grievance Redressal Committee addresses student complaints and concerns."
            },
            "alumni": {
                "patterns": ["alumni", "ex students", "passed out", "former students"],
                "response": "Our alumni network is strong with many successful graduates. Alumni meets are held annually."
            },
            "website_features": {
                "patterns": ["website features", "what on website", "online services"],
                "response": "Our website provides information about courses, faculty, events, results, and important notices."
            },
            "social_media": {
                "patterns": ["social media", "facebook", "instagram", "twitter", "social networks"],
                "response": "You can follow us on Instagram, Facebook, and Twitter @ruiacollege for updates."
            },
        }

    def respond(self, user_input):
        user_input = user_input.lower()
        
        # Check for greetings
        if any(word in user_input for word in ["hi", "hello", "hey", "namaste", "hola"]):
            return random.choice(self.responses["greeting"])
        
        # Check for farewell
        elif any(word in user_input for word in ["bye", "goodbye", "see you", "ciao"]):
            return random.choice(self.responses["farewell"])
        
        # Check for thanks
        elif any(word in user_input for word in ["thank", "thanks", "appreciate", "dhanyavad"]):
            return random.choice(self.responses["thanks"])
        
        # Check for time/date questions
        elif "time" in user_input or "current time" in user_input:
            return f"The current time is {datetime.datetime.now().strftime('%H:%M')}"
        
        elif "day" in user_input or "date" in user_input or "today" in user_input:
            return f"Today is {datetime.datetime.now().strftime('%A, %B %d, %Y')}"
        
        # Check all question patterns
        for key, data in self.question_patterns.items():
            for pattern in data["patterns"]:
                if pattern in user_input:
                    return data["response"]
        
        # Default response if no pattern matches
        return random.choice(self.responses["default"])

# Initialize the chatbot
chatbot = CollegeChatbot()

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/ask', methods=['POST'])
def ask():
    user_input = request.form['message']
    response = chatbot.respond(user_input)
    return jsonify({'response': response})

def open_browser():
    # Wait a moment for the server to start
    time.sleep(1.5)
    
    # Try different ways to open the browser
    try:
        # Try to open Chrome directly
        chrome_path = None
        
        # Check common Chrome installation paths
        possible_paths = [
            "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
            "C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe",
            os.path.expanduser("~\\AppData\\Local\\Google\\Chrome\\Application\\chrome.exe")
        ]
        
        for path in possible_paths:
            if os.path.exists(path):
                chrome_path = path
                break
                
        if chrome_path:
            webbrowser.register('chrome', None, webbrowser.BackgroundBrowser(chrome_path))
            webbrowser.get('chrome').open('http://127.0.0.1:5000')
        else:
            # Fallback to default browser
            webbrowser.open('http://127.0.0.1:5000')
            
    except Exception as e:
        print(f"Could not open browser automatically: {e}")
        print("Please manually open http://127.0.0.1:5000 in your browser")

if __name__ == '__main__':
    # Open browser automatically when the server starts
    threading.Thread(target=open_browser).start()
    app.run(debug=True)