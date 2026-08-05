# Indic Parler-TTS: Description Exploration Report

**Task:** Explore possible style descriptions in Parler-TTS, analyze differences in synthesized audio per sentence type, and identify the best description for each sentence type.

**Method:** For each sentence type, 3 candidate descriptions were used to generate audio. Acoustic features (pitch, loudness, speaking rate, tonal brightness) were extracted and compared. A distinctiveness score ranks how different each candidate sounds relative to its siblings. An algorithmic 'suggested best' is shown per sentence type, based on semantic match between the description's emotion tag and the sentence type — **this must be confirmed by ear before presenting.**

---

## Declarative

**Transcript:** "The train arrives at platform four every morning."

| Candidate | Description | Pitch (Hz) | Energy | Words/sec | Distinctiveness | Flag |
|---|---|---|---|---|---|---|
| neutral_clear | A speaker delivers the speech in a neutral tone at a normal ... | 207.57 | 48.34 | 2.515 | 7.981 | MOST DISTINCT, SUGGESTED BEST (algorithmic) |
| news_style | A speaker reads in a News tone, at a measured pace, in a cle... | 100.86 | 64.37 | 2.515 | 6.181 |  |
| narration_style | A speaker reads in a Narration tone, at a slow, measured pac... | 111.91 | 47.62 | 2.12 | 7.118 |  |
| conversation_casual | A speaker delivers the line in a Conversation tone, casual a... | 112.45 | 50.85 | 2.692 | 5.855 |  |
| monotone_flat | A speaker delivers the speech in a very monotone, flat, unex... | 107.53 | 57.73 | 2.571 | 5.878 |  |
| sad_subdued | A speaker delivers the line in a Sad, subdued tone, at a slo... | 112.21 | 53.38 | 2.778 | 5.456 | least distinct |

![declarative comparison](charts/declarative_comparison.png)

**Algorithmic suggestion for declarative:** `neutral_clear` (distinctiveness=7.981). *Confirm by listening before presenting.*

**Your confirmed best (fill in after listening):** _____________________


---

## Interrogative

**Transcript:** "Did you already finish your homework?"

| Candidate | Description | Pitch (Hz) | Energy | Words/sec | Distinctiveness | Flag |
|---|---|---|---|---|---|---|
| neutral_clear | A speaker asks the question in a neutral tone at a normal pa... | 120.13 | 53.67 | 3.005 | 5.614 | least distinct |
| curious_expressive | A speaker asks the question with a curious, expressive, slig... | 135.25 | 47.96 | 3.745 | 6.512 | SUGGESTED BEST (algorithmic) |
| conversation_style | A speaker delivers the line in a Conversation tone, casual a... | 136.15 | 43.50 | 2.734 | 7.058 | MOST DISTINCT |
| surprise_questioning | A speaker asks the question in a Surprise tone, with a high ... | 238.32 | 42.52 | 3.171 | 6.914 |  |
| fear_uncertain | A speaker asks the question in a Fear tone, hesitant and ten... | 127.98 | 70.01 | 2.734 | 6.933 |  |
| news_style | A speaker asks the question in a News tone, at a measured, f... | 126.38 | 56.91 | 3.334 | 5.850 |  |

![interrogative comparison](charts/interrogative_comparison.png)

**Algorithmic suggestion for interrogative:** `curious_expressive` (distinctiveness=6.512). *Confirm by listening before presenting.*

**Your confirmed best (fill in after listening):** _____________________


---

## Imperative

**Transcript:** "Stop the car right now!"

| Candidate | Description | Pitch (Hz) | Energy | Words/sec | Distinctiveness | Flag |
|---|---|---|---|---|---|---|
| command_urgent | A speaker delivers the command in a Command tone, fast-paced... | 115.88 | 32.25 | 3.915 | 6.552 | SUGGESTED BEST (algorithmic) |
| anger_forceful | A speaker delivers the line in an Anger tone, forceful and f... | 132.21 | 11.56 | 3.559 | 7.897 | MOST DISTINCT |
| neutral_calm | A speaker delivers the line in a neutral, calm tone at a nor... | 102.14 | 38.08 | 3.121 | 6.030 |  |
| fear_tense | A speaker delivers the line in a Fear tone, tense and fast-p... | 108.84 | 47.93 | 3.365 | 5.347 | least distinct |
| happy_encouraging | A speaker delivers the line in a Happy, encouraging tone, at... | 136.54 | 69.26 | 2.642 | 6.750 |  |
| slow_deliberate_low | A speaker delivers the line in a neutral tone, very slowly a... | 79.64 | 41.32 | 2.95 | 5.998 |  |

![imperative comparison](charts/imperative_comparison.png)

**Algorithmic suggestion for imperative:** `command_urgent` (distinctiveness=6.552). *Confirm by listening before presenting.*

**Your confirmed best (fill in after listening):** _____________________


---

## Exclamatory

**Transcript:** "What a beautiful sunrise this is!"

| Candidate | Description | Pitch (Hz) | Energy | Words/sec | Distinctiveness | Flag |
|---|---|---|---|---|---|---|
| happy_excited | A speaker delivers the line in a Happy, excited tone, fast-p... | 131.04 | 33.34 | 3.54 | 6.020 | SUGGESTED BEST (algorithmic) |
| surprise_high_pitch | A speaker delivers the line in a Surprise tone, with a high ... | 345.95 | 64.64 | 3.171 | 7.868 | MOST DISTINCT |
| neutral_flat | A speaker delivers the line in a neutral, flat tone at a nor... | 117.47 | 55.33 | 2.855 | 5.768 | least distinct |
| anger_exclaim | A speaker delivers the line in an Anger tone, loud and fast-... | 126.14 | 50.33 | 3.334 | 5.884 |  |
| fear_startled | A speaker delivers the line in a Fear tone, startled and fas... | 194.12 | 68.10 | 3.745 | 6.790 |  |
| disgust_reaction | A speaker delivers the line in a Disgust tone, with an exagg... | 150.17 | 53.90 | 3.171 | 6.228 |  |

![exclamatory comparison](charts/exclamatory_comparison.png)

**Algorithmic suggestion for exclamatory:** `happy_excited` (distinctiveness=6.020). *Confirm by listening before presenting.*

**Your confirmed best (fill in after listening):** _____________________
