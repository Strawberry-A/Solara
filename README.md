# Solara 🏵️
### Video Demo: <https://youtu.be/qh6eHv6zVcg?si=snuMEXgWzBTj_z0O>
### Description: 
Solara is a simple, distraction-free productivity ***Web Application***.  

The main idea behind Solara **is to provide users with a clean and intuitive interface** for managing their tasks, habits, and study plans, while also encouraging mindfulness through reflection.

It was developed to solve the problem of overwhelming and feature-heavy productivity apps that can often lead to decision fatigue and decreased motivation. By focusing on core functionalities and a minimalist design, Solara aims to help users stay organized and focused on their goals without unnecessary distractions. 

#### Features: 
- Task management for daily planning.
* The system allows users to track daily, weekly, and monthly habits.
+ Study planner for organized learning
- It supports journaling, implemented as a reflection feature to encourage mindfulness and self-awareness.
* The app includes a simple focus timer to help users stay on task and manage their time effectively.
- The user interface is designed to be clean and intuitive, minimizing distractions and maximizing productivity.

#### Tech Stack:
- Python (Flask)
+ SQLite
* HTML, CSS, JavaScript

#### Project Structure:
1. `app.py`: The main application file that contains the Flask routes and logic for handling user interactions.
2. `planner.db`: The SQLite database file that stores user data, including tasks, habits, study plans, and reflections.
3. `templates/`: A directory containing HTML templates for rendering the user interface.
    - `index.html`: The main landing page of the app. It includes a brief introduction to the app and a call-to-action for users to log in or register.
    - `dashboard.html`: The main dashboard where users can view and manage their tasks, habits, study plans, focus timer, and reflection journal.
    - `apology.html`: A simple page to display an apology message when an error occurs while processing user login or registration.
    - `layout.html` is the main layout for the dashboard and other feature pages, while `layout2.html` and `layout3.html` are secondary layouts for the index, login, and registration pages respectively.
    - `login.html`, `register.html`: The templates for the login and registration pages where users can enter their credentials or create an account.
    - `student.html`, `habits.html`, `tasks.html`, `reflection.html`: Feature-specific templates for managing assignments, habits, tasks, and reflections respectively.
    - `account_settings.html`, `profile.html`: Templates for user account management and profile settings.
4. `static/`: A directory containing static files such as CSS, JavaScript, and images.
    - `core_functions.js`: The main JavaScript file containing core functions for handling user interactions and dynamic content updates.
    - `css/`, `js/`, `vendor/` These subdirectories contain the necessary CSS and JavaScript files for the template **SB Admin 2** which serves as the **foundational structure of Solara**.
    - `colors.css`: Is a CSS file defining the color scheme for the app. On the other hand, `focus-mode.css` handels styling the focus mode interface.
    - `layout2.css` Is a CSS file that contains styles specific to the layout used for the index page.
    - `habits.js`, `tasks.js`, `student.js`, `settings.js`, `timer.js`: JavaScript files that handle the specific functionalities for habits, tasks, study planner, account settings, and focus timer respectively.
    - `sendJson.js`, `markComplete.js`: JavaScript files that handle sending JSON data to the server and marking tasks or habits as complete, respectively.
5. `utils/`: A directory containing `helpers.py` that contains helper functions.
6. `requirements.txt`: A file listing the Python dependencies required to run the application.

#### How it works:
1. Users can create an account and log in to access their personalized dashboard.
2. The app uses SQLite to store user data, ensuring that all information is securely saved and easily accessible when needed.
3. The dashboard provides an overview of the user's tasks, habits, study plans, focus timer, and reflection journal allowing them to easily manage their productivity and mindfulness practices.
4. Users can navigate to different sections of the app (via the main menu) to access tasks, habits, and study plans as needed.
5. The task management system allows users to create, edit, and delete tasks, as well as mark them as completed, helping them stay organized and on top of their daily responsibilities.
6. The habit tracker enables users to set and monitor their habits, providing a visual representation of their progress over time, which can help motivate them to maintain consistency.
7. The study planner allows users to create and manage their study tasks, helping them allocate time effectively for learning and self-improvement.
8. The reflection journal encourages users to take a moment to reflect on their day, thoughts, and feelings, promoting mindfulness and self-awareness, which can contribute to overall well-being and productivity.
9. The focus timer helps users stay on task by providing a simple interface to start and stop the timer, encouraging focused work sessions.
10. Users can edit their username, password, or delete their account from the settings, and profile pages, giving them control over their personal information and account management.

#### Design decisions:
- The decision to separate JavaScript files based on features (e.g., `habits.js`, `tasks.js`, `student.js`, `timer.js`, `sendJson.js`, `markComplete.js`) was made to improve code organization and maintainability. This modular approach allows for easier debugging and future feature additions without affecting unrelated parts of the codebase.
- The focus on a minimalist design was intentional to reduce distractions and help users stay focused on their tasks which is a core principle of the app's philosophy.
- The decision to use SB Admin 2 as the template for the app was made to save development time and to ensure a clean, modern, and responsive user interface.

#### Motivation:
I built Solara **primarly for myself**, as a way to become more disciplined, build better habits, and work towards becoming a better version of myself.

I wanted a simple and customizable planner that I can continue improving over time as I develop my programming skills. This project is not just a final project but something I plan to grow and expand in the future.

Another reason behind Solara is the lack of planner application that considers both productivity and spiritual well-being. I wanted to create something that feels balanced and supporting not only daily tasks but also a reflection and mindfulness in a way that remains accessible and inclusive for everyone.

#### Challenges:
One of the biggest challenges I faced during this project was that it was my first time building a complete application from scratch. As a beginner in programming, many aspects of the development process were new to me, which made the project both challenging and time-consuming.

However, this challenge turned into a valuable learning experience, as it helped me understand the fundamentals of development and problem-solving. I am proud that I was able to successfully build a functional application on my own, and I am excited to continue improving and expanding Solara in the future.

#### Future Improvements:
- Adding a goal-setting and tracking feature to help users set and achieve their long and short-term objectives.
- Enhancing the focus timer to include different time intervals (e.g., Pomodoro technique) and customizable settings for work and break periods.
- Adding dark mode and theme customization options to enhance user experience and allow personalization based on user preferences.
- Transform the project into a standalone web application with a full user interface, allowing users to access it without needing to run it locally on their machines.
- Explore building a mobile version that can be published on app stores for wider accessibility and convenience for users on the go.

#### Setup:
The following steps will guide you through setting up the Solara app on your local machine:

1. Clone the repository to your local machine.
```bash
git clone https://github.com/Strawberry-A/solara.git
```
2. Navigate to the project directory.
```bash
cd solara
```
3. Create a virtual environment:
```bash
python -m venv venv
```
4. Activate the virtual environment:
- On Windows:
```bash
venv\Scripts\activate
```
- On macOS/Linux:
```bash
source venv/bin/activate
```
5. Install the required dependencies using pip.
```bash 
pip install -r requirements.txt
```
6. Run the Flask application. 
```bash
flask run
```
7. Open your web browser and navigate to `http://localhost:5000`. You should see the Solara app running locally on your machine. 

#### Acknowledgements:
- Some of the code for this project was inspired by the CS50 Web Programming course, particularly the implementation of user authentication and session management.
- Some parts of the logic and problem-solving were developed with the help of ChatGPT and GitHub Copilot autocomplete, which provided guidance and suggestions for implementing certain features and improving code structure. 

**Feel free to try Solara out!☺️** 