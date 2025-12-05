# Recurring Subscription Analyzer

This Flask application analyzes transaction data to identify recurring monthly subscriptions. It provides an API endpoint to which you can send a list of transactions, and it will return a list of probable recurring subscriptions.

## Prerequisites

- Python 3
- `pip` (Python package installer)

## Setup and Installation

1.  **Create and activate a virtual environment:**

    ```bash
    python3 -m venv .venv
    source .venv/bin/activate
    ```

2.  **Install dependencies:**

    ```bash
    pip install -r requirements.txt
    ```

## Running the Application

To start the Flask development server, run:

```bash
./devserver.sh
```

The application will be accessible at `http://localhost:3000`.

## API Endpoints

### Analyze Transactions

-   **Endpoint:** `/analyze-transactions`
-   **Method:** `POST`
-   **Description:** Analyzes a list of transactions to find recurring subscriptions.
-   **Request Body:** A JSON or XML list of transaction objects.
    -   **JSON Example:**
        ```json
        [
          {
            "mcc": "5815",
            "merchant_info": "Netflix",
            "price": 15.99,
            "date": "2023-10-15T10:00:00Z"
          },
          {
            "mcc": "5815",
            "merchant_info": "Netflix",
            "price": 15.99,
            "date": "2023-09-15T10:00:00Z"
          }
        ]
        ```
-   **`curl` Example (JSON):**

    ```bash
    curl -X POST -H "Content-Type: application/json" -d '[{"mcc": "5815", "merchant_info": "Netflix", "price": 15.99, "date": "2023-10-15T10:00:00Z"}, {"mcc": "5815", "merchant_info": "Netflix", "price": 15.99, "date": "2023-09-15T10:00:00Z"}]' http://localhost:3000/analyze-transactions
    ```

### Generate Transactions

-   **Endpoint:** `/generate-transactions`
-   **Method:** `GET`
-   **Description:** Generates a list of 100 random transactions for testing purposes.
-   **`curl` Example:**
    ```bash
    curl http://localhost:3000/generate-transactions
    ```

## Swagger Documentation

This application uses `flasgger` to automatically generate Swagger UI documentation. You can access the interactive API documentation by navigating to `http://localhost:3000/apidocs/` in your browser. This interface allows you to explore and test the API endpoints directly.
