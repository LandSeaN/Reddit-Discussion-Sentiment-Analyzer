# Reddit Discussion Sentiment Analyzer
App with a web interface for analyzing sentiment of a Reddit discussion. 
Sentiment analysis is done with NLTK.

## Usage
1. Run `python manage.py runserver` in the terminal in the project's root directory.
2. Click the server URL output in the terminal or paste it into a browser - a web interface will open.
3. Paste a link to a Reddit post and press "Analyze Discussion".
4. The post's sentiment statistics will be displayed on the page.
   - The post itself and the comments that are analyzed
   - Percentages of positive, negative and neutral comments; average sentiment
   - Most positive and most negative comments
5. To shut down the server - press Ctrl+C in the terminal.

## Limitations
- Can not understand sarcasm and nuance
- Can not read text in images