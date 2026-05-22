### Prerequisite: Build the Knowledge Base
**Before running either mode**, you must ingest the PDF to create the local vector database.

1.  **Setup Environment**:
    Create a virtual environment and install the required libraries:
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    ```

2.  **Check API Key**: Ensure your `.env` file contains your `GOOGLE_API_KEY`.

3.  **Run Ingestion**:
    Run the script to parse the PDF and build the database:
    ```bash
    python ingest.py
    ```

### Option 1: Run in Docker
1.  **Configure API URL**: Open `frontend/ui.py` and set the URL to the internal container hostname:
    ```python
    API_URL = "http://backend:8000"
    ```
2.  **Start Services**:
    ```bash
    docker-compose up --build
    ```
3.  **Access Chat**: Open http://localhost:8501 and select the "Guideline Chat" tab.

### Option 2: Run Locally
1.  **Configure API URL**: Open `frontend/ui.py` and set the URL to localhost:
    ```python
    API_URL = "http://localhost:8000"
    ```
2.  **Start Backend**:
    Open a terminal, activate your virtual environment (`source venv/bin/activate`), and run:
    ```bash
    uvicorn app.main:app --reload
    ```
3.  **Start Frontend**:
    Open a **new** terminal, activate your virtual environment, and run:
    ```bash
    streamlit run frontend/ui.py
    ```
4.  **Access Chat**: Open http://localhost:8501 and select the "Guideline Chat" tab.