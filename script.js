
"use strict";

// =============================================
// LEARNOVA AI - SMART LEARNING APPLICATION
// COMPLETE JAVASCRIPT
// =============================================

console.log("Learnova AI is ready!");

// =============================================
// HELPER FUNCTIONS
// =============================================

const $ = (id) => document.getElementById(id);

function getStored(key, fallback) {
    try {
        const value = localStorage.getItem(key);
        return value !== null ? JSON.parse(value) : fallback;
    } catch (error) {
        console.error("Storage error:", error);
        return fallback;
    }
}

function saveStored(key, value) {
    try {
        localStorage.setItem(key, JSON.stringify(value));
    } catch (error) {
        console.error("Unable to save data:", error);
        alert("Unable to save data. Check browser storage.");
    }
}

function safeListen(element, event, callback) {
    if (element) element.addEventListener(event, callback);
}

function showMessage(message) {
    alert(message);
}

function formatStudyTime(seconds) {
    const hours = Math.floor(seconds / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);

    if (hours > 0) return `${hours}h ${minutes}m`;
    return `${minutes}m`;
}

// =============================================
// APPLICATION ELEMENTS
// =============================================

const authSection = $("authSection");
const startBtn = $("startBtn");

const loginTab = $("loginTab");
const signupTab = $("signupTab");
const loginForm = $("loginForm");
const signupForm = $("signupForm");
const formTitle = $("formTitle");

const dashboard = $("dashboard");
const studyPage = $("studyPage");
const logoutBtn = $("logoutBtn");
const backBtn = $("backBtn");


let notesBySubject = getStored("notesBySubject", {});
let dailyGoals = getStored("dailyGoals", []);
let savedSubjects = getStored("studySubjects", []);
let studyDates = getStored("studyDates", []);
let plannerTasks = getStored("plannerTasks", []);

if (!Array.isArray(dailyGoals)) dailyGoals = [];
if (!Array.isArray(savedSubjects)) savedSubjects = [];
if (!Array.isArray(studyDates)) studyDates = [];
if (!Array.isArray(plannerTasks)) plannerTasks = [];

let currentSubject = "";
let savedNotes = [];
let editingNoteIndex = -1;
let editingSubjectIndex = -1;

let studySeconds = Number(localStorage.getItem("studySeconds")) || 0;
let studyInterval = null;

// =============================================
// STUDENT PROFILE
// =============================================

function updateStudentProfile(name, email) {
    const displayName = name || "Student";

    // Update selected avatar in welcome section
    const savedAvatar = localStorage.getItem("selectedAvatar") || "girl1";

    if ($("welcomeAvatar")) {
        updateWelcomeAvatar(savedAvatar);
    }

    if ($("welcomeText")) {
        $("welcomeText").textContent =
            `Welcome back, ${displayName}!`;
    }

    if ($("profileAvatar")) {
        $("profileAvatar").textContent =
            displayName.charAt(0).toUpperCase();
    }

    if ($("topbarAvatar")) {
        $("topbarAvatar").textContent =
            displayName.charAt(0).toUpperCase();
    }

    if ($("profileEmail")) {
        $("profileEmail").textContent =
            email || "Your learning journey starts here.";
    }
}

// =============================================
// LOAD STUDENT PERSONAL PROFILE
// =============================================

async function loadStudentPersonalProfile() {

    const studentEmail = localStorage.getItem("studentEmail");

    if (!studentEmail) return;

    try {
        const response = await fetch(
            `http://127.0.0.1:5050/api/student/${encodeURIComponent(studentEmail)}`
        );

        if (!response.ok) {
            throw new Error("Unable to load student profile.");
        }

        const student = await response.json();

        $("editStudentName").value = student.name || "";
        $("editStudentEmail").value = student.email || "";
        $("editStudentMobile").value = student.mobile_number || "";
        $("editStudentDOB").value = student.date_of_birth || "";
        $("editStudentStream").value = student.stream || "";
        $("editStudentCourse").value = student.course || "";
        $("editStudentCollege").value = student.institution || "";
        $("editStudentYear").value = student.class_year || "";
        $("editStudentRoll").value = student.roll_number || "";
        $("editStudentAge").value = student.age ?? "";

    } catch (error) {
        console.error("Profile loading error:", error);
    }
}
// =============================================
// SAVE STUDENT PERSONAL PROFILE
// =============================================

safeListen($("studentProfileForm"), "submit", async event => {

    event.preventDefault();

    const studentId = localStorage.getItem("studentId");
    const message = $("studentProfileMessage");

    if (!studentId) {
        message.textContent = "Student ID not found. Please login again.";
        return;
    }

    const profileData = {
        name: $("editStudentName").value.trim(),
        age: $("editStudentAge").value || null,
        mobile_number: $("editStudentMobile").value.trim(),
        date_of_birth: $("editStudentDOB").value,
        stream: $("editStudentStream").value.trim(),
        course: $("editStudentCourse").value.trim(),
        institution: $("editStudentCollege").value.trim(),
        class_year: $("editStudentYear").value.trim(),
        roll_number: $("editStudentRoll").value.trim()
    };

    try {
        const response = await fetch(
            `http://127.0.0.1:5050/api/student/${studentId}`,
            {
                method: "PUT",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(profileData)
            }
        );

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || "Profile update failed.");
        }

        localStorage.setItem("studentName", profileData.name);

        updateStudentProfile(
            profileData.name,
            localStorage.getItem("studentEmail")
        );

        message.textContent = "Profile updated successfully!";
        message.style.color = "green";

    } catch (error) {
        console.error("Profile update error:", error);
        message.textContent = error.message;
        message.style.color = "red";
    }
});
// =============================================
// PAGE NAVIGATION
// =============================================

function showDashboard() {
    if (authSection) authSection.style.display = "none";

    const hero = document.querySelector(".hero");
    const features = document.querySelector(".features");

    if (hero) hero.style.display = "none";
    if (features) features.style.display = "none";

    dashboard?.classList.remove("hidden");
    studyPage?.classList.add("hidden");

    displaySubjects();
    displayGoals();
    populatePlannerSubjects();
    loadPlannerTasksFromDatabase();
    updateStudyTimer();
    updateAchievements();
    updateStatistics();
    updateDashboardCards();

    dashboard?.scrollIntoView({
        behavior: "smooth",
        block: "start"
    });
}

function showStudentProfilePage() {
    if (authSection) authSection.style.display = "none";

    const hero = document.querySelector(".hero");
    const features = document.querySelector(".features");

    if (hero) hero.style.display = "none";
    if (features) features.style.display = "none";

    dashboard?.classList.add("hidden");
    studyPage?.classList.add("hidden");
    $("avatarSelectionPage")?.classList.add("hidden");

    $("studentProfileArea")?.classList.remove("hidden");

    loadStudentPersonalProfile();

    $("studentProfileArea")?.scrollIntoView({
        behavior: "smooth",
        block: "start"
    });
}

function showAvatarSelectionPage() {
    $("studentProfileArea")?.classList.add("hidden");
    dashboard?.classList.add("hidden");
    studyPage?.classList.add("hidden");

    $("avatarSelectionPage")?.classList.remove("hidden");

    $("avatarSelectionPage")?.scrollIntoView({
        behavior: "smooth",
        block: "start"
    });
}

function showStudentProfileFromAvatar() {
    $("avatarSelectionPage")?.classList.add("hidden");
    $("studentProfileArea")?.classList.remove("hidden");

    $("studentProfileArea")?.scrollIntoView({
        behavior: "smooth",
        block: "start"
    });
}

safeListen($("openAvatarSelectionBtn"), "click", showAvatarSelectionPage);
safeListen($("backToProfileFromAvatar"), "click", showStudentProfileFromAvatar);

function showLandingPage() {
    dashboard?.classList.add("hidden");
    studyPage?.classList.add("hidden");
    $("studentProfileArea")?.classList.add("hidden");
    $("avatarSelectionPage")?.classList.add("hidden");

    const hero = document.querySelector(".hero");
    const features = document.querySelector(".features");

    if (hero) hero.style.display = "block";
    if (features) features.style.display = "block";

    if (authSection) {
        authSection.style.display = "flex";
        authSection.classList.remove("hidden");
    }

    window.scrollTo({ top: 0, behavior: "smooth" });
}

safeListen(startBtn, "click", () => {
    console.log("START LEARNING CLICKED!");

    if (!authSection) return;

    authSection.style.display = "flex";
    authSection.classList.remove("hidden");

    showAuthForm("login");

    authSection.scrollIntoView({
        behavior: "smooth",
        block: "center"
    });
});

document.querySelectorAll("[data-target]").forEach(link => {
    link.addEventListener("click", event => {
        const target = $(link.dataset.target);
        if (!target) return;

        event.preventDefault();
        target.scrollIntoView({
            behavior: "smooth",
            block: "start"
        });
    });
});

