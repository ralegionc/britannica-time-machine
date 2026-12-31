# Britannica Time Machine

What causes cholera? In 1771 the answer was bad air and bile. By 1911 it was a bacterium with a name.

This project lets you ask the *same* question to **twelve encyclopaedias**, from the first Britannica of 1771 to today's Wikipedia. Each one can only answer from its own pages. You get a row of answers and can watch knowledge change.

It began as a demo with ten questions. It is now a measurement: **92 questions**, a hand-checked test of whether the search finds the right article, and a check of whether each answer really follows from the pages it came from.

![What each edition said, question by question](outputs/figures/headline_grid.png)

Each square is one question in one edition, answered by quoting the edition's own text. Green means the edition already gives today's answer, red means it confidently gives an older one, grey means it has nothing to say, and orange means the quote doesn't clearly take either side.

Across all 92 questions:

- **80** reach today's answer somewhere along the way.
- **56** gave a confidently old answer first, in at least one edition. In the typical case the old answer sat in about four or five editions, covering **46 years**.
- Once science settled a question, the encyclopaedia took a typical **18 years** to catch up.
- Medicine was the slowest. A typical wrong medical answer stayed in print for **76 years**, against 33 for the rest of science. Yellow fever was blamed on contagion or bad air in every edition from 1771 to 1860. Heat was a fluid called *caloric* from 1784 until 1860, ten years after the idea had been dropped.

These are counts of words, not readings of every page, so treat them as a broad picture (see "What it can't do").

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

1. **Search.** Each era has its own sealed index, so 1771 can never peek at 1911. There are two kinds of search, and they can be combined (more below).
2. **Answer.** Either I quote the best sentences, or a small language model running on my own computer writes an answer from them.
3. **Admit it.** If an era has nothing about the subject, it has to say so. In 1771, nobody could explain how traits are inherited.
4. **Check for time travel.** An AI pretending to be from 1771 will happily mention bacteria. So every word in an answer is checked against the words that era really used. Anything too modern gets flagged.
5. **Check the answer against the pages.** A separate model reads each sentence of the answer next to the pages it came from and decides whether the pages really say it.

## What's in it

| Era | Articles |
|---|---|
| 1771 to 1860 (ten editions) | 198,323 |
| 1911 | 36,765 |
| Today (Wikipedia) | 35,880 |

The questions are in [eval/questions.yaml](eval/questions.yaml): 92 of them, across science, medicine, geography, people, politics and technology. Some have answers that changed (what is heat?), some ask about things that were renamed (Ceylon is now Sri Lanka, consumption is now tuberculosis), some could not be answered at all before a certain date (radioactivity), and some never really changed (what causes a rainbow?), as a control.

## Does the search find the right article?

The first version only had **word search**. It scores a passage by the words it shares with the question, giving rare words more weight (this is called **BM25**). Its weakness is obvious once you look at old books: ask "What causes tuberculosis?" and the 1771 edition never prints the word *tuberculosis*. It calls the disease *consumption* or *phthisis*.

So I added **meaning search**. A small model turns every passage into a list of 512 numbers (an **embedding**) so that passages about similar things get similar numbers, even when they use different words. A question is turned into numbers the same way, and the closest passages win. **Hybrid** search runs both and merges the two rankings.

To measure them I built a test by hand: for 81 of the questions, I found the article in each edition that should answer it, 533 question-and-edition pairs in all, and checked every one by reading it. Then I asked each question and counted how often the right article came back in the top 10.

![Finding the right entry for a plain question, by era and method](outputs/figures/retrieval_comparison.png)

| Asked as a plain question | Word search | Meaning search | Hybrid |
|---|---|---|---|
| All 533 pairs | 63% | **80%** | 77% |
| Subjects that were renamed | 49% | **80%** | 78% |
| The 1771 edition alone | 24% | **53%** | 47% |

Meaning search wins, and it wins most where the old book uses a different name. Word search can be helped by telling it the old names (the project keeps a list). With the names added to the question, hybrid search is best of all: the right article is in the top 10 for **90%** of pairs, and **93%** for renamed subjects.

A second, larger test that nobody chose by hand points the same way. It uses the opening of each modern Wikipedia article, with the subject's name removed, and asks each old edition to find its own article on that subject (480 pairs): word search 28%, meaning search 44%, hybrid 40%.

## Do the answers follow from the pages?

An answer can come from the right pages and still say something the pages don't. So every answer is cut into sentences, and each sentence (a **claim**) is checked against the passages it came from. The checker is a small model trained for one job: given a passage and a sentence, does the passage back the sentence up? This kind of model is called **NLI** (natural language inference).

**Can the checker be trusted?** I took 52 claims from the language-model answers, read their sources, and labelled each one myself: 31 supported and 21 not. Then I compared the checker with my labels.

| Checker | Shown | Agrees with me | Kappa | When it says "supported", it's right | Supported claims it finds |
|---|---|---|---|---|---|
| small | whole passages | 62% | 0.29 | 87% | 42% |
| small | best two-sentence windows | 65% | 0.31 | 76% | 61% |
| larger | whole passages | **71%** | **0.43** | 83% | 65% |
| larger | best two-sentence windows | 69% | 0.40 | 83% | 61% |

Kappa measures agreement beyond what you'd get by luck: 0 is chance and 1 is perfect, so about 0.4 is moderate. The larger checker is clearly better than the small one. On this laptop, showing it the best windows instead of whole passages was much faster and almost as good, so that's what I used for the full count. The checker is strict: when it says a claim is supported it is usually right, but it misses about four in ten claims that really are supported.

