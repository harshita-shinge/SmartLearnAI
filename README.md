<div align="center">

# 🎓 Learnova AI

### AI-Powered Smart Learning & Personalized Study Assistant

**You bring the curiosity. Learnova AI brings the intelligence.**

[![Python](https://img.shields.io/badge/Python-3.x-blue?logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Framework-Streamlit-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Machine Learning](https://img.shields.io/badge/ML-Scikit--learn-orange?logo=scikitlearn&logoColor=white)](https://scikit-learn.org/)
[![Database](https://img.shields.io/badge/Database-SQLite-003B57?logo=sqlite&logoColor=white)](https://www.sqlite.org/)
[![AI](https://img.shields.io/badge/AI-Groq-black)](https://groq.com/)
[![Status](https://img.shields.io/badge/Status-Project%20MVP-success)]()

**Learn Smarter. Explore Further. Grow Better.**

</div>

---

## 📌 Table of Contents

- [About the Project](#-about-the-project)
- [Problem Statement](#-problem-statement)
- [Our Solution](#-our-solution)
- [Key Features](#-key-features)
- [System Architecture](#-system-architecture)
- [Technology Stack](#-technology-stack)
- [Project Structure](#-project-structure)
- [Installation and Setup](#-installation-and-setup)
- [Application Workflow](#-application-workflow)
- [Smart Revision Loop](#-smart-revision-loop)
- [Machine Learning and Performance Analysis](#-machine-learning-and-performance-analysis)
- [Project Demonstration](#-project-demonstration)
- [Meet the Team](#-meet-the-team)
- [Future Scope](#-future-scope)
- [Security and Privacy](#-security-and-privacy)
- [Contributing](#-contributing)
- [License](#-license)

---

## 🌟 About the Project

**Learnova AI** is an AI-powered smart learning platform designed to make studying more interactive, personalized, and effective.

Students often work with lengthy notes, complex concepts, and multiple subjects while finding it difficult to identify their learning gaps and organize revision.

Learnova AI brings essential learning tools together in one platform. It combines Generative AI, Machine Learning, data analysis, and an interactive web interface to support students throughout their learning journey.

The platform helps students explore study materials, interact with an AI Tutor, practice quizzes, monitor academic performance, and organize their study activities.

> 🎯 **Project Type:** College Group Project
> 🚀 **Development Approach:** Minimum Viable Product (MVP)
> 💻 **Application:** Interactive Streamlit Web Application

---

## ❗ Problem Statement

Students face several challenges during self-study:

- Understanding difficult concepts without immediate guidance.
- Managing lengthy PDF notes and study materials.
- Finding relevant practice questions for different topics.
- Identifying weak areas through regular assessments.
- Tracking learning progress over time.
- Maintaining a consistent study and revision schedule.

Traditional study methods do not always provide personalized feedback or connect these activities into one learning workflow.

Learnova AI aims to address these challenges through an integrated, AI-assisted learning environment.

---

## 💡 Our Solution

Learnova AI provides a centralized platform where students can:

1. Interact with an AI Tutor for concept explanations.
2. Work with uploaded study materials.
3. Generate and attempt topic-based quizzes.
4. Receive automatic quiz evaluation.
5. Analyze scores and identify topics requiring improvement.
6. Access personalized revision recommendations.
7. Organize study activities through a Study Planner.
8. Track learning progress through dashboards and analytics.

The goal is to make learning more organized, interactive, and data-driven.

---

## ✨ Key Features

| Feature | Description |
|---|---|
| 👤 Student Authentication | Student login and account management. |
| 📊 Interactive Dashboard | Overview of learning activity and progress. |
| 👩‍🎓 Student Profile | Student information and profile management. |
| 🤖 AI Tutor | AI-powered assistance for learning and concept explanations. |
| 📚 Study Materials | Work with study resources and uploaded documents. |
| 📝 Smart Quiz Generator | Practice through topic-based MCQ quizzes. |
| ✅ Automatic Evaluation | Calculate quiz scores and evaluate submitted answers. |
| 📈 Performance Analytics | View quiz history, scores, and performance trends. |
| 🎯 Topic Analysis | Identify strong topics and topics requiring improvement. |
| 💡 Personalized Recommendations | Receive revision suggestions based on quiz performance. |
| 📅 Study Planner | Organize study activities and revision sessions. |
| 🔥 Study Streaks | Track learning consistency. |
| 🌱 Study Garden | Encourage regular study activity through progress tracking. |

---

## 🏗️ System Architecture

Learnova AI follows a modular application architecture. The Streamlit interface communicates with Python application modules, AI services, machine learning components, and the SQLite database.

```mermaid
flowchart TD
    A[Student] --> B[Streamlit Web Application]

    B --> C[Authentication]
    B --> D[Dashboard and Profile]
    B --> E[AI Tutor and Study Materials]
    B --> F[Quiz Generator]
    B --> G[Performance Analytics]
    B --> H[Study Planner]

    E --> I[Groq AI Integration]
    F --> I

    F --> J[Quiz Evaluation]
    J --> K[Performance Analysis]

    K --> L[Scikit-learn ML Components]
    K --> M[Personalized Recommendations]

    C --> N[(SQLite Database)]
    J --> N
    K --> N
    H --> N

    M --> B
    L --> B
```

### 🧩 Modular Components

| Component | Responsibility |
|---|---|
| Authentication | Student login and account handling. |
| AI Integration | AI-powered learning assistance. |
| Quiz Module | Quiz generation, submission, and evaluation. |
| Performance Module | Score analysis and topic identification. |
| ML Components | Machine learning-based performance analysis. |
| Database Module | Persistent storage of application data. |
| Planner Module | Study planning and progress tracking. |

---

## 🧰 Technology Stack

| Category | Technology | Purpose |
|---|---|---|
| Frontend | Streamlit | Interactive web interface |
| Styling | CSS | Application design and styling |
| Backend | Python | Application logic |
| Generative AI | Groq API | AI-powered learning functionality |
| Machine Learning | Scikit-learn | Performance analysis |
| Data Processing | Pandas, NumPy | Data handling and analysis |
| Visualization | Plotly | Interactive analytics and charts |
| Database | SQLite | Student and learning data storage |
| PDF Processing | pypdf | PDF text extraction |
| Model Persistence | Joblib | Saving and loading ML models |
| Version Control | Git | Source-code version management |
| Code Hosting | GitHub | Collaboration and project hosting |

---

## 📁 Project Structure

The project is organized into separate application, module, model, and asset components.

```text
SmartLearnAI/
│
├── smart_learning_app/
│   ├── app.py
│   ├── pages.py
│   ├── auth.py
│   ├── database.py
│   ├── styles.py
│   └── learnova.db
│
├── modules/
│   ├── ml_engine.py
│   ├── performance.py
│   ├── attempt_tracker.py
│   ├── data_preparation.py
│   └── train_model.py
│
├── models/
│   └── performance_model.pkl
│
├── assets/
│
├── requirements.txt
├── .env
├── .gitignore
└── README.md
```

*Note: This is a high-level representation of the main project components. Additional files and subdirectories may exist in the repository.*

---

## ⚙️ Installation and Setup

Follow these steps to run Learnova AI locally.

### 1. Prerequisites

Make sure you have installed:

- Python
- Git
- Visual Studio Code or another Python editor
- Internet connection for AI-powered features

### 2. Clone the Repository

```bash
git clone https://github.com/harshita-shinge/SmartLearnAI.git
```

Navigate to the project folder:

```bash
cd SmartLearnAI
```

### 3. Create a Virtual Environment

**Windows PowerShell:**

```powershell
python -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

Upgrade pip:

```powershell
python -m pip install --upgrade pip
```

Install the required packages:

```powershell
pip install -r requirements.txt
```

### 5. Configure Environment Variables

Create a `.env` file in the project root directory.

Add the API key variable expected by the application's Groq integration:

```env
GROQ_API_KEY=your_groq_api_key_here
```

Replace the placeholder with your actual API key and use the exact environment-variable name configured in the application.

**Important:** Never upload API keys, passwords, credentials, or `.env` files to GitHub.

### 6. Run the Application

From the project root directory, run:

```powershell
$env:PYTHONPATH = (Get-Location).Path
streamlit run smart_learning_app/app.py
```

The application will open in your browser.

Default local address:

```text
http://localhost:8501
```

---

## 🔄 Application Workflow

The typical student workflow in Learnova AI is:

```mermaid
flowchart TD
    A[Student Login] --> B[Dashboard]
    B --> C[Explore Study Materials]
    C --> D[Use AI Tutor]
    D --> E[Attempt Quiz]
    E --> F[Automatic Evaluation]
    F --> G[Performance Analytics]
    G --> H[Identify Topics to Improve]
    H --> I[Personalized Recommendations]
    I --> J[Study Planner]
    J --> K[Practice Again]
    K --> G
```

This workflow connects learning, assessment, feedback, and revision.

---

## 🧠 Smart Revision Loop

One of the central ideas behind Learnova AI is the **Smart Revision Loop**.

Instead of treating quizzes as isolated activities, the platform uses quiz performance to help students identify what they should revise next.

### How It Works

1. The student attempts a topic-based quiz.
2. The application evaluates the submitted answers.
3. Quiz scores are stored in the database.
4. Performance analysis identifies strong and weak areas.
5. The application provides recommendations for topics requiring additional practice.
6. Students can organize revision activities through the Study Planner.
7. Subsequent quiz attempts help track progress.

### Performance Categories

| Score Range | Category | Suggested Action |
|---|---|---|
| 75% and above | 🟢 Strong | Continue practicing and maintain performance. |
| 50%–74.99% | 🟡 Needs Revision | Revise concepts and attempt more questions. |
| Below 50% | 🔴 Weak | Focus on fundamentals and additional practice. |

---

## 📊 Machine Learning and Performance Analysis

Learnova AI incorporates Machine Learning and data analysis to support student performance tracking.

The performance analysis components work with recorded quiz data to help identify learning patterns.

Key activities include:

- Processing quiz attempt records.
- Calculating scores and average performance.
- Analyzing topic-wise results.
- Identifying strong and weak topics.
- Generating revision recommendations.
- Visualizing performance trends.

**Machine Learning Technology:** Scikit-learn

**Model:** Random Forest Regressor is used in the project's performance-model implementation.

The recommendations are intended to support learning decisions and should not be interpreted as guaranteed predictions of academic outcomes.

---

## 🎬 Project Demonstration

Explore the source code and watch the project demonstration.

### 🔗 GitHub Repository

[**View Learnova AI on GitHub**](https://github.com/harshita-shinge/SmartLearnAI)

### ▶️ Project Demo Video

**[https://drive.google.com/file/d/1Ru-S8W6EuvGyOzpg8jgvkQtR5wVEdqIL/view?usp=drivesdk]**

You can also embed a YouTube demonstration after uploading the final project video.

---

## 👥 Meet the Team

Learnova AI is developed collaboratively by a team of four members.

| Contributor | GitHub Profile |
|---|---|
| Harshita Shinge | [@harshita-shinge](https://github.com/harshita-shinge) |
| Anshu Sharma | [@anshusharma246-dot](https://github.com/anshusharma246-dot) |
| Rutuja Shelke | [@rutujashelke246-source](https://github.com/rutujashelke246-source) |
| Vishakha Mahajan | [@vishakha0430](https://github.com/vishakha0430) |

### Team Responsibilities

| Member | Responsibility |
|---|---|
| Member 1 | Frontend and Database |
| Member 2 | PDF Processing and Generative AI |
| Member 3 | Quiz Generation and Machine Learning |
| Member 4 | Study Planner, Integration, and Testing |

---

## 🔮 Future Scope

Learnova AI can be extended with additional capabilities:

- Advanced adaptive learning algorithms.
- Spaced-repetition-based revision scheduling.
- Support for additional document formats.
- More detailed learning analytics.
- Improved personalized recommendations.
- Cloud database integration.
- Mobile-friendly application experience.
- Expanded language support.
- Additional AI-powered learning tools.

---

## 🔐 Security and Privacy

We follow basic security practices to protect application data and credentials.

- Keep API keys in environment variables.
- Never commit `.env` files or credentials.
- Avoid uploading private student information.
- Keep local databases containing personal information out of public repositories.
- Validate uploaded files before processing.
- Review AI-generated explanations and learning material.

---

## 🤝 Contributing

Contributions and improvements from team members are welcome.

1. Coordinate with the team before modifying shared modules.
2. Follow the existing project structure.
3. Test changes before integrating them.
4. Avoid committing local databases and sensitive files.
5. Use meaningful Git commit messages.
6. Update documentation when introducing new functionality.

---

## 📄 License

This project is currently developed as an academic group project.

A formal open-source license has not yet been selected.

---

<div align="center">

## 🎓 Learnova AI

**You bring the curiosity. Learnova AI brings the intelligence.**

*Learn Smarter. Explore Further. Grow Better.*

Developed with ❤️ by the Learnova AI Team.

</div>