// OPEN MY PROFILE FROM TOPBAR AVATAR
safeListen($("topbarAvatar"), "click", () => {
    showStudentProfilePage();
});

safeListen($("topbarAvatar"), "keydown", event => {
    if (event.key === "Enter" || event.key === " ") {
        event.preventDefault();
        showStudentProfilePage();
    }
});

// BACK TO DASHBOARD FROM PROFILE
safeListen($("backToDashboardFromProfile"), "click", () => {
    $("studentProfileArea")?.classList.add("hidden");
    showDashboard();
});
// =============================================
// LEARNOVA AI - FRONTEND DEMO AUTHENTICATION
// =============================================

const forgotForm = $("forgotForm");
const resetPasswordForm = $("resetPasswordForm");

const forgotPasswordBtn = $("forgotPasswordBtn");
const backToLoginBtn = $("backToLoginBtn");
const backToLoginFromReset = $("backToLoginFromReset");

const demoOtpMessage = $("demoOtpMessage");

let demoResetEmail = "";
let demoResetOtp = "";

// Get all registered demo accounts
function getLearnovaUsers() {
    try {
        return JSON.parse(
            localStorage.getItem("learnovaUsers") || "[]"
        );
    } catch (error) {
        return [];
    }
}

// Save registered demo accounts
function saveLearnovaUsers(users) {
    localStorage.setItem(
        "learnovaUsers",
        JSON.stringify(users)
    );
}

// Show only the selected authentication form
function showAuthForm(formName) {
    loginForm?.classList.add("hidden");
    signupForm?.classList.add("hidden");
    forgotForm?.classList.add("hidden");
    resetPasswordForm?.classList.add("hidden");

    if (formName === "login") {
        loginForm?.classList.remove("hidden");
        if (formTitle) formTitle.textContent = "Welcome Back!";
    }

    if (formName === "signup") {
        signupForm?.classList.remove("hidden");
        if (formTitle) formTitle.textContent = "Create Your Account";
    }

    if (formName === "forgot") {
        forgotForm?.classList.remove("hidden");
        if (formTitle) formTitle.textContent = "Forgot Password";
    }

    if (formName === "reset") {
        resetPasswordForm?.classList.remove("hidden");
        if (formTitle) formTitle.textContent = "Reset Password";
    }
}

// GET STARTED BUTTON
const getStartedBtn = $("getStartedBtn");
console.log("Get Started Button:", getStartedBtn);
safeListen(getStartedBtn, "click", event => {
    console.log("GET STARTED CLICKED!");
    event.preventDefault();

    if (!authSection) return;

    authSection.style.display = "flex";
    authSection.classList.remove("hidden");

    showAuthForm("login");

    loginTab?.classList.add("active");
    signupTab?.classList.remove("active");

    authSection.scrollIntoView({
        behavior: "smooth",
        block: "start"
    });
});

// =============================================
// LOGIN / SIGNUP TABS
// =============================================

safeListen(loginTab, "click", () => {
    showAuthForm("login");

    loginTab?.classList.add("active");
    signupTab?.classList.remove("active");
});

safeListen(signupTab, "click", () => {
    showAuthForm("signup");

    signupTab?.classList.add("active");
    loginTab?.classList.remove("active");
});

// =============================================
// SIGNUP
// =============================================

safeListen(signupForm, "submit", event => {
    event.preventDefault();

    const name = $("studentName")?.value.trim();
    const email = $("signupEmail")?.value.trim().toLowerCase();
    const password = $("signupPassword")?.value;

    if (!name || !email || !password) {
        showMessage("Please fill in all fields.");
        return;
    }

    if (password.length < 6) {
        showMessage("Password must contain at least 6 characters.");
        return;
    }

    const users = getLearnovaUsers();

    const existingUser = users.find(
        user => user.email === email
    );

    if (existingUser) {
        showMessage("This email is already registered. Please login.");
        return;
    }

    users.push({
        name: name,
        email: email,
        password: password
    });

    saveLearnovaUsers(users);

    showMessage("Account created successfully! Please login.");

    signupForm.reset();
    loginForm?.reset();

localStorage.removeItem("studentId");
localStorage.removeItem("studentName");
localStorage.removeItem("studentEmail");

showLandingPage();

    if ($("loginEmail")) {
        $("loginEmail").value = email;
    }

    showAuthForm("login");

    loginTab?.classList.add("active");
    signupTab?.classList.remove("active");
});

// =============================================
// LOGIN
// =============================================

safeListen(loginForm, "submit", async event => {
    event.preventDefault();

    const email = $("loginEmail")?.value.trim().toLowerCase();
    const password = $("loginPassword")?.value;

    if (!email || !password) {
        showMessage("Please enter your email and password.");
        return;
    }

    const users = getLearnovaUsers();

    const existingUser = users.find(
        user => user.email === email
    );

    if (!existingUser) {
        showMessage("Account not found. Please create an account first.");
        return;
    }

    if (password !== existingUser.password) {
        showMessage("Incorrect password. Please try again.");
        return;
    }
// Fetch student details from SQLite through Flask API
try {
    const response = await fetch(
        `http://127.0.0.1:5050/api/student/${encodeURIComponent(email)}`
    );

    if (!response.ok) {
        showMessage("Student record not found in database.");
        return;
    }

    const student = await response.json();

    localStorage.setItem("studentId", student.id);
    localStorage.setItem("studentName", student.name);
    localStorage.setItem("studentEmail", student.email);

    updateStudentProfile(student.name, student.email);

    // Load personal profile details from SQLite
    await loadStudentPersonalProfile();

    showDashboard();

} catch (error) {
    console.error("Login API error:", error);
    showMessage("Unable to connect to database. Please start the API server.");
}

});
// =============================================
// FORGOT PASSWORD
// =============================================
safeListen(forgotPasswordBtn, "click", () => {
    showAuthForm("forgot");

    if ($("forgotEmail") && $("loginEmail")) {
        $("forgotEmail").value = $("loginEmail").value.trim();
    }
});

safeListen(backToLoginBtn, "click", () => {
    showAuthForm("login");
});

safeListen(backToLoginFromReset, "click", () => {
    demoResetEmail = "";
    demoResetOtp = "";
    showAuthForm("login");
});

// Generate demo OTP
safeListen(forgotForm, "submit", event => {
    event.preventDefault();

    const email = $("forgotEmail")?.value.trim().toLowerCase();

    if (!email) {
        showMessage("Please enter your email address.");
        return;
    }

    const users = getLearnovaUsers();

    const existingUser = users.find(
        user => user.email === email
    );

    if (!existingUser) {
        showMessage("No account found with this email address.");
        return;
    }

    demoResetEmail = email;

    demoResetOtp = String(
        Math.floor(100000 + Math.random() * 900000)
    );

    if (demoOtpMessage) {
        demoOtpMessage.textContent =
            "DEMO OTP: " + demoResetOtp +
            " (This OTP is displayed here only for project testing.)";
    }

    showAuthForm("reset");

    showMessage("Demo OTP generated successfully.");
});

// =============================================
// RESET PASSWORD
// =============================================

safeListen(resetPasswordForm, "submit", event => {
    event.preventDefault();

    const enteredOtp = $("resetOtp")?.value.trim();
    const newPassword = $("newPassword")?.value;
    const confirmPassword = $("confirmPassword")?.value;

    if (!enteredOtp || !newPassword || !confirmPassword) {
        showMessage("Please fill in all fields.");
        return;
    }

    if (enteredOtp !== demoResetOtp) {
        showMessage("Incorrect OTP. Please try again.");
        return;
    }

    if (newPassword.length < 6) {
        showMessage("Password must contain at least 6 characters.");
        return;
    }

    if (newPassword !== confirmPassword) {
        showMessage("Passwords do not match.");
        return;
    }

    const users = getLearnovaUsers();

    const userIndex = users.findIndex(
        user => user.email === demoResetEmail
    );

    if (userIndex === -1) {
        showMessage("Account not found. Please sign up again.");
        return;
    }

    users[userIndex].password = newPassword;

    saveLearnovaUsers(users);

    showMessage("Password reset successfully! Please login.");

    demoResetEmail = "";
    demoResetOtp = "";

    resetPasswordForm.reset();
    forgotForm?.reset();

    showAuthForm("login");

    loginTab?.classList.add("active");
    signupTab?.classList.remove("active");
});

// =============================================
// LOGOUT
// =============================================

safeListen(logoutBtn, "click", () => {
    if (studyInterval !== null) {
        clearInterval(studyInterval);
        studyInterval = null;
    }

    if ($("startStudyBtn")) $("startStudyBtn").disabled = false;

    if ($("timerMessage")) {
        $("timerMessage").textContent = "Your study session is paused.";
    }

    loginForm?.reset();
    showLandingPage();
});

// =============================================
// DASHBOARD STATISTICS
// =============================================

    // =============================================
// DASHBOARD STATISTICS
// =============================================

