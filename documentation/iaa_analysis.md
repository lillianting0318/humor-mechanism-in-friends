# Interannotator Agreement Analysis

## Measure Selection

We used Cohen's Kappa method for our Interannotator Agreement measure, since our annotation tags included six categorical labels (`none`, `other`, `sarcasm/irony`, `teasing/banter`, `self-deprecating`, `pun`). Compared to raw percentage agreement, which can be misleadingly high when one label (in our case, `none`) dominates the distribution, Cohen's Kappa is more appropriate because it accounts for the possibility of agreement occurring by chance. Given that our label distribution is highly imbalanced (1071 out of 1547 entries labelled as `none`), correcting for chance agreement is especially important.

## Results

We compared human annotations against LLM predictions across 1,547 utterances. The results are as follows:

- Observed agreement: **0.74 (74%)**
- Cohen's Kappa: **0.4733**

A Kappa of 0.47 falls in the **moderate** range (Landis & Koch, 1977), indicating that while there is meaningful agreement between human and LLM annotations, reliability is not yet strong.

## Discussion of Reliability

The overall reliability is moderate with noticeable variation across labels. The `none` label achieved the strongest performance (F1 = 0.87), reflecting that both human annotators and the LLM could reliably identify utterances with no humour. However, several labels showed weaker agreement:

- **`other` (F1 = 0.48):** This was the most problematic label. The LLM over-predicted `other` (322 instances vs. 245 human), frequently classifying utterances as `other` when humans labelled them as `none`, `sarcasm/irony`, or `teasing/banter`. This suggests the boundary between `other` and neighbouring categories was not clear enough in our annotation guidelines.
- **`sarcasm/irony` (F1 = 0.40):** The LLM had low recall (0.32), missing many instances that humans identified as sarcastic. Sarcasm is highly context-dependent and pragmatic, making it difficult for the LLM to detect without broader conversational context.
- **`teasing/banter` (F1 = 0.42):** Similar to sarcasm, distinguishing teasing from general humour or `other` proved difficult for the LLM.

## Why Agreement is Moderate and How to Improve It

The moderate Kappa is primarily driven by ambiguity around the `other` and `sarcasm/irony` labels. To improve agreement, we could:

1. Refine the annotation guidelines with clearer definitions and explicit boundary conditions between `other`, `sarcasm/irony`, and `teasing/banter`
2. Add labelled examples for each category in the guidelines, especially for difficult edge cases
3. Conduct a calibration round where annotators discuss disagreements before the main annotation, to align interpretations
4. Reconsider the `other` category — it may be too broad and could be split into more specific sub-categories

## Code

The code used to calculate interannotator agreement is available at: [iaa_human_llm.py](https://github.ubc.ca/yijiajie/COLX_523_Project/blob/main/src/iaa_human_llm.py)
