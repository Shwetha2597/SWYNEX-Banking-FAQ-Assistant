# SWYNEX – AI-Powered Banking FAQ Assistant

## Project Overview

SWYNEX is an AI-powered banking FAQ assistant designed to help users understand common banking queries through text and voice interactions.

The application uses an AI-based question-matching system to provide relevant answers, supports multilingual interactions, and includes additional banking assistance features.

**AI Assistant:** Millie

## Live Application

[Open SWYNEX Banking FAQ Assistant](https://swynex-banking-faq-assistant-97udc7wznksfgkzkwwyvzu.streamlit.app/)

## GitHub Repository

[View Source Code](https://github.com/Shwetha2597/SWYNEX-Banking-FAQ-Assistant)

## Key Features

- **AI Banking FAQ:** Answers banking questions using semantic similarity and TF-IDF matching.
- **Context-Aware Chat:** Understands follow-up questions.
- **Voice Assistant:** Supports voice input and spoken responses.
- **Multilingual Support:** Provides banking assistance in multiple languages.
- **Scam & Fraud Shield:** Analyses suspicious messages and URLs using rule-based indicators.
- **Explain My Transaction:** Explains transaction statuses and possible next steps.
- **Smart FAQ Suggestions:** Suggests relevant banking questions.
- **Feedback System:** Collects user feedback on AI responses.
- **Activity & Analytics:** Tracks AI queries and feedback.
- **User Authentication:** Provides login and registration functionality.

## Technologies Used

- Python
- Streamlit
- SQLite
- Pandas
- Scikit-learn
- Sentence Transformers
- Hugging Face Transformers
- Whisper
- Edge TTS

## Project Structure

```text
SWYNEX-Banking-FAQ-Assistant/
│
├── app.py
├── chatbot.py
├── auth.py
├── services/
│   ├── ai_engine.py
│   ├── fraud_shield.py
│   ├── transaction_explainer.py
│   └── ...
│
├── dataset/
│   └── banking_faq.csv
│
├── assets/
├── .streamlit/
├── README.md
└── requirements.txt
```

## Installation and Execution

1. Clone the repository:

   ```bash
   git clone https://github.com/Shwetha2597/SWYNEX-Banking-FAQ-Assistant.git
   ```

2. Open the project folder:

   ```bash
   cd SWYNEX-Banking-FAQ-Assistant
   ```

3. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   ```

   Windows:

   ```bash
   .venv\Scripts\activate
   ```

4. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

5. Run the application:

   ```bash
   streamlit run app.py
   ```

## Testing

The application was tested locally and on Streamlit Cloud.

Testing covered:
- Banking FAQ question matching.
- Low-confidence and irrelevant question handling.
- Context-aware follow-up questions.
- Voice recognition and speech output.
- Multilingual responses.
- Scam message analysis.
- Transaction explanation.
- Feedback collection and query logging.

## Important Note

SWYNEX is an educational banking assistant prototype. It uses simulated banking data and does not connect to real bank accounts or process real financial transactions.

Scam detection is based on heuristic indicators and should not be treated as a definitive fraud verdict.

## Future Enhancements

- OCR-based scam screenshot analysis.
- Improved conversational language generation.
- Expanded banking FAQ dataset.
- Advanced fraud detection techniques.

## Author

Developed as an AI and Data Science project.
## Application Screenshots

### Dashboard
![Dashboard](screenshots/dashboard.png)

### Text Chat
![Text Chat](screenshots/text-chat.png)

### Voice Assistant
![Voice Assistant](screenshots/voice-assistant.png)

### Scam & Fraud Shield
![Scam and Fraud Shield](screenshots/scam-fraud-shield.png)

### Explain My Transaction
![Explain My Transaction](screenshots/explain-transaction.png)

### Activity & Analytics
![Activity and Analytics](screenshots/activity-analytics.png)

### Language Settings
![Language Settings](screenshots/language-settings.png)
## Example Inputs and Outputs

### Example 1: Banking FAQ
Input: UPI payment failed but money was deducted.

Output:
Category: UPI
Relevant banking FAQ response returned.
Similarity score: 0.902

### Example 2: Context-Aware Conversation
Input: What should I do next?

Output:
Millie provides a contextual follow-up response
based on the previous UPI question.

### Example 3: Irrelevant Question
Input: How do I grow vegetables?

Output:
The system rejects the unrelated query and
provides a safe fallback response.

### Example 4: Scam Detection
Input: A suspicious message requesting an OTP
with urgent instructions and a suspicious URL.

Output:
Risk Level: High
Heuristic Risk Score: 80/100

### Example 5: Transaction Explanation
Input: UPI Payment - Debit ₹450 - Successful.

Output:
Millie explains the successful transaction
and provides the relevant next steps.