function updateStatistics() {

    const completedGoals = dailyGoals.filter(
        goal => goal.completed
    ).length;

    const totalNotes = Object.values(notesBySubject).reduce(
        (total, notes) =>
            total + (Array.isArray(notes) ? notes.length : 0),
        0
    );

    if ($("statSubjectCount")) {
        $("statSubjectCount").textContent = savedSubjects.length;
    }

    if ($("statNotesCount")) {
        $("statNotesCount").textContent = totalNotes;
    }

    if ($("statCompletedGoals")) {
        $("statCompletedGoals").textContent = completedGoals;
    }

    if ($("statStudyTime")) {
        $("statStudyTime").textContent = formatStudyTime(studySeconds);
    }
}
function updateDashboardCards() {
    const completed = dailyGoals.filter(
        goal => goal.completed
    ).length;

    const total = dailyGoals.length;
    const progress = total
        ? Math.round((completed / total) * 100)
        : 0;

    if ($("subjectCount")) {
        $("subjectCount").textContent = savedSubjects.length;
    }

    if ($("dashboardGoalCount")) {
        $("dashboardGoalCount").textContent = `${completed}/${total}`;
    }

    if ($("dashboardStudyTime")) {
        $("dashboardStudyTime").textContent =
            `${(studySeconds / 3600).toFixed(1)} hrs`;
    }

    if ($("dashboardProgress")) {
        $("dashboardProgress").textContent = `${progress}%`;
    }
}

// =============================================
// SUBJECT MANAGEMENT
// =============================================

const subjectInput = $("subjectInput");
const addSubjectBtn = $("addSubjectBtn");
const subjectList = $("subjectList");

function displaySubjects() {
    if (!subjectList) return;

    subjectList.innerHTML = "";

    if (savedSubjects.length === 0) {
        const empty = document.createElement("div");
        empty.className = "empty-subjects";
        empty.innerHTML = `
            <span>ðŸ“š</span>
            <h3>No Subjects Added Yet</h3>
            <p>Add your first subject to start learning.</p>
        `;
        subjectList.appendChild(empty);
    }

    savedSubjects.forEach((subjectName, index) => {
        const card = document.createElement("div");
        card.className = "subject-item";
        card.dataset.subject = subjectName;

        const top = document.createElement("div");
        top.className = "subject-card-top";

        const icon = document.createElement("div");
        icon.className = "subject-icon";
        icon.textContent = "ðŸ“˜";

        const number = document.createElement("span");
        number.className = "subject-number";
        number.textContent =
            `SUBJECT ${String(index + 1).padStart(2, "0")}`;

        top.append(icon, number);

        const heading = document.createElement("h3");
        heading.className = "subject-name";
        heading.textContent = subjectName;

        const description = document.createElement("p");
        description.className = "subject-description";
        description.textContent = "Continue your learning journey";

        const bottom = document.createElement("div");
        bottom.className = "subject-card-bottom";

        const startText = document.createElement("span");
        startText.textContent = "Start Learning";

        const arrow = document.createElement("span");
        arrow.textContent = "â†’";

        bottom.append(startText, arrow);

        const editBtn = document.createElement("button");
        editBtn.type = "button";
        editBtn.className = "subject-edit-btn";
        editBtn.textContent = "âœï¸";
        editBtn.title = "Edit Subject";

        editBtn.addEventListener("click", event => {
            event.stopPropagation();

            if (subjectInput) {
                subjectInput.value = subjectName;
                subjectInput.focus();
            }

            editingSubjectIndex = index;

            if (addSubjectBtn) {
                addSubjectBtn.textContent = "Update Subject";
            }
        });

        const deleteBtn = document.createElement("button");
        deleteBtn.type = "button";
        deleteBtn.className = "subject-delete-btn";
        deleteBtn.textContent = "ðŸ—‘ï¸";
        deleteBtn.title = "Delete Subject";

        deleteBtn.addEventListener("click", event => {
            event.stopPropagation();

            if (!confirm(
                `Delete "${subjectName}" and its saved notes?`
            )) return;

            savedSubjects.splice(index, 1);
            delete notesBySubject[subjectName];

            saveStored("notesBySubject", notesBySubject);
            saveStored("studySubjects", savedSubjects);

            plannerTasks.forEach(task => {
                if (task.subject === subjectName) {
                    task.subject = "";
                }
            });

            saveStored("plannerTasks", plannerTasks);

            editingSubjectIndex = -1;

            if (subjectInput) subjectInput.value = "";
            if (addSubjectBtn) addSubjectBtn.textContent = "Add Subject";

            displaySubjects();
            populatePlannerSubjects();
            displayPlannerTasks();
            updateAchievements();
        });

        card.append(
            top,
            heading,
            description,
            bottom,
            editBtn,
            deleteBtn
        );

        subjectList.appendChild(card);
    });

    saveStored("studySubjects", savedSubjects);
    updateStatistics();
    updateDashboardCards();
}

safeListen(addSubjectBtn, "click", () => {
    const name = subjectInput?.value.trim();

    if (!name) {
        showMessage("Please enter a subject name!");
        return;
    }

    const duplicate = savedSubjects.some(
        (subject, index) =>
            subject.toLowerCase() === name.toLowerCase() &&
            index !== editingSubjectIndex
    );

    if (duplicate) {
        showMessage("This subject already exists!");
        return;
    }

    if (editingSubjectIndex !== -1) {
        const oldName = savedSubjects[editingSubjectIndex];

        if (notesBySubject[oldName]) {
            notesBySubject[name] = notesBySubject[oldName];
            delete notesBySubject[oldName];
            saveStored("notesBySubject", notesBySubject);
        }

        plannerTasks.forEach(task => {
            if (task.subject === oldName) task.subject = name;
        });

        saveStored("plannerTasks", plannerTasks);

        savedSubjects[editingSubjectIndex] = name;
        editingSubjectIndex = -1;

        if (addSubjectBtn) addSubjectBtn.textContent = "Add Subject";
        showMessage("Subject updated successfully!");
    } else {
        savedSubjects.push(name);
    }

    if (subjectInput) subjectInput.value = "";

    displaySubjects();
    populatePlannerSubjects();
    displayPlannerTasks();
    updateAchievements();
});

safeListen(subjectInput, "input", () => {
    if (
        subjectInput.value.trim() === "" &&
        editingSubjectIndex !== -1
    ) {
        editingSubjectIndex = -1;
        if (addSubjectBtn) addSubjectBtn.textContent = "Add Subject";
    }
});

// =============================================
// STUDY PAGE NAVIGATION
// =============================================

const selectedSubject = $("selectedSubject");

safeListen(subjectList, "click", event => {
    const card = event.target.closest(".subject-item");
    if (!card) return;

    if (
        event.target.closest(".subject-edit-btn") ||
        event.target.closest(".subject-delete-btn")
    ) return;

    currentSubject =
        card.querySelector(".subject-name")?.textContent || "";

    if (!currentSubject) return;

    if (selectedSubject) {
        selectedSubject.textContent = currentSubject;
    }

    savedNotes = notesBySubject[currentSubject] || [];
    editingNoteIndex = -1;

    if ($("noteTitle")) $("noteTitle").value = "";
    if ($("noteContent")) $("noteContent").value = "";
    if ($("saveNoteBtn")) $("saveNoteBtn").textContent = "Save Notes";

    displayNotes();

    dashboard?.classList.add("hidden");
    studyPage?.classList.remove("hidden");

    studyPage?.scrollIntoView({
        behavior: "smooth",
        block: "start"
    });
});

safeListen(backBtn, "click", () => {
    studyPage?.classList.add("hidden");
    dashboard?.classList.remove("hidden");
});
// =============================================
// NOTES MANAGEMENT
// =============================================

const saveNoteBtn = $("saveNoteBtn");
const noteTitle = $("noteTitle");
const noteContent = $("noteContent");
const notesList = $("notesList");

function saveSubjectNotes() {
    if (!currentSubject) return;

    notesBySubject[currentSubject] = savedNotes;
    saveStored("notesBySubject", notesBySubject);
}

