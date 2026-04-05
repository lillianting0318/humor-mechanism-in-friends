# **COLX 523 – Sprint 3 Meeting Rundown**

***Deadline: Sunday, Mar 8th, 11:59pm.***

## **Task 1: Finish annotation (1000 instances)**

* Document all intermediary files (CSVs, Excel sheets, etc.)  
* Produce a single "best" final annotation (not multi-annotator) in an appropriate format (one-token-per-line CSV or XML tags)  
* Include all code for data prep and conversion from raw → final annotation  
* Write a clear step-by-step list linking raw corpus → final annotation, with links to code/files  
* **Brief writeup** on how the annotation process went \+ any challenges

## **Task 2: Interannotator agreement (IAA) study**

* Choose an appropriate IAA measure and justify the choice  
* Calculate agreement  
* Discuss reliability — if agreement is low, explain why and propose improvements  
* Link to IAA calculation code  
* Important: low agreement due to lack of quality control will cost points

## **Task 3: Interface plan (100–500 words \+ mockup image) (Thu)**

* Web interface using FastAPI backend \+ HTML frontend  
* Must include: (a) search functionality over the full corpus, (b) an option to access/filter by annotation  
* Write up the plan with justification of design choices  
* Provide a mockup image of the interface

* **bar chart/pie chart/curve plot**  
* **search by keyword**  
* **filter by character, season, humor type, episode**

## **Task 0: Repo housekeeping**

* Follow Sprint 1 file/branch conventions  
* Store annotations alongside the corpus in a sensible way \+ document the relationship  
* Optional bonus: experiment with annotation options

e.g., vary remuneration, number of annotators, qualifications, or include an ML annotator in the IAA study

## **To discuss**

1. When Meeting with Garrett?  
   1. Thu afternoon  
2. Undergrad?  
   1. yes  
   2. annotate the 100 lines in 1st episode among 4 seasons  
3. Who annotate what?  
   1. 125 humor tag (include other humor) /per
4. Overlap plan?  
   1. First 100 lines of Episode 1 (across 4 seasons), all lines incl. non-humor (LLM annotate, human review)  
5. Deadlines?  
   1. annotation: Wed end of day  
   2. IAA: Fri end of day  
   3. Interface plan: Sat end of day  
6. Work in parallel or progressively?

## Output

1. Annotation  
   1. IAA calculation code: https://github.ubc.ca/MDS-CL-2025-26/COLX\_523\_adv-corp-ling\_students/blob/master/lectures/Inter-annotator/interannotator\_agreement.ipynb

   2. intermediary files (每個annotator標註的原始檔.json)

   3. 合併annotator結果的code (Step-by-step how raw corpus → final annotation)  
   4. Brief discussion (Annotation Writeup)

     B. IAA documentation (measurement)  
     C. Interface Plan

## TO-DO

* agnes: annotation mismatch \+ IAA analysis  
* infinity: ~~feed .json to Claude~~ \+ 畫畫  
* Lillian:  IAA code  
* Vincent：interface plan  
  