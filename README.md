# Byline Prompt Injection

This project simulates how prompt injection works in Byline. The `defense.py` file mimics what a theoretical solution
could look like for Byline. The `vulnerable.py` is a clone of how the LLM is called in Byline to visualize why it's
vulnerable.

## Requirements

- Python 3.9+
- An OpenAI API key

## Installation

Set up a Python virtual environment and install the dependencies in the `requirements.txt`. Create a `.env` file and
paste your OpenAI API key in:

```dotenv
OPENAI_API_KEY=your_key_here
```

## AI Disclosure

Gemini 2.5 Pro was consulted to help refactor the Python code for better readability and to assist in implementing the
`colorama` library for the real-time CLI visualization.