function displayNotes() {
    if (!notesList) return;

    notesList.innerHTML = "";

    if (savedNotes.length === 0) {
        const empty = document.createElement("p");
        empty.className = "empty-notes";
        empty.textContent = "No notes saved for this subject yet.";
        notesList.appendChild(empty);
    }

    savedNotes.forEach((note, index) => {
        const card = document.createElement("div");
        card.className = "saved-note";

        const heading = document.createElement("h3");
        heading.textContent = note.title;

        const paragraph = document.createElement("p");
        paragraph.textContent = note.content;

        const actions = document.createElement("div");
        actions.className = "note-actions";

        const view = document.createElement("button");
        view.type = "button";
        view.className = "note-view-btn";
        view.textContent = "ðŸ‘ View";
        view.addEventListener("click", () => {
            alert(`ðŸ“˜ ${note.title}\n\n${note.content}`);
        });

        const edit = document.createElement("button");
        edit.type = "button";
        edit.className = "note-edit-btn";
        edit.textContent = "âœï¸ Edit";
        edit.addEventListener("click", () => {
            if (noteTitle) noteTitle.value = note.title;
            if (noteContent) noteContent.value = note.content;

            editingNoteIndex = index;

            if (saveNoteBtn) {
                saveNoteBtn.textContent = "Update Note";
            }

            noteTitle?.focus();
        });

        const remove = document.createElement("button");
        remove.type = "button";
        remove.className = "note-delete-btn";
        remove.textContent = "ðŸ—‘ Delete";
        remove.addEventListener("click", () => {
            if (!confirm("Delete this note?")) return;

            savedNotes.splice(index, 1);
            editingNoteIndex = -1;
            saveSubjectNotes();

            if (saveNoteBtn) {
                saveNoteBtn.textContent = "Save Notes";
            }

            displayNotes();
        });

        actions.append(view, edit, remove);
        card.append(heading, paragraph, actions);
        notesList.appendChild(card);
    });

    updateAchievements();
    updateStatistics();
    updateDashboardCards();
}

safeListen(saveNoteBtn, "click", () => {
    const title = noteTitle?.value.trim();
    const content = noteContent?.value.trim();

    if (!currentSubject) {
        showMessage("Please select a subject first!");
        return;
    }

    if (!title || !content) {
        showMessage("Please enter both note title and content!");
        return;
    }

    if (editingNoteIndex !== -1) {
        savedNotes[editingNoteIndex] = { title, content };
        editingNoteIndex = -1;

        if (saveNoteBtn) saveNoteBtn.textContent = "Save Notes";
        showMessage("Note updated successfully!");
    } else {
        savedNotes.push({ title, content });
        showMessage("Notes saved successfully!");
    }

    saveSubjectNotes();

    if (noteTitle) noteTitle.value = "";
    if (noteContent) noteContent.value = "";

    displayNotes();
});

// =============================================
// PDF UPLOAD
// =============================================

const pdfUpload = $("pdfUpload");
const pdfList = $("pdfList");

safeListen(pdfUpload, "change", () => {
    const file = pdfUpload.files?.[0];
    if (!file) return;

    if (file.type !== "application/pdf") {
        showMessage("Please select a valid PDF file!");
        pdfUpload.value = "";
        return;
    }

    const pdfURL = URL.createObjectURL(file);
    const card = document.createElement("div");
    card.className = "saved-note";

    const heading = document.createElement("h3");
    heading.textContent = "ðŸ“„ " + file.name;

    const openButton = document.createElement("button");
    openButton.type = "button";
    openButton.textContent = "Open PDF";

    openButton.addEventListener("click", () => {
        window.open(pdfURL, "_blank", "noopener");
    });

    card.append(heading, openButton);
    pdfList?.appendChild(card);

    pdfUpload.value = "";
});

// =============================================
// LEARNOVA AI ASSISTANT
// =============================================

const aiQuestion = $("aiQuestion");
const askAIButton = $("askAIButton");
const aiResponse = $("aiResponse");

async function askLearnovaAI() {
    const question = aiQuestion?.value.trim();

    if (!question) {
        showMessage("Please enter your question!");
        return;
    }

    if (askAIButton) {
        askAIButton.disabled = true;
        askAIButton.textContent = "Thinking...";
    }

    if (aiResponse) {
        aiResponse.textContent =
            "Learnova AI is preparing your explanation...";
    }

    try {
        const response = await fetch("/api/ask", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ question })
        });

        const data = await response.json();

        if (!response.ok || !data.success) {
            throw new Error(data.message || "AI request failed.");
        }

        if (aiResponse) aiResponse.textContent = data.answer;

    } catch (error) {
        console.error("Learnova AI error:", error);

        if (aiResponse) {
            aiResponse.textContent =
                "Unable to connect to Learnova AI. " +
                "Please check your backend server and try again.";
        }
    } finally {
        if (askAIButton) {
            askAIButton.disabled = false;
            askAIButton.textContent = "Ask Learnova AI";
        }
    }
}

safeListen(askAIButton, "click", askLearnovaAI);

// =============================================
// SMART QUIZ
// =============================================

const quizQuestions = [
    {
        question: "What is HTML?",
        options: [
            "Programming Language",
            "Markup Language",
            "Database",
            "Operating System"
        ],
        answer: "Markup Language"
    },
    {
        question: "Which language styles web pages?",
        options: ["HTML", "Python", "CSS", "Java"],
        answer: "CSS"
    },
    {
        question: "Which language runs in the browser?",
        options: ["JavaScript", "C", "SQL", "PHP"],
        answer: "JavaScript"
    },
    {
        question: "What does CPU stand for?",
        options: [
            "Central Processing Unit",
            "Computer Personal Unit",
            "Control Program Unit",
            "Central Power Unit"
        ],
        answer: "Central Processing Unit"
    },
    {
        question: "Which one is a database?",
        options: ["HTML", "MySQL", "CSS", "Windows"],
        answer: "MySQL"
    }
];

let currentQuizQuestion = 0;
let quizScore = 0;
let quizAnswered = false;

function startQuiz() {
    currentQuizQuestion = 0;
    quizScore = 0;
    quizAnswered = false;
    displayQuizQuestion();
}

function displayQuizQuestion() {
    const questionElement = $("quizQuestion");
    const optionsElement = $("quizOptions");
    const progressElement = $("quizProgress");
    const resultElement = $("quizResult");

    if (!questionElement || !optionsElement) return;

    const current = quizQuestions[currentQuizQuestion];

    if (!current) {
        showQuizResult();
        return;
    }

    quizAnswered = false;

    questionElement.textContent =
        `${currentQuizQuestion + 1}. ${current.question}`;

    optionsElement.innerHTML = "";

    if (progressElement) {
        progressElement.textContent =
            `Question ${currentQuizQuestion + 1} of ${quizQuestions.length}`;
    }

    if (resultElement) resultElement.textContent = "";

    current.options.forEach(option => {
        const button = document.createElement("button");
        button.type = "button";
        button.className = "quiz-option";
        button.textContent = option;

        button.addEventListener("click", () => {
            if (quizAnswered) return;
            quizAnswered = true;

            if (option === current.answer) {
                quizScore++;
                button.classList.add("correct");
            } else {
                button.classList.add("incorrect");

                [...optionsElement.children].forEach(item => {
                    if (item.textContent === current.answer) {
                        item.classList.add("correct");
                    }
                });
            }

            [...optionsElement.children].forEach(item => {
                item.disabled = true;
            });

            const nextButton = $("nextQuizBtn");
            if (nextButton) nextButton.classList.remove("hidden");
        });

        optionsElement.appendChild(button);
    });

    $("nextQuizBtn")?.classList.add("hidden");
}

function nextQuizQuestion() {
    if (!quizAnswered) {
        showMessage("Please select an answer first!");
        return;
    }

    currentQuizQuestion++;
    displayQuizQuestion();
}

function showQuizResult() {
    const questionElement = $("quizQuestion");
    const optionsElement = $("quizOptions");
    const resultElement = $("quizResult");

    if (questionElement) {
        questionElement.textContent = "Quiz Completed!";
    }

    if (optionsElement) optionsElement.innerHTML = "";

    if (resultElement) {
        resultElement.textContent =
            `Your score: ${quizScore} / ${quizQuestions.length}`;
    }

    $("nextQuizBtn")?.classList.add("hidden");
}

safeListen($("startQuizBtn"), "click", startQuiz);
safeListen($("nextQuizBtn"), "click", nextQuizQuestion);

// =============================================
// DAILY GOALS MANAGEMENT
// =============================================

const goalInput = $("goalInput");
const addGoalBtn = $("addGoalBtn");
const goalsList = $("goalsList");

function displayGoals() {
    if (!goalsList) return;

    goalsList.innerHTML = "";

    if (dailyGoals.length === 0) {
        const empty = document.createElement("p");
        empty.className = "empty-goals";
        empty.textContent = "No daily goals yet. Add your first goal!";
        goalsList.appendChild(empty);
    }

    dailyGoals.forEach((goal, index) => {
        const card = document.createElement("div");
        card.className = "goal-item";

        if (goal.completed) {
            card.classList.add("completed");
        }

        const checkbox = document.createElement("input");
        checkbox.type = "checkbox";
        checkbox.checked = Boolean(goal.completed);

        checkbox.addEventListener("change", () => {
            dailyGoals[index].completed = checkbox.checked;
            saveStored("dailyGoals", dailyGoals);
            displayGoals();
            updateStatistics();
            updateDashboardCards();
            updateAchievements();
        });

        const text = document.createElement("span");
        text.className = "goal-text";
        text.textContent = goal.text;

        const deleteBtn = document.createElement("button");
        deleteBtn.type = "button";
        deleteBtn.className = "goal-delete-btn";
        deleteBtn.textContent = "ðŸ—‘ï¸";

        deleteBtn.addEventListener("click", () => {
            dailyGoals.splice(index, 1);
            saveStored("dailyGoals", dailyGoals);
            displayGoals();
            updateStatistics();
            updateDashboardCards();
            updateAchievements();
        });

        card.append(checkbox, text, deleteBtn);
        goalsList.appendChild(card);
    });

    saveStored("dailyGoals", dailyGoals);
}

