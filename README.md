Hello team Alemeno

A robust Django backend application for managing customer loan data, eligibility checking, and loan processing.


1.  **Clone the repository**:
    ```bash
    git clone https://github.com/dhaneshdhakrey/elemeno
    cd elemeno
    ```

2.  **Start the application**:
    
    docker-compose up --build
    

### 📦 Data & Database Configuration
*   **Automatic Ingestion**: On the first run, the application automatically loads dummy data from `customer_data.xlsx` and `loan_data.xlsx` into the database.
*   **Database Credentials**:
    *   **Username**: `postgres`
    *   **Password**: `1234`
    *   **Database**: `elemeno`

---

 ---------API Documentation---------

### 1. Health Check

*   **Endpoint**: `GET /health`
*   **Response**:
    ```json
    {
      "status": "ok"
    }
    ```

### 2. Register Customer

*   **Endpoint**: `POST /register`
*   **Request Body**:
    ```json
    {
      "first_name": "John",
      "last_name": "Doe",
      "age": 25,
      "monthly_income": 30000,
      "phone_number": "9876543210"
    }
    ```
*   **Response**:
    ```json
    {
      "customer_id": 301,
      "name": "John Doe",
      "age": 25,
      "monthly_income": 30000,
      "approved_limit": 1100000,
      "phone_number": 9876543210
    }
    ```

### 3. Check Loan Eligibility

*   **Endpoint**: `POST /check-eligibility`
*   **Request Body**:
    ```json
    {
      "customer_id": 301,
      "loan_amount": 100000,
      "interest_rate": 12,
      "tenure": 12
    }
    ```
*   **Response**:
    ```json
    {
      "customer_id": 301,
      "approval": true,
      "interest_rate": 12.0,
      "corrected_interest_rate": 12.0,
      "tenure": 12,
      "monthly_installment": 8884.88
    }
    ```

### 4. Create Loan

*   **Endpoint**: `POST /create-loan`
*   **Request Body**:
    ```json
    {
      "customer_id": 301,
      "loan_amount": 100000,
      "interest_rate": 12,
      "tenure": 12
    }
    ```
*   **Response (Success)**:
    ```json
    {
      "loan_id": 9998,
      "customer_id": 301,
      "loan_approved": true,
      "message": "Loan approved",
      "monthly_installment": 8884.88
    }
    ```
*   **Response (Failure)**:
    ```json
    {
      "loan_id": null,
      "customer_id": 301,
      "loan_approved": false,
      "message": "Loan rejected based on eligibility criteria",
      "monthly_installment": 0
    }
    ```

### 5. View Loan Details

*   **Endpoint**: `GET /view-loan/{loan_id}`
*   **Example**: `/view-loan/9998`
*   **Response**:
    ```json
    {
      "loan_id": 9998,
      "customer": {
        "id": 301,
        "first_name": "John",
        "last_name": "Doe",
        "phone_number": 9876543210,
        "age": 25
      },
      "loan_amount": 100000.0,
      "interest_rate": 12.0,
      "monthly_installment": 8884.88,
      "tenure": 12
    }
    ```

### 6. View All Loans by Customer

*   **Endpoint**: `GET /view-loans/{customer_id}`
*   **Example**: `/view-loans/301`
*   **Response**:
    ```json
    [
      {
        "loan_id": 9998,
        "loan_amount": 100000.0,
        "interest_rate": 12.0,
        "monthly_installment": 8884.88,
        "repayments_left": 12
      }
    ]
    ```
