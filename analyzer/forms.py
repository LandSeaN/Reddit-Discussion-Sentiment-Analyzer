from django import forms


class RedditURLForm(forms.Form):
    reddit_url = forms.URLField(
        label="Reddit Post URL",
        widget=forms.URLInput(
            attrs={
                "placeholder": "https://www.reddit.com/r/example/comments/...",
                "class": "url-input",
            }
        ),
    )