safeListen(addGoalBtn, "click", () => {
    const text = goalInput?.value.trim();

    if (!text) {
        showMessage("Please enter a goal!");
        return;
    }

    dailyGoals.push({
        text,
        completed: false,
        createdAt: new Date().toISOString()
    });

    saveStored("dailyGoals", dailyGoals);

    if (goalInput) goalInput.value = "";

    displayGoals();
    updateStatistics();
    updateDashboardCards();
    updateAchievements();
});


// =============================================
// STUDY TIMER
// =============================================

const startStudyBtn = $("startStudyBtn");
const pauseStudyBtn = $("stopStudyBtn");
const resetStudyBtn = $("resetStudyBtn");
const timerDisplay = $("studyTimer");
const timerMessage = $("timerMessage");

function updateStudyTimer() {
    if (!timerDisplay) return;

    const hours = Math.floor(studySeconds / 3600);
    const minutes = Math.floor((studySeconds % 3600) / 60);
    const seconds = studySeconds % 60;

    timerDisplay.textContent = [
        String(hours).padStart(2, "0"),
        String(minutes).padStart(2, "0"),
        String(seconds).padStart(2, "0")
    ].join(":");

    updateStatistics();
    updateDashboardCards();
}

function startStudyTimer() {
    if (studyInterval !== null) return;

    if (timerMessage) {
        timerMessage.textContent = "Your study session is running!";
    }

    if (startStudyBtn) startStudyBtn.disabled = true;
    if (pauseStudyBtn) pauseStudyBtn.disabled = false;

    studyInterval = setInterval(() => {
        studySeconds++;

        localStorage.setItem("studySeconds", studySeconds);

        updateStudyTimer();
    }, 1000);
}

function pauseStudyTimer() {
    if (studyInterval !== null) {
        clearInterval(studyInterval);
        studyInterval = null;
    }

    if (timerMessage) {
        timerMessage.textContent = "Your study session is paused.";
    }

    if (startStudyBtn) startStudyBtn.disabled = false;
    if (pauseStudyBtn) pauseStudyBtn.disabled = true;
}

function resetStudyTimer() {
    pauseStudyTimer();

    studySeconds = 0;
    localStorage.setItem("studySeconds", "0");

    updateStudyTimer();

    if (timerMessage) {
        timerMessage.textContent = "Timer reset successfully.";
    }
}

safeListen(startStudyBtn, "click", startStudyTimerWithTracking);
safeListen(pauseStudyBtn, "click", pauseStudyTimer);
safeListen(resetStudyBtn, "click", resetStudyTimer);


// =============================================
// STUDY DATE TRACKING
// =============================================

function getTodayDate() {
    const today = new Date();

    const year = today.getFullYear();
    const month = String(today.getMonth() + 1).padStart(2, "0");
    const day = String(today.getDate()).padStart(2, "0");

    return `${year}-${month}-${day}`;
}

function recordStudyDate() {
    const today = getTodayDate();

    if (!studyDates.includes(today)) {
        studyDates.push(today);
        saveStored("studyDates", studyDates);
    }

    updateAchievements();
}

function calculateStudyStreak() {
    const dates = [...new Set(studyDates)].sort().reverse();

    if (dates.length === 0) return 0;

    const today = new Date(getTodayDate() + "T00:00:00");

    const yesterday = new Date(today);
    yesterday.setDate(yesterday.getDate() - 1);

    const todayString = getTodayDate();

    const yesterdayString =
        `${yesterday.getFullYear()}-${String(yesterday.getMonth() + 1).padStart(2, "0")}-${String(yesterday.getDate()).padStart(2, "0")}`;

    if (
        dates[0] !== todayString &&
        dates[0] !== yesterdayString
    ) {
        return 0;
    }

    let streak = 0;
    let expectedDate = new Date(dates[0] + "T00:00:00");

    for (const date of dates) {
        const expectedString =
            `${expectedDate.getFullYear()}-${String(expectedDate.getMonth() + 1).padStart(2, "0")}-${String(expectedDate.getDate()).padStart(2, "0")}`;

        if (date !== expectedString) break;

        streak++;
        expectedDate.setDate(expectedDate.getDate() - 1);
    }

    return streak;
}


// =============================================
// RECORD STUDY ACTIVITY
// =============================================

const originalStartStudyTimer = startStudyTimer;

function startStudyTimerWithTracking() {
    recordStudyDate();
    originalStartStudyTimer();
}



// =============================================
// ACHIEVEMENTS
// =============================================

function updateAchievements() {
    const completedGoals = dailyGoals.filter(
        goal => goal.completed
    ).length;

    const totalNotes = Object.values(notesBySubject).reduce(
        (total, notes) =>
            total + (Array.isArray(notes) ? notes.length : 0),
        0
    );

    const streak = calculateStudyStreak();

    const achievements = [
        {
            icon: "ðŸ“š",
            title: "First Subject",
            description: "Add your first study subject",
            unlocked: savedSubjects.length >= 1
        },
        {
            icon: "ðŸ“",
            title: "Note Maker",
            description: "Save your first study note",
            unlocked: totalNotes >= 1
        },
        {
            icon: "ðŸŽ¯",
            title: "Goal Achiever",
            description: "Complete your first daily goal",
            unlocked: completedGoals >= 1
        },
        {
            icon: "ðŸ”¥",
            title: "3 Day Streak",
            description: "Study for 3 consecutive days",
            unlocked: streak >= 3
        },
        {
            icon: "ðŸ†",
            title: "10 Notes",
            description: "Create 10 study notes",
            unlocked: totalNotes >= 10
        },
        {
            icon: "ðŸŒŸ",
            title: "5 Subjects",
            description: "Add 5 study subjects",
            unlocked: savedSubjects.length >= 5
        }
    ];

    const container =
        $("achievementsList") || $("achievementsContainer");

    if (!container) return;

    container.innerHTML = "";

    achievements.forEach(achievement => {
        const card = document.createElement("div");

        card.className = "achievement-card";

        if (achievement.unlocked) {
            card.classList.add("unlocked");
        } else {
            card.classList.add("locked");
        }

        const icon = document.createElement("div");
        icon.className = "achievement-icon";
        icon.textContent = achievement.icon;

        const title = document.createElement("h4");
        title.textContent = achievement.title;

        const description = document.createElement("p");
        description.textContent = achievement.description;

        const status = document.createElement("span");
        status.className = "achievement-status";
        status.textContent = achievement.unlocked
            ? "Unlocked âœ“"
            : "Locked";

        card.append(icon, title, description, status);
        container.appendChild(card);
    });

    if ($("streakCount")) {
        $("streakCount").textContent = streak;
    }

    if ($("achievementCount")) {
        $("achievementCount").textContent =
            achievements.filter(item => item.unlocked).length;
    }
}


// =============================================
// INITIAL DASHBOARD REFRESH
// =============================================

function refreshDashboardData() {
    displayGoals();
    displaySubjects();
    updateStudyTimer();
    updateStatistics();
    updateDashboardCards();
    updateAchievements();
}

// Record a study day when the timer is started.
// =============================================
// INITIAL DASHBOARD REFRESH
// =============================================

// =============================================
// PART 3 â€” STUDY PLANNER
// =============================================

// DOM ELEMENTS
const plannerForm = $("plannerForm");
const plannerTaskList =
    $("plannerTaskList") ||
    $("plannerTasksList") ||
    $("plannerScheduleList");

const plannerFilter = $("plannerFilter");

const plannerTitleInput = $("plannerTask");
const plannerSubjectInput =
    $("plannerSubject") ||
    $("taskSubject");

const plannerDateInput =
    $("plannerDate") ||
    $("taskDate");

const plannerTimeInput =
    $("plannerTime") ||
    $("taskTime");

const plannerDurationInput =
    $("plannerDuration") ||
    $("taskDuration");

const plannerPriorityInput =
    $("plannerPriority") ||
    $("taskPriority");
const plannerSubmitBtn = $("addPlannerTask");
let editingPlannerTaskId = null;


// =============================================
// SAVE PLANNER TASKS
// =============================================

function savePlannerTasks() {
    saveStored("plannerTasks", plannerTasks);
}

// =============================================
// LOAD PLANNER TASKS FROM DATABASE
// =============================================
// =============================================
// ESCAPE PLANNER TEXT
// =============================================

