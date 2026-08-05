# Indic Parler-TTS: Description-to-Audio Matching Study

**Run:** 20260805_131124

**Goal:** For each sentence type, check whether the audio Parler-TTS generates actually matches its style description, and whether that match holds up consistently across different sentence content (not just one example sentence).

**Scope:** 4 sentence types x 5 sentences each x 6 candidate descriptions = 120 generations. No automatic sentence-type or emotion detection in this run — sentence types and candidate descriptions are manually specified.

---

## Declarative

### baseline

**Sentence:** "The train arrives at platform four every morning."

| Candidate | Pitch (Hz) | Energy | Words/sec | Distinctiveness | Flag |
|---|---|---|---|---|---|
| neutral_clear | 207.57 | 48.34 | 2.515 | 7.981 | SUGGESTED BEST |
| news_style | 100.86 | 64.37 | 2.515 | 6.181 |  |
| narration_style | 111.91 | 47.62 | 2.12 | 7.118 |  |
| conversation_casual | 112.45 | 50.85 | 2.692 | 5.855 |  |
| monotone_flat | 107.53 | 57.73 | 2.571 | 5.878 |  |
| sad_subdued | 112.21 | 53.38 | 2.778 | 5.456 |  |

![baseline](charts/declarative/baseline_comparison.png)

### negation

**Sentence:** "She has not finished the report yet."

| Candidate | Pitch (Hz) | Energy | Words/sec | Distinctiveness | Flag |
|---|---|---|---|---|---|
| neutral_clear | 165.82 | 48.19 | 3.35 | 6.649 | SUGGESTED BEST |
| news_style | 116.65 | 43.73 | 3.35 | 6.049 |  |
| narration_style | 169.93 | 35.58 | 2.704 | 7.731 | MOST DISTINCT |
| conversation_casual | 150.82 | 48.36 | 2.704 | 6.357 |  |
| monotone_flat | 109.82 | 57.53 | 3.505 | 6.045 |  |
| sad_subdued | 108.88 | 47.60 | 3.505 | 5.680 |  |

![negation](charts/declarative/negation_comparison.png)

### embedded_clause

**Sentence:** "Ravi, who lives next door, works at the hospital."

| Candidate | Pitch (Hz) | Energy | Words/sec | Distinctiveness | Flag |
|---|---|---|---|---|---|
| neutral_clear | 193.87 | 52.52 | 3.101 | 7.643 | SUGGESTED BEST |
| news_style | 148.47 | 45.14 | 3.101 | 6.196 |  |
| narration_style | 137.79 | 43.39 | 2.438 | 6.897 |  |
| conversation_casual | 118.38 | 37.60 | 2.655 | 5.874 |  |
| monotone_flat | 106.7 | 45.41 | 2.72 | 5.515 |  |
| sad_subdued | 110.25 | 48.49 | 2.73 | 6.686 |  |

![embedded_clause](charts/declarative/embedded_clause_comparison.png)

### very_short

**Sentence:** "It is raining."

| Candidate | Pitch (Hz) | Energy | Words/sec | Distinctiveness | Flag |
|---|---|---|---|---|---|
| neutral_clear | 160.44 | 48.14 | 2.558 | 6.462 | SUGGESTED BEST |
| news_style | 99.8 | 38.48 | 2.371 | 6.467 |  |
| narration_style | 120.87 | 55.71 | 1.782 | 5.681 |  |
| conversation_casual | 142.14 | 68.18 | 2.371 | 6.065 |  |
| monotone_flat | 122.09 | 13.83 | 1.585 | 7.390 | MOST DISTINCT |
| sad_subdued | 121.75 | 52.46 | 2.153 | 6.831 |  |

![very_short](charts/declarative/very_short_comparison.png)

### long_multiclause

**Sentence:** "The committee will announce the results by the end of next week, pending final review."

