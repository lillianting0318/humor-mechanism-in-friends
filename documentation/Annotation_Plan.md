\#\#\# Objective  
In this project, we will conduct utterance-level humor classification on the dialogue corpus collected from the TV series *Friends*.  
Each annotation unit corresponds to one utterance. The goal is to classify whether the utterance contains humor, and if so, what type of humor mechanism it represents.

### \#\#\# Annotation Labels

We will use the following 6 mutually exclusive labels:

1. **Sarcasm**: Ironic or mocking statements where the literal meaning differs from the intended meaning.  
2. **Pun:** Humor based on intentional wordplay, lexical ambiguity, or phonological similarity.  
3. **Teasing**: Humor targeting another character (mocking, playful insult, exaggerated criticism).  
4. **Self-deprecating:** Humor where the speaker makes fun of themselves.  
5. **Others humor**: Humor that does not fall into the above categories (e.g., situational humor, absurdity, exaggeration, character-based humor).  
6. **Non-humorous**: Utterances that do not contain humor.

\#\#\# Annotation Tools

We developed a custom React-based annotation tool for this project, available in our repository at \[annotation\_tool.jsx\](https://github.ubc.ca/yijiajie/COLX\_523\_Project/blob/main/annotation\_tools/annotation\_tool.jsx). The tool is designed to streamline the manual annotation process for humor mechanism labeling. A user manual is also provided for deploying the application locally. The tool reads in a standard-formatted JSON file, and annotators just need to select labels from a drop-down menu to complete each annotation. An optional notes column is included for annotators to provide further explanations or justifications for their labeling decisions.

We will primarily rely on manual annotation, as humor mechanism detection is a highly subjective and context-dependent task that conventional models struggle to perform reliably. For the remainder of the corpus beyond the initial 1,000 manually annotated instances, we plan to explore semi-automated approaches such as Label Studio with LLM integration, leveraging our manually annotated data as a reference. We will adopt this approach only if the resulting label accuracy is satisfactory when validated against our manual annotations.

\#\#\# Annotators

All group members will serve as annotators. In addition, we plan to recruit 1–2 external volunteers to assist with the annotation effort, helping increase throughput and provide additional inter-annotator agreement data. Volunteers are preferably native English speakers who can pick up on the nuances of humor in the transcripts.

\#\#\# Annotator Overlap Plan

1. 10–20% of the total utterances will be selected for multi-annotator overlap  
2. Each overlapping utterance will be independently labeled by 3 annotators  
3. Inter-annotator agreement will be measured using Fleiss' Kappa (suitable for multi-class, multi-annotator settings)  
4. Acceptable agreement threshold set at `κ` ≥ 0.70; if below, annotation guidelines will be reviewed and revised  
5. Disagreements will be resolved by majority vote (2 out of 3); ties escalated to a lead annotator  
6. An initial pilot round (e.g., 50–100 utterances) will be fully overlapped to calibrate guidelines before full-scale annotation begins  
7. Overlap results will be reviewed at regular checkpoints (e.g., every 500 utterances) to catch drift early

\#\#\# Annotation Schema

Annotation Unit

1. One utterance per annotation instance, as segmented from the Friends dialogue corpus.  
2. Each utterance is provided with the following metadata for context reference: `season`, `episode`, `title`, `speaker`, `line`, `prev_speaker`, `next_speaker`  
3. Metadata is provided to help annotators understand conversational context, but does not constitute part of the label

Labels

1. 6 mutually exclusive labels: `Sarcasm`, `Pun`, `Teasing`, `Self-deprecating`, `Others humor`, `Non-humorous`.  
2. Each utterance receives exactly one label.  
3. If multiple humor types are present, annotators assign the most dominant mechanism.  
4. If humor is present but does not fit any specific category → `Others humor`

Decision Rules

1. Annotators may reference `prev_speaker` and `next_speaker` context to disambiguate, but the label applies to the target utterance only.  
2. If humor relies entirely on visual/physical cues not reflected in the text → `Non-humorous`.  
3. Ambiguous cases should be noted in the notes field.

Output Format: 

1. Each annotated record includes: `season`, `episode`, `title`, `speaker`, `line`, `prev_speaker`, `next_speaker`, `label`, `annotator_id`, `notes`.

\#\#\# Expected Annotation Volume

In Sprint 2, we conducted a pilot annotation of 100 utterances. All four group members served as annotators, and each annotator labeled approximately 25 utterances. On average, annotating 25 utterances took about one hour per annotator.

Based on this pilot, we estimate that each annotator can annotate roughly 20 to 30 utterances per hour under normal conditions. All group members have agreed to continue contributing to the annotation effort in Sprint 3\.

For the next sprint, we plan to annotate approximately 1000 utterances in total. The workload will be distributed evenly across the four annotators (approximately 250 utterances per person), including the planned overlap portion for inter-annotator agreement.

Based on our current annotation speed, we estimate that each member will spend approximately 10 to 15 hours on annotation during Sprint 3\. These estimates are preliminary and will be adjusted if the pilot analysis reveals unexpected difficulties or inconsistencies in the annotation process.

\#\#\# Quality Control

We implement several measures to maintain annotation quality: 

1. Conducted a pilot annotation of 100 utterances to verify that the label definitions, annotation interface, and workflow function as expected. Any disagreements observed during the pilot are being reviewed and used to refine the annotation guidelines before large-scale annotation begins.  
2. Inter-annotator agreement will be ensured through the planned multi-annotator overlap (see Annotator Overlap Plan for details).  
3. Disagreements in the main annotation phase will be resolved by majority vote. In cases where no majority is reached, the item will be reviewed by a designated lead annotator.  
4. Periodically monitor agreement statistics during the annotation process to detect potential annotation drift and maintain consistency across annotators.   
5. Flag ambiguous cases and discuss them within the team to maintain consistency.

