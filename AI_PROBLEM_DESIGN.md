# SWYNEX – AI Banking FAQ Assistant
## Task 1: AI Problem Design

### 1. Introduction

SWYNEX is a smart banking demonstration application developed using Python and Streamlit. It includes an AI-powered banking FAQ assistant named Millie, designed to help users find answers to common banking-related questions.

The project demonstrates how Artificial Intelligence and Natural Language Processing techniques can be used to improve access to banking information.

### 2. Problem Statement

Banking customers frequently need information about services such as account opening, minimum balance requirements, transactions, loans, and account security.

Finding the correct information can take time, particularly when users have to search through lengthy documents or contact customer support for basic questions.

The objective is to develop an AI-based FAQ assistant that can identify the most relevant answer to a user's banking question from a predefined dataset.

### 3. Proposed AI Solution

SWYNEX uses a text-based AI question-answering system named Millie.

The system accepts a user's question, processes the text, compares it with stored frequently asked questions, and retrieves the answer associated with the most similar question.

The application uses TF-IDF (Term Frequency–Inverse Document Frequency) and cosine similarity to identify relevant questions.

### 4. Target Users

The intended users include:

- Banking customers seeking answers to common questions.
- Students learning about banking services.
- Users who want quick access to basic banking information.

### 5. Dataset and Data Source

The project uses a predefined banking FAQ dataset stored in:

`dataset/banking_faq.csv`

The dataset contains banking-related questions and their corresponding answers.

Example topics include:

- Opening a bank account.
- Documents required for account opening.
- Minimum account balance.
- Savings and current accounts.
- Frozen bank accounts.

The application uses this dataset to retrieve relevant answers.

### 6. AI Methodology

The system follows these steps:

1. **User Input:** The user enters a banking-related question.
2. **Text Processing:** The question is processed for comparison.
3. **TF-IDF Vectorization:** Text is converted into numerical representations based on term importance.
4. **Cosine Similarity:** The system compares the user's question with stored FAQ questions.
5. **Answer Retrieval:** The answer associated with the most relevant FAQ is returned.
6. **Response Display:** Millie displays the retrieved answer to the user.

### 7. System Constraints and Limitations

- The system depends on the questions and answers available in its predefined dataset.
- It may not provide accurate answers to questions outside its dataset.
- Similarity-based retrieval does not guarantee that every response is correct.
- The FAQ assistant does not independently verify banking information with real banks.
- The application is an educational demonstration and does not connect to actual bank accounts or perform real financial transactions.

### 8. Evaluation Approach

The system can be evaluated using the following criteria:

| Evaluation criterion | Evaluation method |
|---|---|
| Answer relevance | Check whether the retrieved answer matches the user's question |
| Retrieval accuracy | Test with questions having known expected answers |
| Response time | Measure the time taken to return an answer |
| Unknown question handling | Test questions that are not covered by the dataset |
| Consistency | Repeat similar questions and compare the responses |

A test set of banking questions with manually verified expected answers can be used to measure retrieval performance.

No numerical performance results are claimed in this document; these must be measured through actual testing.

### 9. Expected Outcome

The expected outcome is a simple AI-powered banking FAQ assistant that retrieves relevant answers from a predefined dataset.

The system demonstrates the practical use of TF-IDF and cosine similarity for text-based information retrieval.

### 10. Conclusion

SWYNEX demonstrates how AI-based text processing can help users access banking information more efficiently.

The project provides a foundation for understanding information retrieval, natural language processing, and AI-assisted customer support.

**Project:** SWYNEX – Smart Banking Assistant  
**AI Assistant:** Millie  
**Technology:** Python, Streamlit, Scikit-learn, TF-IDF and Cosine Similarity  
**Internship Task:** Task 1 – AI Problem Design