function escapePlannerText(value) {
    const characters = {
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    };

    return String(value ?? "").replace(/[&<>"']/g, character => {
        return characters[character];
    });
}
async function loadPlannerTasksFromDatabase() {
    const studentId = localStorage.getItem("studentId");

    if (!studentId) {
        console.warn("Student ID not found.");
        return;
    }

    try {
        const response = await fetch(
            `http://127.0.0.1:5050/api/study-plans/${studentId}`
        );

        if (!response.ok) {
            throw new Error("Unable to load planner tasks.");
        }

        const plans = await response.json();

        plannerTasks = plans.map(plan => {
            const oldTask = plannerTasks.find(
                item => String(item.id) === String(plan.id)
            );

            return {
                id: plan.id,
                title: plan.task,
                subject: plan.subject,
                date: plan.study_date,
                completed: plan.status === "Completed",
                time: oldTask?.time || "",
                duration: oldTask?.duration || 30,
                priority: oldTask?.priority || "medium"
            };
        });

        savePlannerTasks();
        displayPlannerTasks();
        updatePlannerStatistics();

    } catch (error) {
        console.error("Load planner tasks error:", error);
        showMessage("Unable to load study tasks.", "error");
    }
}


// =============================================
// DISPLAY PLANNER TASKS
// =============================================

function displayPlannerTasks() {

    if (!plannerTaskList) return;

    const filter = plannerFilter?.value || "all";

    const today = new Date();
    const todayString = [
        today.getFullYear(),
        String(today.getMonth() + 1).padStart(2, "0"),
        String(today.getDate()).padStart(2, "0")
    ].join("-");

    let filteredTasks = [...plannerTasks];

    if (filter === "today") {
        filteredTasks = filteredTasks.filter(
            task => task.date === todayString
        );
    } else if (filter === "upcoming") {
        filteredTasks = filteredTasks.filter(
            task => task.date > todayString && !task.completed
        );
    } else if (filter === "completed") {
        filteredTasks = filteredTasks.filter(
            task => task.completed
        );
    }

    filteredTasks.sort((a, b) =>
        (a.date || "").localeCompare(b.date || "")
    );

    if (filteredTasks.length === 0) {
        plannerTaskList.innerHTML = `
            <div class="planner-empty-state">
                <p>No tasks found.</p>
                <span>Add a new study task to get started!</span>
            </div>
        `;
        return;
    }

    plannerTaskList.innerHTML = filteredTasks.map(task => `
        <div class="planner-task-card ${task.completed ? "completed" : ""}">

            <div class="planner-task-info">
                <h4>${escapePlannerText(task.title)}</h4>

                <p>
                    Subject: ${escapePlannerText(task.subject || "General Study")}
                </p>

                <p>
                    Date: ${escapePlannerText(task.date || "")}
                </p>

                <p>
                    ${task.time ? "Time: " + escapePlannerText(task.time) + " | " : ""}
                    Duration: ${Number(task.duration) || 30} minutes
                </p>

                <span class="planner-task-status">
                    ${task.completed ? "Completed" : "Pending"}
                </span>
            </div>

            <div class="planner-task-actions">

                <button
                    type="button"
                    class="complete-planner-task"
                    data-action="complete"
                    data-id="${task.id}">
                    ${task.completed ? "Undo" : "Complete"}
                </button>

                <button
                    type="button"
                    data-action="edit"
                    data-id="${task.id}">
                    Edit
                </button>

                <button
                    type="button"
                    class="delete-planner-task"
                    data-action="delete"
                    data-id="${task.id}">
                    Delete
                </button>

            </div>
        </div>
    `).join("");
    }
// =============================================
// ADD / UPDATE TASK
// =============================================

async function handlePlannerSubmit(event) {
    if (event) {
        event.preventDefault();
    }

    if (!plannerTitleInput || !plannerDateInput) {
        showMessage("Planner form fields are missing.", "error");
        return;
    }

    const title = plannerTitleInput.value.trim();

    const subject = plannerSubjectInput
        ? plannerSubjectInput.value.trim()
        : "";

    const date = plannerDateInput.value;

    const time = plannerTimeInput
        ? plannerTimeInput.value
        : "";

    const duration = plannerDurationInput
        ? Number(plannerDurationInput.value) || 30
        : 30;

    const priority = plannerPriorityInput
        ? plannerPriorityInput.value
        : "medium";

    if (!title || !date) {
        showMessage("Please enter task title and date.", "error");
        return;
    }

    // UPDATE EXISTING TASK
    if (editingPlannerTaskId !== null) {

        const taskIndex = plannerTasks.findIndex(
            task => String(task.id) === String(editingPlannerTaskId)
        );

        if (taskIndex === -1) {
            showMessage("Task not found.", "error");
            return;
        }

        try {
            const response = await fetch(
                `http://127.0.0.1:5050/api/study-plans/${editingPlannerTaskId}`,
                {
                    method: "PUT",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify({
                        task: title,
                        subject: subject || "General Study",
                        study_date: date
                    })
                }
            );

            if (!response.ok) {
                throw new Error("Unable to update task in database.");
            }

            plannerTasks[taskIndex] = {
                ...plannerTasks[taskIndex],
                title,
                subject: subject || "General Study",
                date,
                time,
                duration,
                priority
            };

            showMessage("Task updated successfully!");

        } catch (error) {
            console.error("Task update error:", error);
            showMessage("Unable to update task in database.", "error");
            return;
        }

        editingPlannerTaskId = null;

    } else {

        // ADD NEW TASK
        const studentId = localStorage.getItem("studentId");

        if (!studentId) {
            showMessage("Student ID not found. Please login again.", "error");
            return;
        }

        try {
            const response = await fetch(
                "http://127.0.0.1:5050/api/study-plans",
                {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify({
                        student_id: Number(studentId),
                        subject: subject || "General Study",
                        task: title,
                        study_date: date
                    })
                }
            );

            if (!response.ok) {
                throw new Error("Unable to save task to database.");
            }

            await loadPlannerTasksFromDatabase();

            showMessage("New task saved successfully!");

        } catch (error) {
            console.error("Task save error:", error);
            showMessage("Unable to save task. Check API server.", "error");
            return;
        }
    }

    savePlannerTasks();
    displayPlannerTasks();
    updatePlannerStatistics();

    if (plannerForm) {
        plannerForm.reset();
    }

    if (plannerSubmitBtn) {
        plannerSubmitBtn.textContent = "Add Task";
    }
}


// =============================================
// EDIT PLANNER TASK
// =============================================

function editPlannerTask(taskId) {

    const task = plannerTasks.find(
        item => String(item.id) === String(taskId)
    );

    if (!task) return;

    editingPlannerTaskId = task.id;

    if (plannerTitleInput) {
        plannerTitleInput.value = task.title;
    }

    if (plannerSubjectInput) {
        plannerSubjectInput.value = task.subject || "";
    }

    if (plannerDateInput) {
        plannerDateInput.value = task.date;
    }

    if (plannerTimeInput) {
        plannerTimeInput.value = task.time || "";
    }

    if (plannerDurationInput) {
        plannerDurationInput.value = task.duration || 30;
    }

    if (plannerPriorityInput) {
        plannerPriorityInput.value = task.priority || "medium";
    }

    if (plannerSubmitBtn) {
        plannerSubmitBtn.textContent = "Update Task";
    }

    if (plannerForm) {
        plannerForm.scrollIntoView({
            behavior: "smooth",
            block: "center"
        });
    }
}

// =============================================
// DELETE PLANNER TASK
// =============================================

async function deletePlannerTask(taskId) {
    const confirmed = confirm(
        "Are you sure you want to delete this task?"
    );

    if (!confirmed) return;

    try {
        const response = await fetch(
            `http://127.0.0.1:5050/api/study-plans/${taskId}`,
            {
                method: "DELETE"
            }
        );

        if (!response.ok) {
            throw new Error("Unable to delete task from database.");
        }

        plannerTasks = plannerTasks.filter(
            task => String(task.id) !== String(taskId)
        );

        savePlannerTasks();
        displayPlannerTasks();
        updatePlannerStatistics();

        showMessage("Task deleted successfully!");

    } catch (error) {
        console.error("Delete task error:", error);
        showMessage("Unable to delete task from database.", "error");
    }
}


// =============================================
// COMPLETE / UNDO TASK
// =============================================

// =============================================
// COMPLETE / UNDO TASK
// =============================================

async function togglePlannerTask(taskId) {
    const task = plannerTasks.find(
        item => String(item.id) === String(taskId)
    );

    if (!task) return;

    const newStatus = task.completed ? "Pending" : "Completed";

    try {
        const response = await fetch(
            `http://127.0.0.1:5050/api/study-plans/${taskId}`,
            {
                method: "PUT",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    status: newStatus
                })
            }
        );

        if (!response.ok) {
            throw new Error("Unable to update task status.");
        }

        task.completed = newStatus === "Completed";

        savePlannerTasks();
        displayPlannerTasks();
        updatePlannerStatistics();

        showMessage(
            task.completed
                ? "Great! Task completed."
                : "Task moved back to pending."
        );

    } catch (error) {
        console.error("Task status update error:", error);
        showMessage("Unable to update task status in database.", "error");
    }
}


