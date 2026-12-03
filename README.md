# 🎓 Learnova AI

### AI-Based Smart Learning & Personalized Study Assistant

<p align="center">

**"You bring the curiosity. Learnova AI brings the intelligence."**

</p>

---

## 🌟 About the Project

**Learnova AI** is an AI-powered personalized learning assistant designed to make studying smarter, easier, and more effective.

It helps students understand complex concepts, explore study materials, practice through AI-generated quizzes, analyze their performance, and receive personalized revision recommendations.

By combining **Generative AI and Machine Learning**, Learnova AI aims to create an interactive learning environment that adapts to students' learning needs and academic performance.

> 🎯 **Project Type:** College Group Project  
> 🚀 **Development Target:** 4-Day MVP  
> 🛠️ **Project Status:** In Development

---

## 📌 Problem Statement

Students often struggle with lengthy study materials, understanding complex concepts, identifying weak topics, and managing their revision schedules.

Traditional learning approaches may not adapt to individual learning needs and academic performance.

Learnova AI aims to address these challenges through AI-powered study assistance, intelligent practice, performance analysis, and personalized revision recommendations.

## 🎯 Project Objectives

- Develop an AI tutor that explains concepts in simple language.
- Allow students to upload PDF notes and study materials.
- Generate summaries and important points from study materials.
- Create interactive quizzes and evaluate student answers.
- Analyze performance and identify weak topics.
- Recommend topics that require additional practice.
- Generate personalized study and revision plans.
- Track learning progress through an interactive dashboard.

---

## ✨ Key Features

| Feature | Description |
|---|---|
| 👤 Student Profile | Manage student information and selected subjects. |
| 📊 Dashboard | Display learning activity, quiz statistics, and progress. |
| 📄 PDF Upload | Upload study materials and extract PDF text. |
| 🤖 AI Tutor | Ask questions and receive AI-powered explanations. |
| 📝 Notes Summarizer | Generate summaries and important points. |
| 🧠 Smart Quiz Generator | Generate MCQs from uploaded study materials. |
| ✅ Quiz Evaluation | Evaluate answers and calculate scores. |
| 📈 Performance Analytics | Visualize quiz history and performance. |
| 🎯 Weak Topic Detection | Identify topics requiring improvement. |
| 📅 Personalized Study Planner | Organize study and revision sessions. |
| 🔄 Smart Revision Loop | Recommend revision activities based on quiz performance. |

*Features will be implemented incrementally based on development, testing, and integration.*

---

## 🧰 Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| Frontend | Streamlit | Interactive web interface |
| Styling | CSS | User interface design |
| Backend | Python | Application logic |
| Database | SQLite | Store profiles, quiz results, and study plans |
| Generative AI | Google Gemini API | AI tutor, summaries, and quiz generation |
| Machine Learning | Scikit-learn | Text retrieval and performance analysis |
| Data Processing | Pandas, NumPy | Data organization and processing |
| PDF Processing | pypdf | Extract text from PDF files |
| Visualization | Plotly | Interactive charts and analytics |
| Version Control | Git and GitHub | Source-code management |

---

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
          Summaries    Recommendations Text Extraction
          Quiz         Topic Analysis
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

### 🧩 Modular AI Responsibilities

The project is organized into four major Python modules:

- **Tutor Module:** Answers student questions and explains concepts using available study materials.
- **Quiz Module:** Generates and evaluates practice questions.
- **Performance Module:** Analyzes quiz history and identifies topics requiring revision.
- **Planner Module:** Creates study and revision schedules based on student needs.

These are modular application components, not autonomous multi-agent orchestration.

---

## 📁 Project Structure

```text
LearnovaAI/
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

**Note:** The SQLite database will be created locally by the application. Database files containing student information should not be committed to the public repository.

---

## ⚙️ Requirements

Before running Learnova AI, make sure you have:

- Python 3.11 (recommended)
- Visual Studio Code or another Python editor
- Git
- Internet connection for Gemini API features
- Google Gemini API key

---

## 🚀 Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/harshita-shinge/SmartLearnAI.git
cd SmartLearnAI
```

*The repository URL and folder name can be updated if the GitHub repository is renamed to LearnovaAI.*

### 2. Create a Virtual Environment

**Windows PowerShell:**

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation:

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

### 4. Configure Gemini API Key

Create a `.env` file in the project root directory.

```env
GEMINI_API_KEY=your_gemini_api_key_here
```

