
import tkinter as tk
from tkinter import messagebox, simpledialog
import random
import json
import time
import threading
import os
QUESTIONS_FILE = "questions.json"
RESULTS_FILE = "results.json"
STUDENTS_FILE = "students.json"
def load_json(file_path):
    if os.path.exists(file_path):
        with open(file_path, "r") as f:
            return json.load(f)
    else:
        return {}
questions = load_json(QUESTIONS_FILE)
results = load_json(RESULTS_FILE)
students = load_json(STUDENTS_FILE)
def add_question():
    q = simpledialog.askstring("Add Question", "Enter the question:")
    a = simpledialog.askstring("Add Answer", "Enter the answer:")
    marks = simpledialog.askinteger("Marks", "Enter marks for this question:")
    if q and a and marks:
        questions[q] = {"answer": a.lower(), "marks": marks}
        with open(QUESTIONS_FILE, "w") as f:
            json.dump(questions, f)
        messagebox.showinfo("Success", "Question added!")
def admin_panel():
    admin_win = tk.Toplevel(root)
    admin_win.title("Admin Panel")
    tk.Button(admin_win, text="Add Question", command=add_question, width=20).pack(pady=10)
    tk.Label(admin_win, text="Admin can add more features here").pack(pady=5)
class Quiz:
    def __init__(self, master, student_name, quiz_length):
        self.master = master
        self.student_name = student_name
        self.score = 0
        self.current = 0
        self.time_per_question = 15  # seconds
        self.quiz_length = min(quiz_length, len(questions))
        self.questions_list = random.sample(list(questions.items()), self.quiz_length)
        self.total_questions = len(self.questions_list)
        self.timer_thread = None
        self.remaining_time = self.time_per_question
        self.question_label = tk.Label(master, text="", wraplength=400, font=("Arial", 14))
        self.question_label.pack(pady=20)
        self.answer_entry = tk.Entry(master, font=("Arial", 12))
        self.answer_entry.pack(pady=10)
        self.submit_btn = tk.Button(master, text="Submit", command=self.submit_answer)
        self.submit_btn.pack(pady=5)
        self.timer_label = tk.Label(master, text=f"Time left: {self.time_per_question} sec", font=("Arial", 12))
        self.timer_label.pack(pady=5)
        self.display_question()
    def display_question(self):
        if self.current < self.total_questions:
            self.remaining_time = self.time_per_question
            self.question_label.config(text=f"Q{self.current + 1}: {self.questions_list[self.current][0]}")
            self.answer_entry.delete(0, tk.END)
            self.run_timer()
        else:
            self.show_result()
    def run_timer(self):
        def countdown():
            while self.remaining_time > 0:
                self.timer_label.config(text=f"Time left: {self.remaining_time} sec")
                time.sleep(1)
                self.remaining_time -= 1
            if self.remaining_time <= 0 and self.current < self.total_questions:
                messagebox.showinfo("Time's Up", "Moving to next question!")
                self.current += 1
                self.display_question()
        self.timer_thread = threading.Thread(target=countdown)
        self.timer_thread.daemon = True
        self.timer_thread.start()

    def submit_answer(self):
        if self.current >= self.total_questions:
            return
        user_ans = self.answer_entry.get().lower()
        correct_ans = self.questions_list[self.current][1]["answer"]
        marks = self.questions_list[self.current][1]["marks"]
        if user_ans == correct_ans:
            self.score += marks
        else:
            self.score -= 0.25 * marks  # negative marking
        self.current += 1
        self.display_question()

    def show_result(self):
        percentage = max((self.score / sum([q[1]["marks"] for q in self.questions_list])) * 100, 0)
        if percentage >= 80:
            grade = "A"
        elif percentage >= 60:
            grade = "B"
        elif percentage >= 40:
            grade = "C"
        else:
            grade = "F"
        messagebox.showinfo("Quiz Completed", f"Score: {self.score}\nPercentage: {percentage:.2f}%\nGrade: {grade}")
        student_result = {
            "name": self.student_name,
            "score": self.score,
            "percentage": percentage,
            "grade": grade
        }
        all_results = results.get(self.student_name, [])
        all_results.append(student_result)
        results[self.student_name] = all_results
        with open(RESULTS_FILE, "w") as f:
            json.dump(results, f)
        self.master.destroy()
def show_leaderboard():
    lb_win = tk.Toplevel(root)
    lb_win.title("Leaderboard")
    lb_win.geometry("400x400")
    tk.Label(lb_win, text="Leaderboard - Top Students", font=("Arial", 16)).pack(pady=10)

    
    leaderboard = []
    for student, attempts in results.items():
        for attempt in attempts:
            leaderboard.append({"name": student, "score": attempt["score"], "percentage": attempt["percentage"], "grade": attempt["grade"]})
    
    
    leaderboard.sort(key=lambda x: x["score"], reverse=True)
    
   
    for idx, entry in enumerate(leaderboard[:10], start=1):
        tk.Label(lb_win, text=f"{idx}. {entry['name']} - Score: {entry['score']} | %: {entry['percentage']:.2f} | Grade: {entry['grade']}", font=("Arial", 12)).pack(pady=2)

def student_login():
    student_name = simpledialog.askstring("Student Login", "Enter your name:")
    if not student_name:
        return
    students[student_name] = True
    with open(STUDENTS_FILE, "w") as f:
        json.dump(students, f)
    
    quiz_length = simpledialog.askinteger("Quiz Length", "How many questions do you want in the quiz?", minvalue=1, maxvalue=len(questions))
    if not quiz_length:
        return
    Quiz(root, student_name, quiz_length)

root = tk.Tk()
root.title("Smart Quiz Evaluation System")
root.geometry("550x500")

tk.Label(root, text="Welcome to Smart Quiz", font=("Arial", 20)).pack(pady=20)
tk.Button(root, text="Student Login & Start Quiz", command=student_login, width=25, height=2).pack(pady=10)
tk.Button(root, text="Admin Panel", command=admin_panel, width=25, height=2).pack(pady=10)
tk.Button(root, text="Leaderboard", command=show_leaderboard, width=25, height=2).pack(pady=10)

root.mainloop()
