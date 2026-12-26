# SWYNEX – AI-Powered Banking FAQ Assistant

**Internship Project | SWYNEX Technologies**

## 1. Project Overview

SWYNEX is an AI-powered banking assistance application developed using Python and Streamlit. It provides users with interactive banking information through text and voice conversations.

The application features an intelligent assistant named **Millie**, designed to answer common banking questions, explain transaction statuses, analyse suspicious messages and provide multilingual assistance.

**Live Application:**
https://swynex-banking-faq-assistant-97udc7wznksfgkzkwwyvzu.streamlit.app/

**GitHub Repository:**
https://github.com/Shwetha2597/SWYNEX-Banking-FAQ-Assistant

## 2. Problem Statement

Banking customers frequently face difficulties understanding banking services, transaction statuses, digital payment problems and suspicious financial messages.

Traditional FAQ systems may provide limited responses and often fail to understand variations in user questions.

SWYNEX addresses these challenges through an AI-powered assistant that provides accessible, interactive and context-aware banking information.

## 3. Project Objectives

- Develop an intelligent banking FAQ assistant.
- Integrate machine learning and natural language processing techniques.
- Support text and voice-based interactions.
- Provide multilingual banking assistance.
- Identify suspicious message patterns.
- Explain common transaction statuses.
- Evaluate AI response matching and failure handling.
- Provide a simple and accessible user interface.

## 4. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Application development |
| Streamlit | User interface |
| SQLite | User data, feedback and query logging |
| Pandas | Dataset processing and analytics |
| Scikit-learn | TF-IDF vectorization and similarity matching |
| Sentence Transformers | Semantic question matching |
| Whisper | Speech recognition |
| Edge TTS | Speech generation |
| Hugging Face Transformers | AI model support and translation |

## 5. System Methodology

### 5.1 AI Banking FAQ Engine

The application uses two question-matching techniques:

- **TF-IDF:** Converts questions into numerical representations and compares their similarity.
- **Sentence Transformers:** Generates semantic embeddings to identify questions with similar meanings.

The system uses confidence thresholds and a fallback mechanism to avoid returning answers when a question is insufficiently relevant.

### 5.2 Context-Aware Conversations

Millie uses conversation context to improve follow-up responses.

### 5.3 Voice Assistant

- Whisper converts spoken questions into text.
- The AI engine processes the recognized question.
- Edge TTS generates spoken responses.

### 5.4 Multilingual Support

The application supports multiple languages through its translation service.

### 5.5 Scam & Fraud Shield

A rule-based system identifies suspicious message patterns and URL indicators. It provides risk warnings and safety recommendations.

### 5.6 Explain My Transaction

Millie explains transaction statuses, possible reasons and recommended next steps using simulated transaction information.

### 5.7 AI Evaluation System

An automated evaluation engine tests Millie's responses against predefined test cases.

It measures category matching, test pass rate, failures and average confidence.

## 6. Application Demonstration

The application includes the following modules:

1. Dashboard
2. Activity & Analytics
3. Text Chat
4. Voice Assistant
5. Scam & Fraud Shield
6. Explain My Transaction
7. Language Settings
8. AI Model Evaluation

### Example Inputs and Outputs

**Example 1 – Banking FAQ**

Input: What is UPI?

Output: Millie identifies the banking question and provides a relevant FAQ response.

**Example 2 – Contextual Question**

Input: My UPI payment failed but money was deducted.

Follow-up: What should I do next?

Output: Millie provides a contextual response based on the previous UPI question.

**Example 3 – Unrelated Question**

Input: How do I grow vegetables?

Output: The AI engine rejects the unrelated question and provides a safe fallback response.

**Example 4 – Scam Detection**

Input: A suspicious message requesting an OTP with urgent instructions and a suspicious URL.

Output: The Scam & Fraud Shield identifies suspicious indicators and displays safety recommendations.

**Example 5 – Transaction Explanation**

Input: UPI Payment – Debit ₹450 – Successful.

Output: Millie explains the successful transaction and provides the appropriate next steps.

### Application Screenshots

#### Dashboard
![Dashboard](screenshots/dashboard.png)

#### Text Chat
![Text Chat](screenshots/text-chat.png)

#### Voice Assistant
![Voice Assistant](screenshots/voice-assistant.png)

#### Scam & Fraud Shield
![Scam & Fraud Shield](screenshots/scam-fraud-shield.png)

#### Explain My Transaction
![Transaction Explanation](screenshots/explain-transaction.png)

#### Activity & Analytics
![Analytics](screenshots/activity-analytics.png)

#### Language Settings
![Language Settings](screenshots/language-settings.png)

#### AI Model Evaluation

![Evaluation Overview](screenshots/ai-model-evaluation-overview.png)

![Detailed Evaluation Results](screenshots/ai-model-evaluation-results.png)

![Failure Analysis](screenshots/ai-model-evaluation-failures.png)
## 7. AI Evaluation and Testing

The automated evaluation dataset contains 21 test cases.

| Evaluation Metric | Recorded Result |
|---|---:|
| Total test cases | 21 |
| Passed tests | 21 |
| Failed tests | 0 |
| Test pass rate | 100% |
| Category accuracy | 100% |
| Average similarity score | 0.756 |

The dataset includes banking FAQ questions, an unrelated question, empty input and invalid model selection.

These results represent one recorded evaluation run. Category accuracy measures category matching, not the factual correctness of every generated answer.

## 8. Installation and Execution

### Requirements

- Python 3.10 or compatible version
- Git
- Internet connection for initial model downloads and online speech services

### Installation

Clone the repository:

```bash
git clone https://github.com/Shwetha2597/SWYNEX-Banking-FAQ-Assistant.git
```

Navigate to the project:

```bash
cd SWYNEX-Banking-FAQ-Assistant
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the application:

```bash
streamlit run app.py
```

Run the automated evaluation separately:

```bash
python -m services.ai_evaluator
```

## 9. Project Limitations

- The application is an educational banking assistant prototype.
- It does not connect to real bank accounts or process financial transactions.
- Banking information is limited to the available FAQ dataset.
- Semantic similarity scores are not probabilities.
- The scam detector uses heuristic rules and cannot definitively confirm fraud.
- Speech recognition and translation quality may vary.
- Model performance depends on the quality and coverage of the evaluation dataset.

## 10. Responsible AI and Ethics Notes

**Privacy and Data Protection**
- Users must not enter real OTPs, PINs, passwords or CVVs.
- The application uses simulated banking information.
- User query and feedback information is stored in the local SQLite database.

**AI Transparency**
- AI similarity scores should not be treated as certainty.
- Scam risk scores are heuristic indicators, not definitive fraud verdicts.
- Users should verify important banking information through official bank channels.

**Responsible Use**
- Millie provides informational assistance rather than professional financial advice.
- The application does not execute real financial transactions.
- AI-generated responses may contain errors and should be independently verified when necessary.

## 11. Future Enhancements

- Improved conversational AI capabilities.
- Expanded and more diverse banking FAQ datasets.
- OCR-based scam screenshot analysis.
- Advanced fraud detection techniques.
- More comprehensive multilingual evaluation.
- Improved automated response-quality assessment.

## 12. Conclusion

SWYNEX demonstrates how AI models and machine learning techniques can be integrated into an interactive banking assistance application.

The project combines semantic question matching, voice interaction, multilingual support, transaction explanation, scam awareness and automated AI evaluation in one application.

This internship project provided practical experience in Python development, AI model integration, application testing, error handling and deployment.

---

**Developed as part of the SWYNEX Technologies Internship.**