Replace the placeholder with your actual API key.

⚠️ **Security Reminder:** Never upload `.env`, API keys, credentials, or private student information to GitHub.

### 5. Run the Application

```bash
streamlit run app.py
```

Open the local URL displayed in your terminal.

Default Streamlit address:

```text
http://localhost:8501
```

---

## 👥 Meet the Team

Learnova AI is developed collaboratively by a team of four members.

| Contributor | GitHub ID |
|---|---|
| **Harshita Shinge** | [@harshita-shinge](https://github.com/harshita-shinge) |
| **Anshu Sharma** | [@anshusharma246-dot](https://github.com/anshusharma246-dot) |
| **Rutuja Shelke** | [rutujashelke246-source](https://github.com/rutujashelke246-source) |
| **Vishakha Mahajan** | [vishakha0430](https://github.com/vishakha0430) |

*GitHub profile links for the remaining contributors will be added once their usernames are confirmed.*

### 🤝 Team Responsibilities

| Member | Responsibility | Main Deliverables |
|---|---|---|
| Member 1 | Frontend and Database | Dashboard, profile, SQLite setup |
| Member 2 | PDF Processing and Generative AI | PDF upload, AI tutor, summaries |
| Member 3 | Quiz and Machine Learning | Quiz generation, evaluation, performance analysis |
| Member 4 | Planner and Integration | Study planner, integration, testing, documentation |

### 🔄 Development Handover

1. Member 1 develops the dashboard and database foundation.
2. Member 2 integrates PDF processing and Generative AI functionality.
3. Member 3 implements quizzes and performance analysis.
4. Member 4 integrates the planner, tests the application, and prepares the final demonstration.

Each member should provide the complete updated project folder, setup instructions, and testing evidence during handover.

---

## 🗓️ Four-Day Development Roadmap

| Day | Development Activities |
|---|---|
| **Day 1** | Environment setup, dashboard, student profile, SQLite database |
| **Day 2** | PDF upload, text extraction, Gemini integration, AI tutor, summaries |
| **Day 3** | Quiz generation, evaluation, performance analysis, weak-topic recommendations |
| **Day 4** | Personalized planner, integration, testing, GitHub documentation, demo |

*This is a target schedule for a minimum viable college-project demonstration. Advanced features may require additional development time.*

---

## 🧠 Our Key Differentiator: Smart Revision Loop

The **Smart Revision Loop** is one of the key concepts behind Learnova AI.

It aims to make learning continuous and performance-driven.

### How It Works

1. 📝 Student attempts a quiz.
2. 📊 Application records quiz scores by topic.
3. 🎯 System identifies topics that need improvement.
4. 💡 Application recommends revision materials and practice questions.
5. 📅 Planner schedules another revision session.
6. 📈 Later quiz results help track learning improvement.

The recommendations will be based on recorded quiz data and clearly defined rules, rather than guaranteed predictions of academic performance.

---

## 🔐 Security and Data Privacy

- Store API keys using environment variables or deployment secrets.
- Never upload `.env` files or credentials to GitHub.
- Do not commit local SQLite databases containing private student information.
- Use sample or test student data for demonstrations.
- Validate uploaded files and handle unreadable PDFs.
- Review AI-generated content before relying on it for exam preparation.

---

## 📦 Expected Deliverables

- Working Learnova AI web application.
- Source code hosted on GitHub.
- PDF upload and AI-powered study assistance.
- Quiz generation and performance analysis.
- Personalized study planner and recommendations.
- Project report and presentation.
- Screenshots and demonstration video.

---

## 🔮 Future Enhancements

- Advanced adaptive learning models.
- Spaced-repetition scheduling.
- Support for additional document formats.
- Detailed student progress reports.
- Cloud database for multi-user deployment.
- Improved authentication and role-based access.
- Expanded language support.

---

## 🤝 Contribution Guidelines

We welcome collaboration and contributions from all team members.

- Coordinate before modifying shared files or database structures.
- Follow the agreed project folder structure.
- Test new functionality before integration.
- Keep API keys and private information secure.
- Provide clear commit messages when pushing changes.

---

## 📄 License

A license has not yet been selected. A suitable license should be added before distributing or reusing this project publicly.

---

<p align="center">

### 🎓 Learnova AI

**You bring the curiosity. Learnova AI brings the intelligence.**

*Learn Smarter. Explore Further. Grow Better.*

</p>