# Ask My Notes

Ask a question about your own notes. This program finds the most relevant parts
and builds a prompt you can paste into any AI chatbot, so the answer comes from
your notes instead of a guess.

## Use it

You need Python 3 and a folder of `.txt` or `.md` files.

```bash
python3 ask_my_notes.py my_notes "When is the biology test?"
```

It prints something like this:

```text
Answer the question using only the notes below. Cite the note number for each
fact. If the notes don't contain the answer, say so.

Notes:

[1] From bio.md:
Biology test is on Friday at 9.

Question: When is the biology test?
```

Paste that into the AI tool you use. Add `--limit 5` to include more passages.

## How it works

This is the core of a technique called retrieval-augmented generation, or RAG:

1. **Split** every file into paragraphs.
2. **Score** each paragraph with BM25, a standard search formula. Rare words that
   match your question count for more than common ones.
3. **Build** a prompt from the best matches and your question.

Many AI tools that answer questions about documents work in a similar way.

## Good to know

- The search runs on your computer. Your notes go to an AI company only if you
  paste the prompt into its tool, so check it for private details first.
- It matches words, not meaning. If you wrote "exam", asking about a "test" may
  miss it.
- AI can still misread your notes, so check the passages it cites.
