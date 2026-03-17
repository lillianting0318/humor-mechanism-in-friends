# Frontend Readme

## Feature Overview A

The Friends Corpus Explorer provides an interactive interface to search, browse, and analyze humor annotations from the Friends TV series. Key features include:

- **Keyword Global Search**: Query the corpus by keywords with optional speaker and season filters.
- **Humor Annotation Filter**: View utterances tagged with humor categories: sarcasm/irony, teasing/banter, self-deprecating, pun, other, none.
- **Speaker Filter**: Browse dialogue by character to focus on specific speakers' humor patterns.
- **Contextual View**: See surrounding dialogue for any utterance to understand humor in conversation context.

There are two connected pages in the Corpus Explorer:
- **Central Perk Homepage**: Welcome page with navigation to keyword search. 
- **Search Results Page**: Paginated, filterable results with direct access to annotation and context details.


## Frontend Structure A
The frontend is built with vanilla HTML, CSS, and JavaScript. The structure is straightforward and easily deployable:

```
frontend/
├── homepage.html              # Central Perk landing page
├── search.html                 	# Search interface and results display
├── homepage.js                  # Homepage logic
├── search.js                   	# Search page logic
├── style.css                   	# Unified styles for both pages
└── img/                        	# Folder housing character images
```

Key Files:
- **homepage.html/js**: Renders the Central Perk scene with character selection buttons and global search dropdown. Uses CSS animations for ambient lighting, steam effects, and couch styling.
- **search.html/js**: Displays search results in dialogue cards with speaker avatars, humor tags, season/episode metadata, and contextual dialogue on hover. Filters by speaker, season, and annotation tag.
- **style.css**: Defines character color variables, card layouts, tag styling, pagination buttons, and responsive design for the two-page navigation.


## Requirements
A web browser (e.g., Safari, Chrome, Firefox)
Backend API server running (FastAPI)
Python
## Running the frontend
1. Start the backend server.
Make sure the FastAPI backend is running.
Example:
uvicorn main:app --reload
The API should be available at:
http://localhost:8000
2. Run the frontend.
Navigate to the frontend folder and start a simple local server:
python -m http.server 3000
3. Open the interface.
Open your browser and go to:
http://localhost:3000

## API Endpoints
The frontend communicates with the FastAPI backend through the following API endpoints.
### `/api/search`
Performs keyword search across the Friends dialogue corpus.
Supports optional filters such as:
- speaker
- season
Returns dialogue lines that match the query.
---
### `/api/annotations`
Retrieves annotated dialogue examples.
Supports filtering by humor tags 
---
### `/api/speakers`
Returns the list of available characters in the dataset.
Used to populate the speaker filter in the interface.
---
### `/api/context/{index}`
Returns the surrounding dialogue context for a specific utterance.
This allows users to view the conversation around a line to better interpret the humor.

## Example Query A

**User Goal:** Find all sarcastic remarks by Chandler in Season 3.

**Steps:**
1. From the homepage, click the "Chandler" character card (or go directly to the search page and click the "Chandler" tab at the top).
<img src="img/exampleusage1.png" width="600">

2. Type a keyword (optional) or leave blank to browse all Chandler dialogue.
<img src="img/exampleusage2.png" width="600">
3. Use the "Season" dropdown to select "Season 3".
<img src="img/exampleusage3.png" width="600">
4. Use the "Annotation" dropdown to select "Sarcasm / Irony".
<img src="img/exampleusage4.png" width="600">
5. Results update automatically.

**Results:** The interface displays all utterances matching your filters in paginated cards:
```
Chandler (Central Perk)
S03E02

"Oh, I'm sorry, did I get in the way of your past?"

[Sarcasm / Irony tag]
```

Hover over any card to see the surrounding dialogue context (previous and next lines) loaded from the backend.


