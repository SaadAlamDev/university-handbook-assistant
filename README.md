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

By default, `ask` ranks entries by word overlap and sends up to three matches with the question to Groq. The CLI prints source URLs from the local FAQ file.

The bundled fee entry gives the answer as Rs 12,000 per credit hour starting Fall 2026. After setting up Groq, try this question.

```sh
python3 faq_chatbot.py ask "What is the fee per credit hour?"
```

The FAQs give no swimming-pool information. Expect `The retrieved FAQs do not contain the answer.` if retrieval finds entries for this question.

```sh
python3 faq_chatbot.py ask "Does the campus have a swimming pool?"
```

If there are zero matches, the CLI prints `No matching FAQs found for that question.` and skips Groq.

### Use embedding retrieval

In a Python 3.10 or newer virtual environment, install the optional FastEmbed dependency.

```sh
python3 -m pip install -r requirements-embedding.txt
```

The first embedding run downloads the MiniLM model. FastEmbed caches it for later runs. Set `FASTEMBED_CACHE_PATH` to choose the cache directory and `HF_HUB_OFFLINE=1` to use the cached model offline. The model runs on CPU and turns the query and each FAQ's combined question and answer into 384-number vectors. The ranker sorts by cosine similarity and takes the first three without a score cutoff. [Qdrant FastEmbed example](https://qdrant.tech/documentation/tutorials-develop/search-as-you-type/) · [MiniLM model card](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2)

```sh
python3 faq_chatbot.py ask --retrieval embedding "Can I mail my paperwork to be considered for a place at the university?"
python3 faq_chatbot.py ask --retrieval embedding "Can I pay the admission fee in installments?"
python3 faq_chatbot.py ask --retrieval embedding "Does the campus have a swimming pool?"
```

Ranking runs locally without an API key. `ask` still needs `GROQ_API_KEY` to generate the answer and citations from the retrieved FAQs.

## Evaluate retrieval offline

From the project directory, run either ranking method that `ask` uses against the same 11 labeled questions. Both evaluations run without Groq or an API key. The keyword-only command also runs without FastEmbed. [Evaluation questions](data/retrieval_eval.json)

```sh
python3 evaluate_retrieval.py
python3 evaluate_retrieval.py --retrieval both
```

The script prints each expected FAQ, the ranked results, and cosine scores for embedding results. Hit@1 and Hit@3 count only cases labeled answerable. Every row below uses the current 10-FAQ corpus. The original set had 10 questions, with installments labeled out of scope. The updated set has 11 questions, with installments labeled answerable and a new out-of-scope question about the tuition refund deadline.

| Labels | Retrieval | Hit@1 | Hit@3 | Out-of-scope queries with results |
| --- | --- | --- | --- | --- |
| Updated (11 questions) | Keyword | 7/9 (77.8%) | 7/9 (77.8%) | 2/2 |
| Updated (11 questions) | Embedding | 8/9 (88.9%) | 9/9 (100%) | 2/2 |
| Original (10 questions) | Keyword | 7/8 (87.5%) | 7/8 (87.5%) | 2/2 |
| Original (10 questions) | Embedding | 7/8 (87.5%) | 8/8 (100%) | 2/2 |

MiniLM retrieved the application FAQ at rank 3 for the mail paraphrase and the installment FAQ at rank 1 for the installment question. Keyword retrieval missed both in its top three. Both methods returned entries for each question still labeled out of scope, the swimming-pool question and the tuition refund deadline.

The new deadline question shares the phrase “tuition fee” and the word “refund” with the refund FAQ. Both methods retrieved that FAQ, but it refers to HEC guidelines without giving a tuition refund deadline. The question tests whether a strong topic match can still leave the requested fact unanswered.

## Try the admissions calendar over local MCP

From the project directory, use Python 3.10 or newer. If you already have `.venv`, skip the first command. The demo needs only the official MCP Python SDK and runs without a model or API key. [MCP Python SDK](https://py.sdk.modelcontextprotocol.io/)

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-mcp.txt
.venv/bin/python admission_mcp_demo.py
```

1. `main()` starts the server as a child process using the same Python interpreter. The SDK initializes the connection over the server's standard input and output. The client sends `tools/list` and prints the advertised tool name. [Demo client](admission_mcp_demo.py) · [MCP stdio transport](https://py.sdk.modelcontextprotocol.io/client/transports/#stdio)
2. The client sends `tools/call` with the name `find_admission_events` and the arguments `{"start_date": "2027-05-10", "end_date": "2027-05-15"}`. The registered server function calls `admission_events.find_admission_events(start_date, end_date)`, which validates the dates and reads the bundled fictional calendar. [MCP server](admission_mcp_server.py) · [Calendar lookup](admission_events.py)
3. The SDK sends back a tool result with `structuredContent` containing `sample_calendar` and `events`, plus a text copy in `content`. The client prints the MCP result as JSON before making the next call. [MCP structured output](https://py.sdk.modelcontextprotocol.io/servers/structured-output/)

| Dates sent | What the demo prints |
| --- | --- |
| `2027-05-10` through `2027-05-15` | `isError: false` with the online admissions information session and Lahore campus tour |
| `2027-05-16` through `2027-05-19` | `isError: false` with `events: []` |
| `2027-02-30` through `2027-05-15` | `isError: true` with a message that `start_date` must be a valid date in `YYYY-MM-DD` format |

## Run the tests

The tests use fake embeddings and mocked Groq responses, so they run without a model download, an API key, or a network connection.

```sh
python3 -m unittest -v
```


