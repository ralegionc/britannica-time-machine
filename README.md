# Britannica Time Machine

What causes cholera? In 1771 the answer was bad air and bile. By 1911 it was a bacterium with a name.

This project lets you ask the *same* question to **twelve encyclopaedias**, from the first Britannica of 1771 to today's Wikipedia. Each one can only answer from its own pages. You get a row of answers and can watch knowledge change.

![Answers to the same questions across twelve eras](outputs/figures/answer_grid.png)

## Getting 250 years of books into a computer

The old volumes have been scanned by the National Library of Scotland. A program then turned the pictures of pages into text, which is called **OCR**. For 200-year-old books it doesn't go well. This is the real result for a line from 1771:

```
To diffufe the knowledge of Science, is the profefled defign of the fol¬
lowing work.
```

That should be "To diffuse the knowledge of Science, is the professed design of the following work." In those days printers used a long letter **ſ** for *s*, and it looks almost exactly like an *f*. The computer reads *fcience* and *defign*, so a search for "science" finds nothing.

**The fix.** You can't just change every *f* into an *s*, because "of" would become "os". So for each word I check: is it missing from the dictionary, *and* does swapping an *f* for an *s* make a real word? Only then do I change it. The dictionary comes from the 1911 edition, which people have already checked by hand.

It worked. In the oldest books, about 14% of the words were unknown at first, and about 5% after the fix.

There's a nice bonus. The fix changes one word in ten up to the 1817 edition, and none from 1823 on. That's the long s disappearing from English printing, and you can see it in the numbers.

**Finding the articles.** The volumes are one long text with no divisions. But article titles were printed in CAPITALS, and there's no long s in capitals. So the titles survived the scan, and I use them to cut the text into 198,323 articles.

## How a question gets answered

This is a form of **RAG** (retrieval-augmented generation), the method behind many AI assistants: first search, then answer from what you found.

1. **Search.** Each era has its own sealed index, so 1771 can never peek at 1911. The search scores a piece of text by the words it shares with the question, and gives rare words more weight. This method is called **BM25**.
2. **Answer.** Either I show the best passage, or a language model running on my own computer writes an answer from it.
3. **Admit it.** If an era has nothing about the subject, it has to say so. In 1771, nobody could explain how traits are inherited.
4. **Check for time travel.** An AI pretending to be from 1771 will happily mention bacteria. So every word in an answer is checked against the words that era really used. Anything too modern gets flagged.

## What's in it

| Era | Articles |
|---|---|
| 1771 to 1860 (ten editions) | 198,323 |
| 1911 | 36,757 |
| Today (Wikipedia) | 36,227 |

I asked ten questions of all twelve eras, twice: once with quotes only and once with a language model.

## Try it yourself

Download the project and open [outputs/report.html](outputs/report.html) in your browser. It has every question, every answer and where each came from.

To run the checks:

```bash
git clone https://github.com/ralegionc/britannica-time-machine
cd britannica-time-machine
pip install -r requirements.txt
python -m pytest tests
```

Building everything yourself with `python run_all.py` downloads the books from the original libraries. That takes a long time and several gigabytes.

## What it can't do

- **Ten questions is a small number.** It's enough to show the idea, not to measure it.
- **The search matches words, not meaning.** If an old book uses a different name for something, it may be missed. I added a list of subjects that changed their name.
- **Nobody has checked every answer by hand** to see if it really follows from the source. That's the next step.

## Finding your way around the code

| File | What it does |
|---|---|
| `src/ocr.py` | Repairs the old text |
| `src/s05_segment_entries.py` | Cuts volumes into articles |
| `src/s06_link_entries.py` | Finds the same subject in different eras |
| `src/s07_build_indexes.py` | Builds a search index for each era |
| `src/s08_answer.py` | Answers, or admits it can't |
| `src/s09_diff.py` | Compares the answers |

The files are numbered in the order they run. Start with `ocr.py`.

## Want the details?

The [technical write-up](docs/TECHNICAL.md) covers every step and the surprises in the data sources.