| Candidate | Pitch (Hz) | Energy | Words/sec | Distinctiveness | Flag |
|---|---|---|---|---|---|
| neutral_clear | 152.46 | 52.44 | 2.884 | 7.370 | SUGGESTED BEST |
| news_style | 108.19 | 52.38 | 3.33 | 6.741 |  |
| narration_style | 135.89 | 55.31 | 3.745 | 6.577 |  |
| conversation_casual | 129.36 | 57.96 | 3.19 | 5.512 |  |
| monotone_flat | 120.4 | 62.06 | 3.263 | 5.893 |  |
| sad_subdued | 120.63 | 58.36 | 3.347 | 6.708 |  |

![long_multiclause](charts/declarative/long_multiclause_comparison.png)

### Cross-sentence consistency for 'declarative'

| Candidate | Pitch CV% | Energy CV% | Rate CV% |
|---|---|---|---|
| neutral_clear | 12.0 | 4.2 | 11.0 |
| news_style | 15.6 | 18.3 | 14.1 |
| narration_style | 14.6 | 16.0 | 26.2 |
| conversation_casual | 10.9 | 19.3 | 9.7 |
| monotone_flat | 5.8 | 37.3 | 24.4 |
| sad_subdued | 4.7 | 7.4 | 16.6 |

![declarative consistency](charts/declarative_consistency.png)


*Lower CV% = the description produces a more consistent acoustic result regardless of sentence content = more trustworthy. Higher CV% = the description's effect swings depending on what the sentence says.*

---

## Interrogative

### baseline_yesno

**Sentence:** "Did you already finish your homework?"

| Candidate | Pitch (Hz) | Energy | Words/sec | Distinctiveness | Flag |
|---|---|---|---|---|---|
| neutral_clear | 120.13 | 53.67 | 3.005 | 5.614 |  |
| curious_expressive | 135.25 | 47.96 | 3.745 | 6.512 | SUGGESTED BEST |
| conversation_style | 136.15 | 43.50 | 2.734 | 7.058 | MOST DISTINCT |
| surprise_questioning | 238.32 | 42.52 | 3.171 | 6.914 |  |
| fear_uncertain | 127.98 | 70.01 | 2.734 | 6.933 |  |
| news_style | 126.38 | 56.91 | 3.334 | 5.850 |  |

![baseline_yesno](charts/interrogative/baseline_yesno_comparison.png)

### wh_question

**Sentence:** "What time does the meeting start tomorrow?"

| Candidate | Pitch (Hz) | Energy | Words/sec | Distinctiveness | Flag |
|---|---|---|---|---|---|
| neutral_clear | 151.34 | 78.16 | 2.913 | 5.739 |  |
| curious_expressive | 137.01 | 46.99 | 2.692 | 5.668 | SUGGESTED BEST |
| conversation_style | 100.55 | 46.07 | 2.704 | 5.839 |  |
| surprise_questioning | 316.01 | 67.79 | 3.505 | 8.669 | MOST DISTINCT |
| fear_uncertain | 105.57 | 57.89 | 3.35 | 5.622 |  |
| news_style | 126.63 | 41.93 | 3.505 | 6.320 |  |

![wh_question](charts/interrogative/wh_question_comparison.png)

### tag_question

**Sentence:** "You're coming to the party, aren't you?"

| Candidate | Pitch (Hz) | Energy | Words/sec | Distinctiveness | Flag |
|---|---|---|---|---|---|
| neutral_clear | 120.25 | 40.88 | 3.313 | 4.910 |  |
| curious_expressive | 122.11 | 40.52 | 3.331 | 5.992 | SUGGESTED BEST |
| conversation_style | 127.32 | 62.59 | 3.173 | 6.802 |  |
| surprise_questioning | 342.43 | 41.25 | 3.331 | 8.585 | MOST DISTINCT |
| fear_uncertain | 95.53 | 39.61 | 2.599 | 5.935 |  |
| news_style | 117.71 | 35.26 | 3.699 | 5.538 |  |

![tag_question](charts/interrogative/tag_question_comparison.png)

### very_short

**Sentence:** "Why?"

