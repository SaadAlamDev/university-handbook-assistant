# University admissions FAQ chatbot

This Python 3 command-line app searches a local FAQ file and uses Groq to classify or answer questions. The bundled FAQs cover FAST-NUCES admissions.

## Search the FAQs

From the project directory, run the app and try entering `credit hour`. Search looks for the text anywhere in each question or answer, ignoring case. It uses the standard library and runs without a Groq API key.

```sh
python3 faq_chatbot.py
```

## Set up Groq

Create a virtual environment and install the official Groq SDK.

```sh
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

Create a key in the Groq Console. In Bash, run the first command and paste your key at the hidden prompt. This keeps the key in your shell environment and out of your source files. [Groq API keys](https://console.groq.com/keys)

```bash
read -rs -p 'Groq API key: ' GROQ_API_KEY
export GROQ_API_KEY
```

## Classify a question

Run the classifier with a quoted question.

```sh
python3 faq_chatbot.py classify "What is the fee per credit hour?"
```

The expected output is `fees`. The command sends the question to Groq and prints one category from `applications`, `admission_tests`, `fees`, or `other`.

## Ask the FAQs a question

`ask` ranks entries by word overlap and sends up to three matches with the question to Groq. The CLI prints source URLs from the local FAQ file.

The bundled fee entry gives the answer as Rs 12,000 per credit hour starting Fall 2026. After setting up Groq, try this question.

```sh
python3 faq_chatbot.py ask "What is the fee per credit hour?"
```

The FAQs mention fee payments, but give no installment policy. Expect `The retrieved FAQs do not contain the answer.` for this question.

```sh
python3 faq_chatbot.py ask "Can I pay the admission fee in installments?"
```

If there are zero matches, the CLI prints `No matching FAQs found for that question.` and skips Groq.

## Run the tests

The classifier and answer tests mock Groq and run without an API key or a network connection.

```sh
python3 -m unittest -v
```