**The results**, over every language-model answer and a sample of 40 quoted answers per search:

![How much of each answer follows from its own edition](outputs/figures/faithfulness.png)

| Answers | Answers checked | Claims the checker accepts | Answers with every claim accepted |
|---|---|---|---|
| Quoted sentences (all three searches) | 120 | 98% | 96% |
| Language model with word search | 453 | 50% | 42% |
| Language model with hybrid search | 434 | 50% | 41% |

Quoted answers pass almost every time, which is a useful check on the checker: they are copied from the passages, so they should. The language-model answers pass about half the time. Because the checker misses so many good claims, the true share is likely higher, very roughly 70% once you correct for that, but that is an estimate, not a measurement.

Two more things stand out. Better search did not make the model more faithful: hybrid search finds the right article more often, but the model's answers were no better supported. It did make them a little less anachronistic: 17% of hybrid answers slipped in a word too modern for their era, against 21% with word search. And no edition comes out well: the share of accepted claims ranges from about a quarter (1801, which is a supplement to an earlier edition rather than a full one) to about two thirds (1860), with no clear trend over time.

## Try it yourself

Download the project and open [outputs/report.html](outputs/report.html) in your browser. It has every question, every answer and where each came from.

To run the checks:

```bash
git clone https://github.com/ralegionc/britannica-time-machine
cd britannica-time-machine
pip install -r requirements.txt
python -m pytest tests
```

Building everything yourself with `python run_all.py` downloads the books from the original libraries. That takes a long time and several gigabytes. The model answers need [Ollama](https://ollama.com) with the `qwen2.5:1.5b` model, and run separately, because they take hours on an ordinary computer.

## What it can't do

- **Whether an answer is old or new is decided by word lists.** Each question has a short list of words that mark the old answer (such as *miasma*) and the new one (such as *bacterium*). That is quick and repeatable, but crude: an edition that mentions a word only to reject it still counts. A few results look odd for this reason, for example editions that use a "modern" word decades before the date I give for it being settled.
- **The answer checker is strict.** It agrees with my hand labels about 70% of the time. When it says a sentence is supported, it is usually right (about 83%), but it misses about a third of sentences that really are supported. So its supported shares are a floor, not an exact figure.
- **The language-model answers cover half the questions.** A small model on an ordinary laptop takes 20 to 35 seconds per answer, so I ran it on every second question (46 of them).
- **The model is small.** It runs on my own computer with no paid service, so it sometimes writes things its sources don't say, and slips in modern ideas. Both are measured above rather than hidden.
- **The hand-checked tests were built by one person.** I read every article in the retrieval test and labelled the 52 claims myself. A second reader would make them stronger.
- **Old scans still have errors.** The repair fixes the long s, but not every misread letter.

## How it was built

1. **Text.** Scans of ten Britannica editions from 1771 to 1860 come from the National Library of Scotland. The 1911 edition comes from Wikisource, where people have corrected it by hand, and today's answers come from Wikipedia.
2. **Repair and split.** The long-s fix described above, then cutting each volume into articles at the capitalised titles.
3. **Linking.** The same subject is matched across editions, including subjects that were renamed.
4. **Indexes.** Every article is cut into short passages (2.4 million in all). Each era gets its own word-search index and its own meaning-search index. The meaning model is a small one that runs on an ordinary processor, about 2,700 passages a second. Larger models were about a hundred times slower here.
5. **Questions.** I wrote the 92 questions by hand. Each has the date science settled it where there is one, the old and new names, and the words that mark old and new answers.
6. **Tests I built by hand.** I found the right article for each question in each edition, 2,356 checked articles in all, for the retrieval test. I also labelled 52 answer sentences as supported or not, by reading their sources, to test the answer checker.
7. **Answers.** Every question is answered in every era by quoting, with each of the three searches. Half the questions are also answered by a small language model (`qwen2.5:1.5b` through Ollama), with word search and with hybrid search.
8. **Checking.** A language-understanding model (`nli-deberta-v3-base`) compares each answer sentence with its sources. I tried two sizes and two ways of showing it the sources, and kept the one that agreed best with my labels for the price.
9. **Comparing.** Per question, the program finds when today's answer first appears, how long an old answer stayed, and how long after the settled date the encyclopaedia caught up.

Everything runs on one laptop processor, with no paid service. `python run_all.py` runs the whole chain, and `python run_all.py --quick` builds a small sample version.

## Finding your way around the code

| File | What it does |
|---|---|
| `src/ocr.py` | Repairs the old text |
| `src/s05_segment_entries.py` | Cuts volumes into articles |
| `src/s06_link_entries.py` | Finds the same subject in different eras |
| `src/s07_build_indexes.py` | Builds a word-search index for each era |
| `src/s07b_dense_index.py` | Builds a meaning-search index for each era |
| `src/retrieval.py` | Word, meaning and hybrid search |
| `src/s07c_retrieval_check.py` | Measures the three searches on the hand-checked test |
| `src/s08_answer.py` | Answers, or admits it can't |
| `src/s08b_faithfulness.py` | Checks every answer against its pages |
| `src/s09_diff.py` | Compares the answers, and finds what was wrong for how long |
| `src/s10_render.py` | Draws the figures and the report page |

The files are numbered in the order they run. Start with `ocr.py`.

## Want the details?

The [technical write-up](docs/TECHNICAL.md) covers every step and the surprises in the data sources.