| Candidate | Pitch (Hz) | Energy | Words/sec | Distinctiveness | Flag |
|---|---|---|---|---|---|
| neutral_clear | 127.9 | 55.97 | 0.87 | 6.888 |  |
| curious_expressive | 246.36 | 19.95 | 0.762 | 7.249 | SUGGESTED BEST |
| conversation_style | 104.7 | 35.97 | 0.957 | 5.998 |  |
| surprise_questioning | 159.26 | 34.49 | 0.743 | 5.573 |  |
| fear_uncertain | 99.66 | 16.03 | 0.663 | 6.674 |  |
| news_style | 150.23 | 48.66 | 1.196 | 6.473 |  |

![very_short](charts/interrogative/very_short_comparison.png)

### polite_request

**Sentence:** "Could you please pass me the salt?"

| Candidate | Pitch (Hz) | Energy | Words/sec | Distinctiveness | Flag |
|---|---|---|---|---|---|
| neutral_clear | 105.62 | 46.61 | 3.505 | 5.585 |  |
| curious_expressive | 116.44 | 48.28 | 3.19 | 4.821 | SUGGESTED BEST |
| conversation_style | 134.02 | 32.06 | 3.505 | 5.643 |  |
| surprise_questioning | 344.47 | 67.49 | 3.045 | 9.183 | MOST DISTINCT |
| fear_uncertain | 107.11 | 41.09 | 4.13 | 5.741 |  |
| news_style | 107.42 | 68.19 | 4.369 | 6.127 |  |

![polite_request](charts/interrogative/polite_request_comparison.png)

### Cross-sentence consistency for 'interrogative'

| Candidate | Pitch CV% | Energy CV% | Rate CV% |
|---|---|---|---|
| neutral_clear | 12.0 | 23.1 | 34.9 |
| curious_expressive | 31.8 | 26.4 | 38.1 |
| conversation_style | 12.4 | 24.0 | 33.7 |
| surprise_questioning | 25.6 | 27.8 | 37.0 |
| fear_uncertain | 10.5 | 40.7 | 42.7 |
| news_style | 11.3 | 22.9 | 33.3 |

![interrogative consistency](charts/interrogative_consistency.png)


*Lower CV% = the description produces a more consistent acoustic result regardless of sentence content = more trustworthy. Higher CV% = the description's effect swings depending on what the sentence says.*

---

## Imperative

### baseline_urgent

**Sentence:** "Stop the car right now!"

| Candidate | Pitch (Hz) | Energy | Words/sec | Distinctiveness | Flag |
|---|---|---|---|---|---|
| command_urgent | 115.88 | 32.25 | 3.915 | 6.552 | SUGGESTED BEST |
| anger_forceful | 132.21 | 11.56 | 3.559 | 7.897 | MOST DISTINCT |
| neutral_calm | 102.14 | 38.08 | 3.121 | 6.030 |  |
| fear_tense | 108.84 | 47.93 | 3.365 | 5.347 |  |
| happy_encouraging | 136.54 | 69.26 | 2.642 | 6.750 |  |
| slow_deliberate_low | 79.64 | 41.32 | 2.95 | 5.998 |  |

![baseline_urgent](charts/imperative/baseline_urgent_comparison.png)

### polite_no_exclaim

**Sentence:** "Please close the door quietly."

| Candidate | Pitch (Hz) | Energy | Words/sec | Distinctiveness | Flag |
|---|---|---|---|---|---|
| command_urgent | 141.71 | 55.48 | 3.365 | 6.322 | SUGGESTED BEST |
| anger_forceful | 114.7 | 40.13 | 3.391 | 5.386 |  |
| neutral_calm | 130.7 | 50.30 | 3.121 | 5.766 |  |
| fear_tense | 127.19 | 46.35 | 3.88 | 7.041 |  |
| happy_encouraging | 91.32 | 23.36 | 2.642 | 7.346 | MOST DISTINCT |
| slow_deliberate_low | 94.6 | 47.83 | 2.642 | 6.759 |  |

![polite_no_exclaim](charts/imperative/polite_no_exclaim_comparison.png)

### negative_imperative

**Sentence:** "Don't touch that wire."

