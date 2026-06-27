# 🤖 Interview Prep Bot

Enter a job title and company → get a personalized interview prep sheet with technical questions, behavioral questions, and model answers.

## Features

- 🧠 **Technical questions** tailored to the specific role and stack
- 💬 **Behavioral questions** using STAR framework
- 🏢 **Company-specific** questions based on known culture/values
- ✅ **Model answers** for every question
- 🔄 Regenerate questions until you're ready
- 💾 Export prep sheet as PDF or markdown

## Setup

```bash
git clone https://github.com/nki9i/interview-prep-bot
cd interview-prep-bot
pip install -r requirements.txt
export OPENAI_API_KEY=your_key_here
streamlit run app.py
```

## Usage

1. Enter **role** (e.g. "Data Scientist"), **company** (e.g. "Stripe"), and **experience level**
2. Optionally paste the job description for extra precision
3. Click **Generate** — get 20 questions with model answers
4. Click individual questions to expand model answers
5. Export as Markdown or PDF

## Tech Stack

Python · OpenAI GPT-4o · Streamlit · Markdown
