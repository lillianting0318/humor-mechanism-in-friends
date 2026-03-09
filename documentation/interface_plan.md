# Interface Plan
## Overview:
As part of our project, we will build a web interface that allows users to explore the *Friends* corpus and interact with the annotated data. The interface will use a simple HTML front-end connected to a FastAPI back-end that handles user requests and retrieves relevant information from the *Friends* corpus and annotation files. Users can explore the corpus by selecting a character on the homepage and accessing that character's dialogue through the search interface. The planned layout of the interface is illustrated in the mockup shown below (Figure 1). The full interface mockup is included in `src/demo_interface.html`.


![Figure 1: Mockup_of_Interface](./img/mockup_of_interface_1.png)
<center>Figure 1: Mockup of Interface</center>

## Search Functionality
The interface will include a keyword search feature that allows users to search across the corpus. When a user enters a keyword or phrase, the interface returns matching utterances from the transcripts together with additional information such as the speaker, season, and episode. This search function makes it easy to locate specific dialogue lines or explore language patterns that appear across different episodes. This design also allows users to quickly locate specific jokes or explore recurring humor patterns across different characters and episodes. The search function is shown in Figure 2.

![Figure 2: Search&Filtering_Interface](./img/mockup_of_interface_2.png)
<center>Figure 2: Search and Filtering Interface</center>

## Annotation and Filtering
In addition to the general search, the interface will allow users to access the humor annotations. Users can filter results by humor type (such as pun, sarcasm/irony, teasing/banter, self-deprecating humor, and other humor categories) and optionally limit results to annotated data only. Additional filters will allow users to browse the corpus by character, season, or episode. This makes it easier for users to explore how humor is distributed across different characters and parts of the series. The filter function is shown in Figure 2. 

## Context and Visualization
Because humor in dialogue often depends on conversational context, users can click on a result to view the surrounding lines of dialogue. This helps readers better understand why a particular utterance was annotated with a certain humor label. The interface may also include simple visualizations, such as bar charts or pie charts, to summarize patterns in the annotations (e.g., humor type distribution or humor frequency by character).
