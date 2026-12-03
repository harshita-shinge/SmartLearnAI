# 🎓 SmartLearn AI

### AI-Based Smart Learning & Personalized Study Assistant

**Learn Smarter · Study Better · Achieve More**

SmartLearn AI is a Python-based learning assistant designed to help students understand study materials, practice through quizzes, monitor their performance, and receive personalized revision recommendations. The project combines Generative AI and Machine Learning in a simple web application.

> **Project type:** College group project  
> **Development target:** 4-day MVP  
> **Status:** In development

---

## 📌 Problem Statement

Students often find it difficult to understand lengthy study materials, identify weak topics, prepare for examinations, and organize their revision schedules. Traditional learning approaches may not adapt to each student's performance and learning needs.

SmartLearn AI aims to provide a more personalized learning experience by combining AI-powered study assistance with performance analysis and revision recommendations.

## 🎯 Objectives

- Provide an AI tutor that explains study concepts in simple language.
- Allow students to upload PDF notes and study materials.
- Generate summaries and key points from uploaded notes.
- Create practice quizzes and evaluate student answers.
- Analyze quiz performance and identify topics that need revision.
- Recommend topics and create personalized study plans.
- Track learning progress through a dashboard.

## ✨ Planned Features

| Feature | Description |
|---|---|
| Student Profile | Save a student's name, email, and selected subjects. |
| Dashboard | Show learning activity, quiz statistics, and navigation. |
| PDF Upload | Upload study notes and extract text from PDF files. |
| AI Tutor | Ask study-related questions and receive explanations. |
| Notes Summarizer | Generate summaries and key points from study material. |
| Smart Quiz Generator | Generate multiple-choice questions from notes. |
| Quiz Evaluation | Check answers and calculate scores. |
| Performance Analytics | View quiz history and performance charts. |
| Weak Topic Detection | Identify topics with lower quiz scores. |
| Personalized Study Planner | Schedule study and revision sessions. |
| Smart Revision Loop | Use quiz results to guide the next revision activities. |

*Features will be implemented incrementally. The final availability of each feature depends on testing and integration.*

## 🧰 Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| Frontend | Streamlit | Interactive web interface and dashboard |
| Styling | CSS | Modern application design |
| Backend | Python | Application logic and module integration |
| Database | SQLite | Student profiles, quiz results, and study plans |
| Generative AI | Google Gemini API | Chat, summaries, explanations, and quiz generation |
| Machine Learning | Scikit-learn | Text retrieval and performance-related analysis |
| Data Processing | Pandas, NumPy | Organize and process data |
| PDF Processing | pypdf | Extract text from PDF notes |
| Visualization | Plotly | Interactive charts and analytics |
| Version Control | Git and GitHub | Source-code management |

## 🏗️ System Architecture

```text
                         STUDENT
                            |
                            v
               STREAMLIT WEB APPLICATION
             Dashboard | Profile | Quiz
             AI Tutor | Notes | Study Plan
                            |
                            v
                     PYTHON BACKEND
                            |
              +-------------+-------------+
              |             |             |
              v             v             v
          GEMINI AI    ML / ANALYSIS   PDF PROCESSING
          Tutor        Scikit-learn    pypdf
          Summaries    Recommendations Text extraction
          Quiz         Topic analysis
              |             |             |
              +-------------+-------------+
                            |
                            v
                     SQLITE DATABASE
                Students | Quiz Results | Study Plans
                            |
                            v
               PERSONALIZED LEARNING OUTPUT
              Explanations | Practice | Revision
                Recommendations | Progress
```

### Modular AI Responsibilities

The project organizes AI-related responsibilities into four Python modules:

- **Tutor module:** Answers questions and explains concepts using available study material.
- **Quiz module:** Generates and evaluates practice questions.
- **Performance module:** Analyzes quiz history and highlights topics for revision.
- **Planner module:** Creates study and revision schedules based on student needs.

These are modular application components, not autonomous multi-agent orchestration.

## 📁 Project Structure

```text
SmartLearnAI/
│
├── app.py
├── database.py
├── requirements.txt
├── .env
├── .gitignore
│
├── modules/
│   ├── tutor.py
│   ├── pdf_processor.py
│   ├── quiz.py
│   ├── performance.py
│   └── planner.py
│
├── data/
│   └── smartlearn.db
│
└── assets/
    └── style.css
```

