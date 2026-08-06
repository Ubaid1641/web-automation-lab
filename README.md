# Resilient Web Automation Lab

A sandbox site for testing resilient web automation with Playwright, featuring configurable chaos scenarios.

## Setup Instructions

1. **Clone the Repository**
   ```bash
   git clone https://github.com/Ubaid1641/web-automation-lab
   cd web-automation-lab
   ```

2. **Create a Python Virtual Environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the Flask Sandbox Site**
   ```bash
   cd sandbox_site
   python3 app.py
   ```
   The site will be available at `http://127.0.0.1:5000`

   **Run the bot**
   ```bash
   python3 -m bot.run
   ```