| Candidate | Pitch (Hz) | Energy | Words/sec | Distinctiveness | Flag |
|---|---|---|---|---|---|
| command_urgent | 163.54 | 47.23 | 2.692 | 6.334 | SUGGESTED BEST |
| anger_forceful | 112.61 | 37.09 | 2.713 | 6.002 |  |
| neutral_calm | 130.2 | 39.77 | 2.713 | 6.682 |  |
| fear_tense | 104.19 | 21.09 | 2.497 | 6.523 |  |
| happy_encouraging | 100.52 | 28.36 | 2.65 | 5.881 |  |
| slow_deliberate_low | 86.47 | 13.44 | 2.713 | 7.255 | MOST DISTINCT |

![negative_imperative](charts/imperative/negative_imperative_comparison.png)

### long_multistep

**Sentence:** "Turn left at the next signal, then continue straight for two kilometers."

| Candidate | Pitch (Hz) | Energy | Words/sec | Distinctiveness | Flag |
|---|---|---|---|---|---|
| command_urgent | 110.87 | 51.67 | 3.759 | 5.930 | SUGGESTED BEST |
| anger_forceful | 126.86 | 57.70 | 3.627 | 5.857 |  |
| neutral_calm | 109.77 | 59.53 | 2.928 | 6.167 |  |
| fear_tense | 113.3 | 49.90 | 3.434 | 6.390 |  |
| happy_encouraging | 131.76 | 48.26 | 2.928 | 6.839 |  |
| slow_deliberate_low | 79.06 | 46.98 | 3.25 | 7.698 | MOST DISTINCT |

![long_multistep](charts/imperative/long_multistep_comparison.png)

### very_short

**Sentence:** "Sit."

| Candidate | Pitch (Hz) | Energy | Words/sec | Distinctiveness | Flag |
|---|---|---|---|---|---|
| command_urgent | 212.1 | 8.99 | 1.196 | 5.112 | SUGGESTED BEST |
| anger_forceful | 162.63 | 10.64 | 0.926 | 6.283 |  |
| neutral_calm | 1572.96 | 7.08 | 1.196 | 6.972 |  |
| fear_tense | 65.47 | 7.01 | 0.624 | 6.374 |  |
| happy_encouraging | 109.23 | 19.98 | 1.196 | 6.721 |  |
| slow_deliberate_low | 65.41 | 12.35 | 1.196 | 7.197 | MOST DISTINCT |

![very_short](charts/imperative/very_short_comparison.png)

### Cross-sentence consistency for 'imperative'

| Candidate | Pitch CV% | Energy CV% | Rate CV% |
|---|---|---|---|
| command_urgent | 24.8 | 43.5 | 33.1 |
| anger_forceful | 13.8 | 57.4 | 35.6 |
| neutral_calm | 142.2 | 45.5 | 27.7 |
| fear_tense | 19.9 | 50.2 | 42.0 |
| happy_encouraging | 15.4 | 48.9 | 25.6 |
| slow_deliberate_low | 11.9 | 49.6 | 27.8 |

![imperative consistency](charts/imperative_consistency.png)


*Lower CV% = the description produces a more consistent acoustic result regardless of sentence content = more trustworthy. Higher CV% = the description's effect swings depending on what the sentence says.*

---

## Exclamatory

### baseline_wh

**Sentence:** "What a beautiful sunrise this is!"

| Candidate | Pitch (Hz) | Energy | Words/sec | Distinctiveness | Flag |
|---|---|---|---|---|---|
| happy_excited | 131.04 | 33.34 | 3.54 | 6.020 | SUGGESTED BEST |
| surprise_high_pitch | 345.95 | 64.64 | 3.171 | 7.868 | MOST DISTINCT |
| neutral_flat | 117.47 | 55.33 | 2.855 | 5.768 |  |
| anger_exclaim | 126.14 | 50.33 | 3.334 | 5.884 |  |
| fear_startled | 194.12 | 68.10 | 3.745 | 6.790 |  |
| disgust_reaction | 150.17 | 53.90 | 3.171 | 6.228 |  |

![baseline_wh](charts/exclamatory/baseline_wh_comparison.png)

### very_short

**Sentence:** "Wow!"

