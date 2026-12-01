# University admissions FAQ chatbot

This Python 3 command-line app searches a local FAQ file and can classify questions using Groq. The bundled FAQs cover FAST-NUCES admissions.

## Search the FAQs

From the project directory, run the app and try entering `credit hour`. Search looks for the text anywhere in each question or answer, ignoring case. It uses the standard library and runs without a Groq API key.

```sh
python3 faq_chatbot.py
```

## Classify a question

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

Run the classifier with a quoted question.

```sh
python3 faq_chatbot.py classify "What is the fee per credit hour?"
```

The expected output is `fees`. The command sends the question to Groq and prints one category from `applications`, `admission_tests`, `fees`, or `other`.

## Run the tests

The classifier tests mock Groq and run without an API key or a network connection.

```sh
python3 -m unittest -v
```

## Edit the local FAQs

1. Choose the questions you want to include from the [official FAST-NUCES admissions FAQ](https://www.nu.edu.pk/Admissions/FAQ).
2. Open `data/faqs.json` and edit the entries. Keep a single JSON list with one object per FAQ. Put the question in `question`, summarize its official answer in `answer`, and put `https://www.nu.edu.pk/Admissions/FAQ` in `source_url`. Use double quotes for keys and text values, and put commas between objects.
3. Save the file and rerun the app with a keyword from one of the new entries to check the result and its source.