The SQLite database is created locally by the application. The database file should not be committed to the public repository.

## ⚙️ Requirements

- Python 3.11 (recommended)
- Visual Studio Code or another Python editor
- Git
- Internet connection for Gemini API features
- A Google Gemini API key for Generative AI functionality

## 🚀 Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR-USERNAME/SmartLearnAI.git
cd SmartLearnAI
```

Replace `YOUR-USERNAME` with the GitHub account that owns the repository.

### 2. Create a Virtual Environment

**Windows PowerShell:**

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, run this for the current terminal session and activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure the Gemini API Key

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key_here
```

Replace the placeholder with your own API key. Never commit `.env` or expose your API key in screenshots, source code, or public repositories.

### 5. Run the Application

```bash
streamlit run app.py
```

Open the local address shown in the terminal. Streamlit commonly uses:

```text
http://localhost:8501
```

## 👥 Team Responsibilities

The project is divided into four sequential stages so each member can build on the previous member's working code.

| Member | Responsibility | Main Deliverables |
|---|---|---|
| Member 1 | Frontend and database foundation | `app.py`, `database.py`, dashboard, profile, SQLite setup |
| Member 2 | PDF processing and Generative AI | `pdf_processor.py`, `tutor.py`, PDF upload, summarization, Q&A |
| Member 3 | Quiz and Machine Learning | `quiz.py`, `performance.py`, quiz evaluation, topic analysis |
| Member 4 | Planner, integration, and delivery | `planner.py`, integrated application, testing, documentation, demo |

### Handover Sequence

1. Member 1 creates and tests the dashboard and database foundation.
2. Member 2 adds PDF processing and AI functionality to the same project.
3. Member 3 adds quizzes and performance analysis, using the agreed database structure.
4. Member 4 adds the planner, integrates all modules, tests the application, and prepares the final submission.

Each member should hand over the complete updated project folder, instructions to run it, and evidence of testing.

## 🗓️ Four-Day Development Plan

| Day | Planned Work |
|---|---|
| Day 1 | Environment setup, dashboard, student profile, SQLite database |
| Day 2 | PDF upload, text extraction, Gemini integration, AI tutor, summaries |
| Day 3 | Quiz generation, quiz evaluation, performance analysis, weak-topic recommendations |
| Day 4 | Personalized planner, integration, testing, GitHub, documentation, and demo |

This is a target schedule for a minimum viable college-project demonstration. Advanced features and production-level reliability may require additional time.

## 🧠 Smart Revision Loop

The project's key differentiator is the **Smart Revision Loop**:

1. A student attempts a quiz.
2. The application records the score by topic.
3. The application identifies topics that may need more practice.
4. The system recommends revision material or practice questions.
5. The planner schedules another revision session.
6. Later quiz results can be compared to monitor improvement.

Recommendations should be based on recorded quiz data and clearly explained rules. They should not be presented as a guaranteed prediction of academic performance.

## 🔐 Security and Data Notes

- Keep API keys in environment variables or deployment secrets.
- Never upload `.env`, credentials, or private student information to GitHub.
- Do not commit the local SQLite database containing student data.
- Use test or sample student data for demonstrations.
- Validate uploaded files and handle empty or unreadable PDFs.
- Review AI-generated content before relying on it for exam preparation.

## 📦 Expected Deliverables

- Working SmartLearn AI web application
- Source code hosted on GitHub
- PDF upload and AI study assistance
- Quiz and performance-analysis modules
- Personalized study planner and recommendations
- Project report and presentation
- Screenshots and demonstration video

## 🔮 Future Enhancements

- More advanced adaptive learning models
- Spaced-repetition scheduling
- Support for additional document formats
- More detailed student progress reports
- Persistent cloud database for multi-user deployment
- Improved authentication and role-based access
- Expanded language support

## 🤝 Contribution

Contributions from all four team members are organized by module. Before changing shared files or database fields, coordinate with the team and test that existing features continue to work.

## 📄 License

A license has not yet been selected. Add a license file before distributing or reusing this project publicly.

---

**SmartLearn AI — Learn Smarter. Study Better. Achieve More.**