| Candidate | Pitch (Hz) | Energy | Words/sec | Distinctiveness | Flag |
|---|---|---|---|---|---|
| happy_excited | 292.65 | 78.61 | 1.196 | 5.879 | SUGGESTED BEST |
| surprise_high_pitch | 308.96 | 163.57 | 1.196 | 7.775 | MOST DISTINCT |
| neutral_flat | 96.42 | 61.85 | 0.783 | 5.815 |  |
| anger_exclaim | 107.96 | 17.45 | 0.87 | 6.423 |  |
| fear_startled | 494.4 | 22.61 | 1.325 | 6.800 |  |
| disgust_reaction | 213.06 | 63.61 | 0.853 | 6.077 |  |

![very_short](charts/exclamatory/very_short_comparison.png)

### declarative_structure

**Sentence:** "I can't believe we actually won the match!"

| Candidate | Pitch (Hz) | Energy | Words/sec | Distinctiveness | Flag |
|---|---|---|---|---|---|
| happy_excited | 187.56 | 39.94 | 3.48 | 5.918 | SUGGESTED BEST |
| surprise_high_pitch | 213.0 | 49.31 | 3.646 | 5.942 |  |
| neutral_flat | 104.53 | 43.12 | 3.205 | 7.078 | MOST DISTINCT |
| anger_exclaim | 139.26 | 55.30 | 3.646 | 6.381 |  |
| fear_startled | 229.21 | 62.91 | 3.828 | 6.787 |  |
| disgust_reaction | 181.23 | 68.31 | 3.646 | 6.909 |  |

![declarative_structure](charts/exclamatory/declarative_structure_comparison.png)

### wh_long

**Sentence:** "How incredibly kind of you to remember my birthday!"

| Candidate | Pitch (Hz) | Energy | Words/sec | Distinctiveness | Flag |
|---|---|---|---|---|---|
| happy_excited | 124.47 | 60.90 | 3.857 | 6.587 | SUGGESTED BEST |
| surprise_high_pitch | 279.94 | 91.59 | 3.341 | 7.226 | MOST DISTINCT |
| neutral_flat | 117.17 | 59.26 | 2.73 | 5.699 |  |
| anger_exclaim | 112.95 | 60.57 | 3.461 | 6.025 |  |
| fear_startled | 244.57 | 60.19 | 3.606 | 6.180 |  |
| disgust_reaction | 180.61 | 38.39 | 2.903 | 6.843 |  |

![wh_long](charts/exclamatory/wh_long_comparison.png)

### imperative_blend

**Sentence:** "Get out of the way, there's a car coming!"

| Candidate | Pitch (Hz) | Energy | Words/sec | Distinctiveness | Flag |
|---|---|---|---|---|---|
| happy_excited | 161.78 | 42.85 | 5.001 | 6.675 | SUGGESTED BEST |
| surprise_high_pitch | 283.82 | 60.42 | 4.507 | 6.798 |  |
| neutral_flat | 106.46 | 45.45 | 3.915 | 7.459 | MOST DISTINCT |
| anger_exclaim | 115.95 | 45.35 | 4.507 | 6.238 |  |
| fear_startled | 214.96 | 62.27 | 4.507 | 5.776 |  |
| disgust_reaction | 201.4 | 52.92 | 4.259 | 5.615 |  |

![imperative_blend](charts/exclamatory/imperative_blend_comparison.png)

### Cross-sentence consistency for 'exclamatory'

| Candidate | Pitch CV% | Energy CV% | Rate CV% |
|---|---|---|---|
| happy_excited | 33.9 | 32.3 | 36.2 |
| surprise_high_pitch | 15.2 | 48.0 | 34.4 |
| neutral_flat | 7.4 | 14.1 | 38.6 |
| anger_exclaim | 9.2 | 32.9 | 38.5 |
| fear_startled | 40.2 | 29.9 | 31.9 |
| disgust_reaction | 11.6 | 18.6 | 38.9 |

![exclamatory consistency](charts/exclamatory_consistency.png)


*Lower CV% = the description produces a more consistent acoustic result regardless of sentence content = more trustworthy. Higher CV% = the description's effect swings depending on what the sentence says.*

---
