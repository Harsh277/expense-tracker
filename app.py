import os
from functools import wraps

from dotenv import load_dotenv
from flask import Flask, render_template, request, redirect, url_for, session
from flask_session import Session
from datetime import datetime

import tracker
from database import get_budgets, set_budget, get_spent_this_month, delete_expense, update_expense
from live_data import get_usd_inr_rate
from scraper import get_all_posts
import scraper
from post_generator import generate_post

load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", os.urandom(24))

app.config["SESSION_TYPE"] = "filesystem"
app.config["SESSION_PERMANENT"] = False
Session(app)

LOGIN_PASSWORD = os.environ.get("LOGIN_PASSWORD", "")


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get("logged_in") is not True:
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated_function


@app.template_filter('format_datetime')
def format_datetime(iso_string):
    if not iso_string:
        return 'N/A'
    try:
        dt = datetime.fromisoformat(iso_string)
        hour = dt.hour
        ampm = 'AM' if hour < 12 else 'PM'
        hour12 = hour if hour == 0 else (hour if hour <= 12 else hour - 12)
        if hour == 0:
            hour12 = 12
        elif hour > 12:
            hour12 = hour - 12
        return f"{dt.day} {dt.strftime('%b')} {dt.year}, {hour12}:{dt.strftime('%M')} {ampm}"
    except ValueError:
        return iso_string


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()
        
        if username == "admin" and password == LOGIN_PASSWORD:
            session["logged_in"] = True
            session["username"] = username
            return redirect(url_for("index"))
        else:
            error = "Invalid username or password"
    
    return render_template("login.html", error=error)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/")
@login_required
def index():
    expenses = tracker.load_expenses()
    total_amount = sum(e["amount"] for e in expenses)
    total_count = len(expenses)
    
    category_totals = {}
    for expense in expenses:
        cat = expense["category"]
        category_totals[cat] = category_totals.get(cat, 0) + expense["amount"]
    
    for expense in expenses:
        expense["formatted_timestamp"] = tracker.format_timestamp(expense["timestamp"])
    
    budgets = get_budgets()
    spent_this_month = get_spent_this_month()
    
    budget_data = []
    for category, limit in budgets.items():
        spent = spent_this_month.get(category, 0)
        percent = (spent / limit * 100) if limit > 0 else 0
        if percent < 80:
            status = "green"
        elif percent <= 100:
            status = "orange"
        else:
            status = "red"
        budget_data.append({
            "category": category,
            "limit": limit,
            "spent": spent,
            "percent": percent,
            "status": status,
            "over": spent > limit
        })
    
    return render_template("index.html", 
                         expenses=reversed(expenses),
                         total_amount=total_amount,
                         total_count=total_count,
                         category_totals=category_totals,
                         budget_data=budget_data,
                         live_rates=get_usd_inr_rate())


@app.route("/add", methods=["POST"])
@login_required
def add():
    description = request.form.get("description", "").strip()
    amount = request.form.get("amount", "").strip()
    category = request.form.get("category", "").strip()
    
    if not description:
        return "Description is required", 400
    if not category:
        return "Category is required", 400
    
    try:
        amount = float(amount)
    except ValueError:
        return "Amount must be a valid number", 400
    
    if amount <= 0:
        return "Amount must be positive", 400
    
    tracker.add_expense(description, amount, category)
    return redirect(url_for("index"))


@app.route("/filter/<category>")
@login_required
def filter_by_category(category):
    expenses = tracker.load_expenses()
    filtered = [e for e in expenses if e["category"] == category.title()]
    
    for expense in filtered:
        expense["formatted_timestamp"] = tracker.format_timestamp(expense["timestamp"])
    
    total_amount = sum(e["amount"] for e in filtered)
    total_count = len(filtered)
    
    budgets = get_budgets()
    spent_this_month = get_spent_this_month()
    
    budget_data = []
    for cat, limit in budgets.items():
        spent = spent_this_month.get(cat, 0)
        percent = (spent / limit * 100) if limit > 0 else 0
        budget_data.append({
            "category": cat,
            "limit": limit,
            "spent": spent,
            "percent": percent,
            "over": spent > limit
        })
    
    return render_template("index.html",
                         expenses=reversed(filtered),
                         total_amount=total_amount,
                         total_count=total_count,
                         category_totals={category.title(): total_amount},
                         filter_category=category.title(),
                         budget_data=budget_data)


@app.route("/budgets", methods=["GET", "POST"])
@login_required
def budgets():
    if request.method == "POST":
        category = request.form.get("category", "").strip()
        monthly_limit = request.form.get("monthly_limit", "").strip()
        
        if not category:
            return "Category is required", 400
        try:
            monthly_limit = float(monthly_limit)
        except ValueError:
            return "Monthly limit must be a valid number", 400
        
        if monthly_limit <= 0:
            return "Monthly limit must be positive", 400
        
        set_budget(category, monthly_limit)
        return redirect(url_for("budgets"))
    
    budgets = get_budgets()
    spent = get_spent_this_month()
    
    budget_list = []
    for cat, limit in budgets.items():
        s = spent.get(cat, 0)
        percent = (s / limit * 100) if limit > 0 else 0
        if percent < 80:
            status = "green"
        elif percent <= 100:
            status = "orange"
        else:
            status = "red"
        budget_list.append({
            "category": cat,
            "limit": limit,
            "spent": s,
            "percent": percent,
            "status": status
        })
    
    return render_template("budgets.html", budgets=budget_list)


@app.route("/ideas")
@login_required
def ideas():
    posts = get_all_posts()
    return render_template("ideas.html", posts=posts)


@app.route("/refresh-ideas")
@login_required
def refresh_ideas():
    scraper.main()
    return redirect(url_for("ideas"))


@app.route("/posts", methods=["GET", "POST"])
@login_required
def posts():
    generated_post = None
    if request.method == "POST":
        deck_name = request.form.get("deck_name", "").strip()
        key_insights_raw = request.form.get("key_insights", "").strip()
        reflection = request.form.get("reflection", "").strip()
        
        if deck_name and key_insights_raw and reflection:
            key_insights = [line.strip() for line in key_insights_raw.split("\n") if line.strip()]
            generated_post = generate_post(deck_name, key_insights, reflection)
    
    return render_template("posts.html", generated_post=generated_post)


@app.route("/delete/<int:expense_id>", methods=["POST"])
@login_required
def delete(expense_id):
    delete_expense(expense_id)
    return redirect(url_for("index"))


@app.route("/edit/<int:expense_id>", methods=["POST"])
@login_required
def edit(expense_id):
    description = request.form.get("description", "").strip()
    amount = request.form.get("amount", "").strip()
    category = request.form.get("category", "").strip()
    
    if not description:
        return "Description is required", 400
    if not category:
        return "Category is required", 400
    
    try:
        amount = float(amount)
    except ValueError:
        return "Amount must be a valid number", 400
    
    if amount <= 0:
        return "Amount must be positive", 400
    
    update_expense(expense_id, description, amount, category)
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)), debug=False)
