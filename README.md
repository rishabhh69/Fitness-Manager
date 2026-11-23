# LifeFit – Smart Everyday Wellness Platform

A complete, functional Django web application that helps ordinary people maintain healthier lifestyles through personalized workout planning, budget-friendly meal planning, habit tracking, water/sleep/activity monitoring, and progress analytics.

## Problem Statement

Many college students and working professionals want to improve their health and lifestyle but lack the tools to track their daily wellness activities in one place. Existing solutions are either too complex, require paid subscriptions, or rely on AI APIs. LifeFit provides a simple, practical, and free platform that uses rule-based recommendations powered by user preferences stored in a database.

## Features

### Core Features
- **User Authentication** – Registration, login, logout, password change, profile management
- **User Profile** – Fitness goal, dietary preference, available time, budget, equipment, and more
- **Dynamic Dashboard** – Real-time wellness score (out of 100) calculated from actual database records
- **Personalized Daily Planner** – Rule-based recommendations based on user's profile preferences

### Tracking Modules
- **Workout Tracker** – 30 exercises across cardio/strength/flexibility/HIIT, full CRUD workout logging
- **Meal Planner** – 42 Indian food items with nutritional data, budget-aware meal recommendations
- **Habit Tracker** – Custom habits with daily toggle, streak counting, and weekly completion rates
- **Water Tracker** – Intake logging with progress bar, quick-add buttons, and daily targets
- **Sleep Tracker** – Sleep/wake time logging with duration calculation (handles midnight crossing)
- **Activity Tracker** – Steps, walking, running, cycling, and custom activity logging

### Analytics & Notifications
- **Progress Reports** – Chart.js visualizations of water, workout, calorie, sleep, and step data
- **Internal Notifications** – Plan generation alerts, read/unread management

## Technology Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python, Django 6.1, Django ORM |
| Frontend | HTML5, CSS3, Bootstrap 5, Django Templates |
| Database | SQLite (PostgreSQL-compatible) |
| Charts | Chart.js (via CDN) |
| Icons | Bootstrap Icons |

## System Architecture

```
lifefit/
├── config/          # Django project settings and root URLs
├── accounts/        # User auth, registration, profile management
├── dashboard/       # Main dashboard, wellness score, progress analytics
├── workouts/        # Exercise library, workout logging
├── nutrition/       # Food library, meal logging, budget recommendations
├── habits/          # Custom habit creation and completion tracking
├── tracking/        # Water, sleep, and activity tracking
├── planner/         # Rule-based daily plan generation
├── notifications/   # Internal notification system
├── templates/       # All HTML templates (organized by app)
├── static/          # CSS, JS, images
└── manage.py
```

## Database Design

| Model | Description |
|-------|-------------|
| UserProfile | Extended user data with wellness preferences |
| WorkoutExercise | Shared exercise reference data (30 exercises) |
| WorkoutLog | User's workout entries |
| FoodItem | Shared food reference data (42 items) |
| MealLog | User's meal entries with computed nutrition |
| Habit | User-defined habits |
| HabitCompletion | Daily habit completion records |
| WaterLog | Water intake entries |
| SleepLog | Sleep/wake time entries |
| ActivityLog | Daily physical activity entries |
| DailyPlan | Generated daily wellness plans |
| PlanItem | Individual items within a plan |
| Notification | User notifications |

## How the Recommendation Engine Works

The Daily Planner (`planner/engine.py`) generates personalized plans using **rule-based logic** (no AI/ML APIs):

1. **Workout Selection** – Filters exercises by user's workout location, available equipment, and experience level. Limits total time to the user's daily available workout minutes.
2. **Meal Suggestions** – Filters foods by dietary preference (vegetarian/vegan/eggetarian/non-vegetarian). Suggests affordable options within daily budget (monthly budget ÷ 30).
3. **Hydration Reminders** – Calculates remaining water based on today's logs vs. target.
4. **Habit Reminders** – Lists active habits not yet completed today.
5. **Activity Suggestions** – Goal-specific advice based on user's fitness goal.

## Wellness Score Formula

Calculated from actual database records (not hardcoded):

| Component | Max Points | How It's Calculated |
|-----------|-----------|-------------------|
| Habits | 25 | (completed today ÷ total active habits) × 25 |
| Water | 20 | min(consumed today ÷ target, 1.0) × 20 |
| Workout | 20 | 20 if any workout logged today, else 0 |
| Sleep | 20 | min(last sleep hours ÷ preferred hours, 1.0) × 20 |
| Activity | 15 | 15 if any activity logged today, else 0 |

## Installation & Setup

### Prerequisites
- Python 3.10+
- pip

### Steps

```bash
# 1. Clone the repository
git clone <repository-url>
cd Fitness-Manager

# 2. Create and activate a virtual environment (recommended)
python -m venv venv
venv\Scripts\activate      # Windows
# source venv/bin/activate  # Linux/Mac

# 3. Install dependencies
pip install -r requirements.txt

# 4. Apply database migrations
python manage.py migrate

# 5. Load reference data (exercises and food items)
python manage.py load_exercises
python manage.py load_foods

# 6. Create an admin superuser (optional)
python manage.py createsuperuser

# 7. Start the development server
python manage.py runserver
```

Then open **http://127.0.0.1:8000** in your browser.

## Running Tests

```bash
python manage.py test --verbosity=2
```

Tests cover: authentication, workout CRUD, meal calculations, habit completion, water tracking, sleep duration, dashboard score, planner generation, notifications, and user data isolation.

## Project Limitations

- **No live device integration** – Steps and activity data are entered manually by the user.
- **Approximate nutritional data** – Food values are estimates for demonstration, not medical advice.
- **Approximate food prices** – Costs in INR are approximate and vary by location/season.
- **No email notifications** – Notifications are internal (in-app) only.
- **No Celery/background tasks** – Plan generation and notifications happen on user request.
- **SQLite database** – Suitable for development and demonstration. For production, switch to PostgreSQL.

## Future Enhancements

- Email/push notifications with Celery
- BMI/BMR calculator
- Social features (groups, challenges)
- Food barcode scanning
- Mobile app (React Native / Flutter)
- PostgreSQL deployment with Docker
- Weight progress chart over time
- Export data as PDF report

## Credits

Built as a college project demonstrating full-stack Django development with real database operations, proper authentication, and rule-based personalization.
