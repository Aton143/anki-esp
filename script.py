import json
import os
import os.path
import urllib.request
import webbrowser

from dotenv import load_dotenv

import googleapiclient.discovery as discovery
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# If modifying these scopes, delete the file token.json.
SCOPES = ["https://www.googleapis.com/auth/documents.readonly"]

DISCOVERY_DOC = 'https://docs.googleapis.com/$discovery/rest?version=v1'
# The ID of a sample document.

def main():
  """Shows basic usage of the Docs API.
  Prints the title of a sample document.
  """

  load_dotenv()
  DOCUMENT_ID = os.getenv("DOCUMENT_ID")

  creds = None
  # The file token.json stores the user's access and refresh tokens, and is
  # created automatically when the authorization flow completes for the first
  # time.
  if os.path.exists("token.json"):
    creds = Credentials.from_authorized_user_file("token.json", SCOPES)
  # If there are no (valid) credentials available, let the user log in.
  if not creds or not creds.valid:
    if creds and creds.expired and creds.refresh_token:
      creds.refresh(Request())
    else:
      flow = InstalledAppFlow.from_client_secrets_file(
          "credentials.json", SCOPES
      )
      creds = flow.run_local_server(port=0)
    # Save the credentials for the next run
    with open("token.json", "w") as token:
      token.write(creds.to_json())

  try:
    service = build("docs", "v1", credentials=creds)

    # Retrieve the documents contents from the Docs service.
    document = service.documents().get(documentId=DOCUMENT_ID).execute()

    lines = []
    for e in document.get('body').get('content'):
      p = e.get('paragraph')
      if p:
        for text_element in p.get('elements'):
          lines.append(text_element.get('textRun').get('content').replace('\n', ''))

    i = 0
    while i < len(lines):
      sentence = lines[i]
      if sentence:
        word = lines[i + 1]
        webbrowser.open_new_tab(f"https://dle.rae.es/{word}")
        print(sentence)
        definition = input(f"Definition for {word}:\n")

        request = {
          'action': 'addNote',
          'version': 6,
          'params': {
            "note": {
              "deckName": "Español",
              "modelName": "Refold Sentence Miner: Sentence",
              "fields": {
                  "Word": word,
                  "Definitions 1": definition,
                  "Definitions 2": "def",
                  "Example Sentence": sentence,
                  "Definitions 1": "",
                  "Sentence Translation": "",
                  "word_audio": "",
                  "sentence_audio": "",
                  "image": ""
              },
              "options": {
                  "allowDuplicate": False,
                  "duplicateScope": "deck",
                  "duplicateScopeOptions": {
                      "deckName": "Default",
                      "checkChildren": False,
                      "checkAllModels": False
                  }
              },
              "tags": [
                  "anki-esp"
              ],
            }
          }
        }
        
        request_json = json.dumps(request).encode('utf-8')
        response = json.load(urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:8765', request_json)))

        i += 2
      else:
        break
  except HttpError as err:
    print(err)


if __name__ == "__main__":
  main()
