<div align="center">

# CST1510 - Data and AI Application, Intelligence Workspace

**An application for data management and visualisation that allows the user to explore with the assistance of AI powered by groq also allowing different functions like user management, account recovery and secure account registration.**

[![Python](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/built%20with-Streamlit-ff4b4b.svg)](https://streamlit.io/)

[Live App](https://your-app.streamlit.app)(https://cst1510cw2-data-intelligence-app.streamlit.app) · [Demo Video](https://link-to-video) · [Report a Bug](https://github.com/your-username/your-repo/issues)

<img src="docs/screenshot-dashboard.png" alt="Dashboard screenshot" width="800">

</div>

---

## About

The Data and AI Intelligence Workspace is a web application that helps users explore and manage relevant data. It combines data visualisation, record management, secure user authentication and an AI assistant that answers questions based on the available dataset. The application uses a dataset of GitHub repository information, allowing users to investigate or analyse the repositories, programming languages and any other relevant details.

## Features

- **Secure login** – user registration and log in with bcrypt hashed passwords
- **Account protection** – password validation and temporary account lockout after three failed login attempts
- **SQLite database** – full CRUD using parameterised queries and store application records locally
- **Interactive dashboard** – visualise data through charts and filters
- **Data page** – filters, metrics and charts built with Streamlit
- **User management** – manage user-related information
- **Record management** – allows to add, edit, search and delete a database record but only admins can do that
- **AI chat page** – ask questions about the data using a Groq-compatible AI API
- **External data** – fetched and loaded automatically from CSV


## Tech Stack

| Area | Tools |
|---|---|
| Language | Python 3.11 |
| Web app | Streamlit |
| Database | SQLite |
| Data Processing | pandas |
| HTTP Requests | requests |
| Security | bcrypt, Streamlit secrets |
| Testing | pytest |
| AI | Groq API (OpenAI) |
| Styling | Custom CSS |

## Getting Started

**Prerequisites:** Python 3.11+ and Git.

```bash
git clone https://github.com/tawana1005/CST1510_CW2.git
cd CST1510_CW2
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python fetch_data.py               # download the data
python load_data.py                # load it into the database
streamlit run main.py
```

### Configuration

API keys are stored in `.streamlit/secrets.toml`. **Never commit this file.**

```toml
API_KEY = "your-key-here"
```

## Usage

1. **Register** a new account and **log in** using the credentials they registered with.
2. **Main page** the home page is a central page giving direct access to other application features using the sidebar and navigation cards
2. Open the **Data** page to explore, filter and chart the data. 
3. Open the **Dashboard** to see a visualisation and overview of the repositories including distributions by programming languages, view the top repositories ranking with stars and forks, interactive view of the data
4. Open the **Chat AI** page to ask questions about the data also accessible by clicking the hovering AI button which opens the AI chat page directly.
5. **Manage** page accesible only by admin account to add, edit or delete repository records with security measures in place.
6. Open **My Profile** page to view account information and upload a personalised profile picture

<img src="docs/screenshot-login.png" alt="Login page" width="400"> <img src="docs/screenshot-chat.png" alt="Chat AI page" width="400">

## Project Structure

```text
CST1510_CW2/
├── main.py
├── pages/
│   ├── 1_Data.py            # GitHub repository exploration
│   ├── 2_Dashboard.py       # Repository analytics and charts
│   ├── 3_Manage.py          # Admin only repository record management
│   ├── 4_Users.py           # User and role management
│   ├── 5_Ask_AI.py          # AI powered repository data assistant
│   └── 6_My_Profile.py      # User profile and profile picture
├── app_model/
│   ├── ai.py                # AI integration and data summary generation
│   ├── db.py                # SQLite database connection
│   ├── records.py           # Repository record operations
│   ├── schema.py            # Database table definitions
│   ├── session.py           # Login session and access control
│   ├── ui.py                # Custom styling and floating AI assistant button
│   └── users.py             # Registration, authentication and user management
├── DATA/
│   └── raw.csv
├── docs/
│   └──                      # App screenshots and documentation images
├── tests/
│   └── test_project.py      # Automated project tests
├── .streamlit/
│   ├── config.toml          # Streamlit theme configuration
│   ├── style.css            # Custom application styling
│   └── secrets.toml.example
├── fetch_data.py            # Fetches GitHub repository data
├── load_data.py             # Loading repository data into SQLite
├── requirements.txt        
├── .gitignore
└── README.md
```

## Security

- Passwords are hashed and salted with **bcrypt**; plain-text passwords are never stored.
- All SQL uses **parameterised queries** to prevent SQL injection.
- API keys are kept in `.streamlit/secrets.toml`, which is listed in `.gitignore`.
- Protected pages check `st.session_state` and redirect logged-out users to the login page.
- Registration requires password to have at least 8 characters, a number, special character, capital and lowercase letter to increase password strength
- Users can recover forgotten passwords by answering security question which they set during registration
- If user enters wrong passord 3 times in a row, this raises a security concern and user is locked out for 10 minutes
- Repository and user management is restrictedd for ordinary user accounts but only accessed by admin accounts
- Sensitive data such as secrets.toml is not uploaded to the public GitHub repository
- Streamlit session state tracks authentication status, usernames and user roles and protected pages check login and permission before allowing access.


## Deployment (optional)

To deploy on **Streamlit Community Cloud**:

1. Push the repository to GitHub.
2. Create a new app at [share.streamlit.io](https://share.streamlit.io) and select `main.py`.
3. Paste the contents of `secrets.toml` under *Settings → Secrets*.

*If you do not deploy, delete this section and the Live App link above.*

## Author

**Tawananyasha D. Kasipo** · Student ID M01129538· [GitHub](https://github.com/tawana1005)
Built for **CST1510**, Middlesex University.

## Acknowledgements

- **Data:** *The repository information was obbtained from API (https://api.github.com/orgs/python/repos)*
- **Libraries:** [Streamlit](https://docs.streamlit.io/), [bcrypt](https://pypi.org/project/bcrypt/), [pandas](https://pandas.pydata.org/), [pytest](https://docs.pytest.org/en/stable/), [Requests](https://docs.python-requests.org/en/latest/index.html), [OpenAI](https://pypi.org/project/openai/)
- **AI Assistant** The AI assistant uses Groq API
- **Generative AI:** *Chatgpt and Claude AI were used as tools to help to explain and understand programming concepts, help to debug the code and to aide step by step code development. Also used to make a task checklist or itinerary to assist with scheduled and on time consistent code building*