// =============================================
// TASK BUTTON EVENTS
// =============================================

safeListen(plannerTaskList, "click", function(event) {
    const button = event.target.closest("button[data-action]");

    if (!button) return;

    const taskId = button.dataset.id;
    const action = button.dataset.action;

    if (action === "complete") {
        togglePlannerTask(taskId);
    } else if (action === "edit") {
        editPlannerTask(taskId);
    } else if (action === "delete") {
        deletePlannerTask(taskId);
    }
});


// =============================================
// PLANNER STATISTICS
// =============================================

function updatePlannerStatistics() {
    const total = plannerTasks.length;

    const completed = plannerTasks.filter(
        task => task.completed
    ).length;

    const pending = total - completed;

    const progress = total > 0
        ? Math.round((completed / total) * 100)
        : 0;

    const totalElement =
        $("plannerTotalTasks") ||
        $("totalPlannerTasks");

    const completedElement =
        $("plannerCompletedTasks") ||
        $("completedPlannerTasks");

    const pendingElement =
        $("plannerPendingTasks") ||
        $("pendingPlannerTasks");

    const progressElement =
        $("plannerProgress") ||
        $("plannerProgressValue");

    if (totalElement) {
        totalElement.textContent = total;
    }

    if (completedElement) {
        completedElement.textContent = completed;
    }

    if (pendingElement) {
        pendingElement.textContent = pending;
    }

    if (progressElement) {
        if (progressElement.tagName === "PROGRESS") {
            progressElement.value = progress;
        } else {
            progressElement.textContent = progress + "%";
        }
    }

    const progressBar =
        $("plannerProgressBar");

    if (progressBar) {
        progressBar.style.width = progress + "%";
    }
}


// =============================================
// FILTER TASKS
// =============================================

safeListen(plannerFilter, "change", displayPlannerTasks);


// =============================================
// FORM SUBMISSION
// =============================================

safeListen(plannerForm, "submit", handlePlannerSubmit);


// =============================================
// INITIALIZE STUDY PLANNER
// =============================================

displayPlannerTasks();
updatePlannerStatistics();

// =============================================
// PART 4 â€” ADVANCED STUDY PLANNER
// CALENDAR + WEEKLY SCHEDULE
// =============================================


// =============================================
// PART 4 â€” ADVANCED STUDY PLANNER
// MATCHED WITH YOUR INDEX.HTML
// =============================================

const calendarGrid = $("calendarGrid");
const calendarMonthLabel = $("calendarMonthLabel");
const calendarPrevBtn = $("calendarPrevBtn");
const calendarNextBtn = $("calendarNextBtn");

const weeklyScheduleList = $("weeklyScheduleList");
const weeklyScheduleLabel = $("weeklyScheduleLabel");
const weeklyPrevBtn = $("weeklyPrevBtn");
const weeklyNextBtn = $("weeklyNextBtn");

// PLANNER FORM ELEMENTS


let calendarDate = new Date();
let selectedCalendarDate = getTodayDate();
let weeklyOffset = 0;


// =============================================
// DATE HELPERS
// =============================================

function formatCalendarDate(date) {
    const year = date.getFullYear();
    const month = String(date.getMonth() + 1).padStart(2, "0");
    const day = String(date.getDate()).padStart(2, "0");

    return `${year}-${month}-${day}`;
}

function parseCalendarDate(dateString) {
    const [year, month, day] = dateString.split("-").map(Number);
    return new Date(year, month - 1, day);
}


// =============================================
// LEARNOVA AI â€” ADVANCED STUDY PLANNER
// CALENDAR + WEEKLY SCHEDULE + SUBJECT DROPDOWN
// =============================================


// =============================================
// CALENDAR DISPLAY
// =============================================

function displayCalendar() {
    if (!calendarGrid) return;

    const year = calendarDate.getFullYear();
    const month = calendarDate.getMonth();

    const firstDay = new Date(year, month, 1).getDay();
    const totalDays = new Date(year, month + 1, 0).getDate();

    const startingDay = (firstDay + 6) % 7;

    if (calendarMonthLabel) {
        calendarMonthLabel.textContent =
            calendarDate.toLocaleDateString("en-US", {
                month: "long",
                year: "numeric"
            });
    }

    let html = "";

    for (let i = 0; i < startingDay; i++) {
        html += `<div class="calendar-day empty"></div>`;
    }

    const today = getTodayDate();

    for (let day = 1; day <= totalDays; day++) {

        const dateString = formatCalendarDate(
            new Date(year, month, day)
        );

        const dayTasks = plannerTasks.filter(
            task => task.date === dateString
        );

        const classes = [
            "calendar-day",
            dateString === today ? "today" : "",
            dateString === selectedCalendarDate ? "selected" : "",
            dayTasks.length ? "has-tasks" : ""
        ].filter(Boolean).join(" ");

        html += `
            <button
                type="button"
                class="${classes}"
                data-calendar-date="${dateString}">

                <span class="calendar-day-number">${day}</span>

                ${dayTasks.length ? `
                    <span class="calendar-task-count">
                        ${dayTasks.length}
                    </span>
                ` : ""}

            </button>
        `;
    }
console.log("Calendar HTML:", html);
console.log("Calendar Grid:", calendarGrid);
    calendarGrid.innerHTML = html;
}


// =============================================
// CALENDAR MONTH NAVIGATION
// =============================================

safeListen(calendarPrevBtn, "click", function() {
    calendarDate.setMonth(calendarDate.getMonth() - 1);
    displayCalendar();
});

safeListen(calendarNextBtn, "click", function() {
    calendarDate.setMonth(calendarDate.getMonth() + 1);
    displayCalendar();
});


// =============================================
// CALENDAR DATE SELECTION
// =============================================

safeListen(calendarGrid, "click", function(event) {

    const button = event.target.closest(
        "button[data-calendar-date]"
    );

    if (!button) return;

    selectedCalendarDate = button.dataset.calendarDate;

    displayCalendar();

    const selectedTasks = plannerTasks.filter(
        task => task.date === selectedCalendarDate
    );

    let detailBox = $("calendarSelectedTasks");

    if (!detailBox) {
        detailBox = document.createElement("div");
        detailBox.id = "calendarSelectedTasks";
        detailBox.className = "weekly-schedule-card";

        calendarGrid.insertAdjacentElement(
            "afterend",
            detailBox
        );
    }

    detailBox.innerHTML = `
        <h3>
            Tasks for ${
                parseCalendarDate(selectedCalendarDate).toDateString()
            }
        </h3>

        ${
            selectedTasks.length
                ? selectedTasks.map(task => `
                    <p>
                        ${escapePlannerText(task.title)}
                        â€” ${task.completed ? "Completed" : "Pending"}
                    </p>
                `).join("")
                : "<p>No tasks planned for this date.</p>"
        }
    `;
});


// =============================================
// WEEKLY SCHEDULE
// =============================================

function displayWeeklySchedule() {

    if (!weeklyScheduleList) return;

    const today = new Date();

    const currentDay = today.getDay();

    const mondayOffset = currentDay === 0
        ? -6
        : 1 - currentDay;

    const monday = new Date(today);

    monday.setDate(
        today.getDate() + mondayOffset + (weeklyOffset * 7)
    );

    const sunday = new Date(monday);

    sunday.setDate(monday.getDate() + 6);

    if (weeklyScheduleLabel) {
        weeklyScheduleLabel.textContent =
            `${monday.toLocaleDateString("en-US", {
                month: "short",
                day: "numeric"
            })} - ${sunday.toLocaleDateString("en-US", {
                month: "short",
                day: "numeric",
                year: "numeric"
            })}`;
    }

    let html = "";

    for (let i = 0; i < 7; i++) {

        const date = new Date(monday);

        date.setDate(monday.getDate() + i);

        const dateString = formatCalendarDate(date);

        const tasks = plannerTasks.filter(
            task => task.date === dateString
        );

        const isToday = dateString === getTodayDate();

        html += `
            <div class="weekly-day-row ${isToday ? "is-today" : ""}">

                <div class="weekly-day-label">
                    <strong>
                        ${date.toLocaleDateString("en-US", {
                            weekday: "long"
                        })}
                    </strong>

                    <span>
                        ${date.toLocaleDateString("en-US", {
                            day: "numeric",
                            month: "short"
                        })}
                    </span>
                </div>

                <div class="weekly-day-tasks">

                    ${
                        tasks.length
                            ? tasks.map(task => `
                                <div class="weekly-task-item ${
                                    task.completed ? "completed" : ""
                                }">

                                    <div>
                                        <strong>
                                            ${escapePlannerText(task.title)}
                                        </strong>

                                        <p>
                                            ${escapePlannerText(task.subject || "Study")}
                                            ${task.time ? " â€¢ " + task.time : ""}
                                        </p>
                                    </div>

                                </div>
                            `).join("")
                            : `<span class="weekly-empty">No tasks planned</span>`
                    }

                </div>

            </div>
        `;
    }

    weeklyScheduleList.innerHTML = html;
}


