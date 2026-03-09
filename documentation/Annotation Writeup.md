\#\#\# Annotation Procedure

1. We scraped transcript data using \`src/scrape\_friends.py\` for all available episodes of Friends from a public transcript website. The raw transcript data was then cleaned and converted into a structured JSON format. Each utterance was stored together with metadata such as season, episode, title, speaker, and surrounding dialogue context.  
2. We loaded the JSON data (data/corpus/friends\_corpus.json) into our annotation tool. The annotation tool was implemented as a web-based interface to improve annotation efficiency and consistency. The interface allows annotators to view each utterance together with its surrounding context and assign one humor label from the predefined schema.  
3. Each annotator exported their annotations as a separate JSON file after completing their assigned portion of the data. These intermediary annotation files are stored in \`data/annotations/\`, with filenames following the format \`annotator\_\[name\].json\`.  
4. We wrote a Python script (`src/merge.py`) to merge the individual annotation files into a final combined annotation file. This final file serves as the basis for our later inter-annotator agreement analysis and corpus interface development.

\#\#\# Annotation Challenges

During the annotation process, we encountered several challenges. 

First, humor is highly subjective, so annotators may interpret the same utterance differently depending on their personal sense of humor and interpretation of the context. 

Second, the label "Other humor" sometimes became a broad category, and annotators occasionally described the humorous mechanism differently in their notes.

Finally, we found it difficult to decide whether setup lines in a dialogue should be annotated as humorous. In many cases, a line functions as a setup for a later punchline rather than being humorous by itself, which makes the annotation decision less straightforward.

\#\#\# Mismatch with Interannotator Agreement

1. Overuse of the `other` label: The LLM noticeably over-predicted `other` (322 instances vs. 245 human), frequently assigning it to utterances that human annotators labelled as `none`, `sarcasm/irony`, or `teasing/banter`. This confirms the challenge noted earlier — that `other` tends to become an overly broad catch-all category.  
2. `none` misclassified as `other`: The confusion matrix shows 118 instances where human annotators labelled an utterance as `none` but the LLM labelled it as `other`. For example, Phoebe's line *"Just, 'cause, I don't want her to go through what I went through with Carl- oh\!"* was judged as non-humorous by humans, yet the LLM tagged it as `other`. This suggests the LLM applies a lower threshold for detecting humor than human annotators.  
3. Confusion among `teasing/banter`, `sarcasm/irony`, and `other`: These three labels were frequently conflated. There are 29 instances that human label as `teasing/banter`, but the LLM label as `other`, 6 of them are labelled as `sarcasm/irony`. For instance, Monica's line *"Well, I guess we've established who's staying here with Monica..."* was labelled `teasing/banter` by humans but `sarcasm/irony` by the LLM. This reflects the subjective nature of humor discussed in the Annotation Challenges, where the boundaries between these categories are subtle and context-dependent, making consistent classification difficult even for an LLM.

