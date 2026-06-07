## 🚀 Quick Start

Ensure you have **PostgreSQL 18** and **Python 3.14+** installed and running on your system.

```bash
# 1. Clone and navigate to the project
git clone <your-repository-url>
cd backend

# 2. Initialize and activate the virtual environment
python3.14 -m venv env
source env/bin/activate

# 3. Install pinned dependencies
pip install -r requirements.txt

# 4. Set up environment configuration
echo "DATABASE_URL=postgresql://localhost:5432/my_fastapi_db" > .env

# 5. Boot the application engine
uvicorn main:app --reload
```