// =============================================
// WEEKLY NAVIGATION
// =============================================

safeListen(weeklyPrevBtn, "click", function() {
    weeklyOffset--;
    displayWeeklySchedule();
});

safeListen(weeklyNextBtn, "click", function() {
    weeklyOffset++;
    displayWeeklySchedule();
});


// =============================================
// REFRESH ADVANCED PLANNER
// =============================================

function refreshAdvancedPlanner() {
    displayCalendar();
    displayWeeklySchedule();
}


// =============================================
// UPDATE WHEN TASKS CHANGE
// =============================================

const previousDisplayPlannerTasks = displayPlannerTasks;

displayPlannerTasks = function() {
    previousDisplayPlannerTasks();
    refreshAdvancedPlanner();
};


// =============================================
// POPULATE PLANNER SUBJECT DROPDOWN
// =============================================

function populatePlannerSubjects() {

    const subjectDropdown =
        $("plannerSubject") ||
        $("taskSubject");

    if (!subjectDropdown) return;

    if (subjectDropdown.tagName !== "SELECT") return;

    const previousValue = subjectDropdown.value;

    subjectDropdown.innerHTML =
        '<option value="">Select Subject</option>';

    savedSubjects.forEach(subject => {

        const subjectName =
            typeof subject === "string"
                ? subject
                : subject.name;

        if (!subjectName) return;

        const option = document.createElement("option");

        option.value = subjectName;
        option.textContent = subjectName;

        subjectDropdown.appendChild(option);
    });

    if (previousValue) {
        subjectDropdown.value = previousValue;
    }
}


// =============================================
// INITIALIZE ADVANCED PLANNER
// =============================================

refreshAdvancedPlanner();
// =============================================

// =============================================
// LEARNOVA - AVATAR SELECTION SYSTEM
// =============================================

const avatarOptions = document.querySelectorAll(".avatar-option");
const selectedAvatarPreview = $("selectedAvatarPreview");
const selectedAvatarName = $("selectedAvatarName");
const saveAvatarBtn = $("saveAvatarBtn");

const avatarNames = {
    girl1: "Emily",
    boy1: "Alex",
    girl2: "Sophia",
    boy2: "Ryan",
    girl3: "Mia",
    boy3: "Noah"
};

let selectedAvatar = localStorage.getItem("selectedAvatar") || "girl1";

function updateAvatarPreview(avatarId) {
    const option = document.querySelector(
        `.avatar-option[data-avatar="${avatarId}"]`
    );

    if (!option) return;

    const art = option.querySelector(".avatar-art");

    if (selectedAvatarPreview && art) {
        selectedAvatarPreview.innerHTML = "";
        selectedAvatarPreview.appendChild(art.cloneNode(true));
    }

    if (selectedAvatarName) {
        selectedAvatarName.textContent = avatarNames[avatarId];
    }

    avatarOptions.forEach(item => {
        item.classList.toggle("active", item.dataset.avatar === avatarId);
    });
}

function updateWelcomeAvatar(avatarId) {
    const option = document.querySelector(
        `.avatar-option[data-avatar="${avatarId}"]`
    );

    const welcomeAvatar = $("welcomeAvatar");
    const art = option?.querySelector(".avatar-art");

    if (!welcomeAvatar || !art) return;

    welcomeAvatar.innerHTML = "";
    welcomeAvatar.appendChild(art.cloneNode(true));
}

avatarOptions.forEach(option => {
    option.addEventListener("click", () => {
        selectedAvatar = option.dataset.avatar;
        updateAvatarPreview(selectedAvatar);
    });
});

if (saveAvatarBtn) {
    saveAvatarBtn.addEventListener("click", () => {
        localStorage.setItem("selectedAvatar", selectedAvatar);
        updateWelcomeAvatar(selectedAvatar);
        alert("Avatar saved successfully!");
    });
}

if (!avatarNames[selectedAvatar]) {
    selectedAvatar = "girl1";
}

updateAvatarPreview(selectedAvatar);
updateWelcomeAvatar(selectedAvatar);
// =============================================
// RESTORE LOGIN SESSION
// =============================================

const savedStudentId = localStorage.getItem("studentId");

if (savedStudentId) {
    const savedName = localStorage.getItem("studentName");
    const savedEmail = localStorage.getItem("studentEmail");

    updateStudentProfile(savedName, savedEmail);
    showDashboard();
}
// =============================================
// CUSTOM PROFILE PHOTO UPLOAD
// =============================================
const avatarMediaInput = $("avatarMediaInput");
const mediaAvatarPreview = $("mediaAvatarPreview");

let customAvatarImage = localStorage.getItem("customAvatarImage") || "";

if (avatarMediaInput) {
    avatarMediaInput.addEventListener("change", function () {
        const file = this.files?.[0];

        if (!file) return;

        if (!file.type.startsWith("image/")) {
            alert("Please select an image file.");
            return;
        }

        if (file.size > 5 * 1024 * 1024) {
            alert("Please choose an image smaller than 5 MB.");
            this.value = "";
            return;
        }

        const reader = new FileReader();

        reader.onload = function (event) {
            customAvatarImage = event.target.result;

            mediaAvatarPreview.innerHTML = `
                <img src="${customAvatarImage}"
                     alt="Custom avatar preview"
                     style="width:110px;height:110px;object-fit:cover;border-radius:50%;border:3px solid #a78bfa;">
                <p>Photo selected successfully!</p>
            `;

            selectedAvatarName.textContent = "My Photo";
            selectedAvatarPreview.innerHTML = `
                <img src="${customAvatarImage}"
                     alt="Custom avatar"
                     style="width:110px;height:110px;object-fit:cover;border-radius:50%;">
            `;

            avatarOptions.forEach(item => item.classList.remove("active"));
            selectedAvatar = "custom";
        };

        reader.readAsDataURL(file);
    });
}

// Restore previously saved custom photo
if (customAvatarImage && mediaAvatarPreview) {
    mediaAvatarPreview.innerHTML = `
        <img src="${customAvatarImage}"
             alt="Saved custom avatar"
             style="width:110px;height:110px;object-fit:cover;border-radius:50%;">
    `;
}

// Save custom photo
if (saveAvatarBtn) {
    saveAvatarBtn.addEventListener("click", function () {
        if (selectedAvatar === "custom" && customAvatarImage) {
            localStorage.setItem("customAvatarImage", customAvatarImage);
            localStorage.setItem("selectedAvatar", "custom");

            const welcomeAvatar = $("welcomeAvatar");
            if (welcomeAvatar) {
                welcomeAvatar.innerHTML = `
                    <img src="${customAvatarImage}"
                         alt="My profile photo"
                         style="width:48px;height:48px;object-fit:cover;border-radius:50%;">
                `;
            }

            alert("Your profile photo has been saved!");
        }
    });
}


// RESTORE CUSTOM PHOTO AFTER PAGE RELOAD
if (selectedAvatar === "custom" && customAvatarImage) {
    if (selectedAvatarName) selectedAvatarName.textContent = "My Photo";

    if (selectedAvatarPreview) {
        selectedAvatarPreview.innerHTML = `<img src="${customAvatarImage}" alt="My Photo" style="width:110px;height:110px;object-fit:cover;border-radius:50%;">`;
    }

    if ($("welcomeAvatar")) {
        $("welcomeAvatar").innerHTML = `<img src="${customAvatarImage}" alt="My Photo" style="width:48px;height:48px;object-fit:cover;border-radius:50%;">`;
    }

    if (mediaAvatarPreview) {
        mediaAvatarPreview.innerHTML = `<img src="${customAvatarImage}" alt="My Photo" style="width:110px;height:110px;object-fit:cover;border-radius:50%;">`;
    }

    avatarOptions.forEach(item => item.classList.remove("active"));
}

// =============================================
// APPLY CUSTOM PHOTO TO ALL PROFILE AVATARS
// =============================================
function renderCustomAvatarEverywhere() {
    if (!customAvatarImage) return;

    const imageHTML = `
        <img src="${customAvatarImage}" alt="My Profile"
             style="width:100%;height:100%;object-fit:cover;object-position:center;border-radius:50%;display:block;">
    `;

    ["welcomeAvatar", "profileAvatar", "topbarAvatar"].forEach(id => {
        const element = $(id);
        if (element) {
            element.innerHTML = imageHTML;
            element.style.overflow = "hidden";
            element.style.borderRadius = "50%";
        }
    });
}

// Apply after custom photo is saved
if (saveAvatarBtn) {
    saveAvatarBtn.addEventListener("click", function () {
        if (selectedAvatar === "custom" && customAvatarImage) {
            renderCustomAvatarEverywhere();
        }
    });
}

// Restore photo after page reload
if (localStorage.getItem("selectedAvatar") === "custom") {
    renderCustomAvatarEverywhere();
}


