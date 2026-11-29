# CivicVoice

**A Voice-First Multilingual Civic Grievance Registration Prototype**

Built for the **Scaler × Wispr Flow – Build for Bharat Hackathon (Round 2)**.

## 1. About the Project

CivicVoice is a voice-first civic grievance registration prototype designed to make reporting everyday neighbourhood problems easier and more accessible.

Instead of filling out complicated forms, citizens can describe their civic issues using their voice or by typing. The application supports Telugu, Hindi and Indian English, identifies the complaint category, provides a spoken review and generates a reference ID after registration.

The goal is to make civic issue reporting simpler for people who may find traditional text-based complaint systems difficult to use.

## 2. Problem Statement

Many citizens face difficulties reporting local civic problems such as:

- Garbage accumulation
- Water supply issues
- Damaged roads and potholes
- Drainage problems
- Streetlight failures
- Electricity issues
- Public sanitation problems

Traditional complaint systems may require users to navigate complicated forms or communicate in a language they are not comfortable with.

CivicVoice explores a simpler, multilingual and voice-first approach.

## 3. Key Features

- **Voice-based complaint input:** Describe civic issues using the microphone.
- **Multilingual support:** Telugu (`te-IN`), Hindi (`hi-IN`) and Indian English (`en-IN`).
- **Speech-to-text:** Converts spoken complaints into editable text using the browser Web Speech API.
- **Text input:** Users can type complaints if microphone input is unavailable.
- **Automatic category detection:** Identifies complaint categories using keyword-based classification.
- **Complaint review:** Allows users to review and edit complaint details before submission.
- **Multilingual voice output:** Reads complaint reviews and confirmation messages using Edge TTS voices.
- **Location entry:** Users can enter an area, street or landmark and use voice input for location.
- **Complaint registration:** Stores demo complaints in an SQLite database.
- **Reference ID generation:** Generates a unique complaint reference ID.
- **Complaint tracking:** Allows users to retrieve their registered demo complaint using the reference ID.

## 4. Supported Languages

| Language | Recognition Locale | Voice Output |
|---|---|---|
| Telugu | `te-IN` | `te-IN-ShrutiNeural` |
| Hindi | `hi-IN` | `hi-IN-SwaraNeural` |
| English (India) | `en-IN` | `en-IN-NeerjaNeural` |

Speech recognition depends on browser and device support. Voice output uses Edge TTS and requires an internet connection.

## 5. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend development |
| Flask | Web application framework |
| HTML | Application structure |
| CSS | User interface styling |
| JavaScript | Frontend functionality |
| Web Speech API | Browser-based speech recognition |
| Edge TTS | Multilingual speech output |
| SQLite | Demo complaint storage |

## 6. Complaint Categories

CivicVoice supports keyword-based identification of the following civic issues:

1. Water supply
2. Garbage collection
3. Road damage
4. Drainage
5. Streetlights
6. Electricity
7. Sanitation
8. Stray animals
9. Traffic
10. Noise
11. Trees
12. Public facilities
13. Flooding
14. Encroachment
15. Other issues

**Note:** Category detection is a lightweight keyword-based baseline. It is not a trained machine learning or AI model.

## 7. Project Workflow

1. Open the CivicVoice application.
2. Select Telugu, Hindi or English.
3. Speak a civic complaint using the microphone or enter it manually.
4. Review and edit the recognized complaint.
5. Identify the complaint category.
6. Enter the location of the issue.
7. Review the complaint details and listen to the spoken confirmation.
8. Confirm and register the complaint.
9. Receive a generated reference ID.
10. Track the complaint using the reference ID.

## 8. Suggested Demo Complaints

**English:**

"Garbage has not been collected on our street for three days."

**Telugu:**

"మా వీధిలో మూడు రోజులుగా చెత్త తీసుకెళ్లడం లేదు."

**Hindi:**

"हमारी गली में तीन दिनों से कचरा नहीं उठाया गया है।"

Users can also type these complaints if speech recognition is unavailable.

## 9. Installation and Setup

### Requirements

- Python 3.10 or above
- Google Chrome or Microsoft Edge recommended
- Internet connection for browser speech recognition services and Edge TTS voice output

### Step 1: Clone the repository

```bash
git clone https://github.com/AkhilaAtelli/CivicVoice.git
cd CivicVoice
```


### Step 2: Create a virtual environment

```bash
python -m venv .venv
```

### Step 3: Activate the environment

**Windows:**

```bash
.\.venv\Scripts\Activate.ps1
```

**macOS/Linux:**

```bash
source .venv/bin/activate
```

### Step 4: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Run the application

```bash
python app.py
```

### Step 6: Open the application

Open the following address in your browser:

```text
http://127.0.0.1:8000/
```

Allow microphone access when prompted.

## 10. Run Using Docker

### Prerequisites
- Docker Desktop installed and running.

### Steps

1. Clone the repository:

```bash
git clone https://github.com/AkhilaAtelli/CivicVoice.git
cd CivicVoice
```

2. Build and start CivicVoice:

```bash
docker compose up --build
```

3. Open the application in your browser:

```text
http://localhost:8000
```

4. Stop the application:

```bash
docker compose down
```

Docker automatically installs the required Python dependencies using the provided Dockerfile and requirements.txt.

## 11. Important Prototype Limitations

CivicVoice is currently a working demonstration prototype.

- Complaints are stored locally in an SQLite database.
- Complaints are not forwarded to GHMC or any government department.
- The application does not provide real government complaint registration or resolution.
- Category identification uses keyword matching rather than a trained AI model.
- Speech recognition depends on browser, device, language and speech-service availability.
- Recognition accuracy may vary depending on accent, pronunciation and background noise.
- Edge TTS requires an internet connection.
- Users should review the recognized complaint before confirming submission.

## 12. Future Enhancements

- Integration with official municipal grievance portals and APIs.
- AI-based complaint classification and improved multilingual understanding.
- Real-time complaint status updates.
- GPS-based location detection.
- SMS and WhatsApp notifications.
- Administrative dashboard for complaint management.
- Deployment on a public cloud platform.
- Support for additional Indian languages.

## 13. Project Impact

CivicVoice aims to:

- Make civic grievance reporting more accessible.
- Reduce language barriers.
- Help users who are uncomfortable typing long complaints.
- Simplify the complaint registration process.
- Encourage citizens to report neighbourhood problems.

## 14. Repository Guidelines

- Keep the repository public for hackathon judging.
- Do not upload passwords, API keys or confidential information.
- Do not commit personal information or a real complaints database.
- Include screenshots or a short demonstration video if useful.
- Ensure the installation instructions are tested before submission.

## 15. Conclusion

CivicVoice demonstrates how voice technology and multilingual interaction can simplify civic grievance reporting.

By allowing citizens to report neighbourhood problems naturally in their preferred language, the prototype explores a more accessible approach to civic engagement.

**Your Voice. Your Neighbourhood. Your CivicVoice.**
