"""
Indic Parler-TTS — Description Exploration & Reporting Script
================================================================

WHAT THIS SCRIPT DOES (high level)
-----------------------------------
For each SENTENCE TYPE (question, command, statement, exclamation, narration,
dialogue, news), it:
  1. Generates audio using 3 different candidate style DESCRIPTIONS.
  2. Measures how each generated sample actually sounds (pitch, loudness,
     speaking speed, tonal brightness).
  3. Scores how DIFFERENT each candidate sounds compared to its siblings
     (the "distinctiveness score") and auto-flags the most/least distinct.
  4. Builds bar charts comparing all candidates, per sentence type.
  5. Writes ONE presentation-ready Markdown report (REPORT.md) containing:
        - a summary table for every sentence type
        - the embedded charts
        - an automatic "suggested best description" per sentence type
        - a blank section for YOU to confirm/correct after listening,
          which is what you actually present to your mentor.

WHY BOTH AUTOMATIC SCORING *AND* A LISTENING STEP?
----------------------------------------------------
The script can tell you HOW DIFFERENT two samples sound (pure acoustics —
pitch, loudness, speed, brightness). It cannot tell you which one sounds most
APPROPRIATE for a command vs. a question — that is a human judgment. So the
report gives you a strong, defensible starting point (backed by real
measurements) plus a clearly marked place to add your own listening
confirmation before you present.

OUTPUT FOLDER STRUCTURE (created automatically)
-------------------------------------------------
tts_exploration_output/
    audio/<sentence_type>/<candidate_label>.wav
    charts/<sentence_type>_comparison.png
    full_metrics.csv
    listening_worksheet.csv
    REPORT.md          <-- open this one, it's the presentation

REQUIREMENTS
------------
See requirements.txt (install with: pip install -r requirements.txt
then separately: pip install git+https://github.com/huggingface/parler-tts.git)

USAGE
-----
    python indic_parler_tts_exploration.py

Edit the CONFIG section below to change sentences / candidate descriptions.
"""

import csv
import warnings
from pathlib import Path

import numpy as np
import torch
import soundfile as sf
import librosa
import matplotlib
matplotlib.use("Agg")  # headless backend, no display needed
import matplotlib.pyplot as plt

from transformers import AutoTokenizer
from parler_tts import ParlerTTSForConditionalGeneration

warnings.filterwarnings("ignore")

# =============================================================================
# CONFIG — edit this section
# =============================================================================

MODEL_NAME = "ai4bharat/indic-parler-tts"
OUTPUT_DIR = Path("./tts_output")
DEVICE = "cuda:0" if torch.cuda.is_available() else "cpu"
SEED = 42

SENTENCE_TYPES = {
    "declarative": "The train arrives at platform four every morning.",
    "interrogative": "Did you already finish your homework?",
    "imperative": "Stop the car right now!",
    "exclamatory": "What a beautiful sunrise this is!",
}

# (short_label, full_description_text, is_expected_semantic_match_for_this_sentence_type)
# 6 candidates per sentence type, deliberately spanning MORE of the model's 12 trained
# emotion tags (Command, Anger, Narration, Conversation, Disgust, Fear, Happy, Neutral,
# Proper Noun, News, Sad, Surprise) — including a few intentionally MISMATCHED tags per
# type, so you can observe and report on the "exceptional" / poor-fit cases too, not just
# the obvious best fits.
DESCRIPTION_CANDIDATES = {
    "declarative": [
        ("neutral_clear", "A speaker delivers the speech in a neutral tone at a normal pace, "
                           "with a clear, close-sounding, high-quality recording and no background noise.", True),
        ("news_style", "A speaker reads in a News tone, at a measured pace, in a clear, "
                        "professional-quality recording with no background noise.", False),
        ("narration_style", "A speaker reads in a Narration tone, at a slow, measured pace, "
                             "in a warm, clear, high-quality recording.", False),
        ("conversation_casual", "A speaker delivers the line in a Conversation tone, casual and natural, "
                                 "at a normal pace, in a clear recording.", False),
        ("monotone_flat", "A speaker delivers the speech in a very monotone, flat, unexpressive tone "
                           "at a slow pace, in a clear recording.", False),
        ("sad_subdued", "A speaker delivers the line in a Sad, subdued tone, at a slow pace, "
                         "in a clear recording.", False),
    ],
    "interrogative": [
        ("neutral_clear", "A speaker asks the question in a neutral tone at a normal pace, "
                           "in a clear, high-quality recording.", False),
        ("curious_expressive", "A speaker asks the question with a curious, expressive, "
                                "slightly animated tone at a normal pace, in a clear recording.", True),
        ("conversation_style", "A speaker delivers the line in a Conversation tone, casual and natural, "
                                "at a normal pace, in a clear recording.", False),
        ("surprise_questioning", "A speaker asks the question in a Surprise tone, with a high pitch "
                                  "and expressive delivery, in a clear recording.", False),
        ("fear_uncertain", "A speaker asks the question in a Fear tone, hesitant and tense, "
                            "at a slow pace, in a clear recording.", False),
        ("news_style", "A speaker asks the question in a News tone, at a measured, formal pace, "
                        "in a clear, professional-quality recording.", False),
    ],
    "imperative": [
        ("command_urgent", "A speaker delivers the command in a Command tone, fast-paced and urgent, "
                            "in a clear, close-sounding recording.", True),
        ("anger_forceful", "A speaker delivers the line in an Anger tone, forceful and fast-paced, "
                            "in a clear recording.", False),
        ("neutral_calm", "A speaker delivers the line in a neutral, calm tone at a normal pace, "
                          "in a clear recording.", False),
        ("fear_tense", "A speaker delivers the line in a Fear tone, tense and fast-paced, "
                        "in a clear recording.", False),
        ("happy_encouraging", "A speaker delivers the line in a Happy, encouraging tone, "
                               "at a normal pace, in a clear recording.", False),
        ("slow_deliberate_low", "A speaker delivers the line in a neutral tone, very slowly and "
                                 "deliberately, with a low pitch, in a clear recording.", False),
    ],
    "exclamatory": [
        ("happy_excited", "A speaker delivers the line in a Happy, excited tone, fast-paced and "
                           "highly expressive, in a clear recording.", True),
        ("surprise_high_pitch", "A speaker delivers the line in a Surprise tone, with a high pitch "
                                 "and expressive delivery, in a clear recording.", False),
        ("neutral_flat", "A speaker delivers the line in a neutral, flat tone at a normal pace, "
                          "in a clear recording.", False),
        ("anger_exclaim", "A speaker delivers the line in an Anger tone, loud and fast-paced, "
                           "in a clear recording.", False),
        ("fear_startled", "A speaker delivers the line in a Fear tone, startled and fast-paced, "
                           "with a high pitch, in a clear recording.", False),
        ("disgust_reaction", "A speaker delivers the line in a Disgust tone, with an exaggerated, "
                              "expressive delivery, in a clear recording.", False),
    ],
}

# =============================================================================
# MODEL LOADING
# =============================================================================

def load_model():
    print(f"Loading {MODEL_NAME} onto {DEVICE} ...")
    model = ParlerTTSForConditionalGeneration.from_pretrained(MODEL_NAME).to(DEVICE)
    prompt_tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    description_tokenizer = AutoTokenizer.from_pretrained(model.config.text_encoder._name_or_path)
    model.eval()
    print("Model loaded.")
    return model, prompt_tokenizer, description_tokenizer


# =============================================================================
# AUDIO GENERATION
# =============================================================================

def generate_audio(model, prompt_tokenizer, description_tokenizer, transcript, description, out_path):
    torch.manual_seed(SEED)
    description_inputs = description_tokenizer(description, return_tensors="pt").to(DEVICE)
    prompt_inputs = prompt_tokenizer(transcript, return_tensors="pt").to(DEVICE)

    with torch.no_grad():
        generation = model.generate(
            input_ids=description_inputs.input_ids,
            attention_mask=description_inputs.attention_mask,
            prompt_input_ids=prompt_inputs.input_ids,
            prompt_attention_mask=prompt_inputs.attention_mask,
        )

    audio_arr = generation.cpu().numpy().squeeze()
    sampling_rate = model.config.sampling_rate
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(out_path), audio_arr, sampling_rate)
    return audio_arr, sampling_rate


# =============================================================================
# ACOUSTIC FEATURE EXTRACTION
# =============================================================================

def extract_features(audio_arr, sr, word_count):
    audio_arr = audio_arr.astype(np.float32)
    duration_sec = len(audio_arr) / sr

    try:
        f0, _, _ = librosa.pyin(
            audio_arr, fmin=librosa.note_to_hz("C2"), fmax=librosa.note_to_hz("C7"), sr=sr
        )
        f0_voiced = f0[~np.isnan(f0)]
        f0_mean = float(np.mean(f0_voiced)) if len(f0_voiced) > 0 else 0.0
        f0_std = float(np.std(f0_voiced)) if len(f0_voiced) > 0 else 0.0
    except Exception:
        f0_mean, f0_std = 0.0, 0.0

    rms = librosa.feature.rms(y=audio_arr)[0]
    rms_mean = float(np.mean(rms))

    spectral_centroid = librosa.feature.spectral_centroid(y=audio_arr, sr=sr)[0]
    centroid_mean = float(np.mean(spectral_centroid))

    words_per_sec = word_count / duration_sec if duration_sec > 0 else 0.0

    mfcc = librosa.feature.mfcc(y=audio_arr, sr=sr, n_mfcc=13)
    mfcc_mean = mfcc.mean(axis=1)

    return {
        "duration_sec": round(duration_sec, 3),
        "f0_mean_hz": round(f0_mean, 2),
        "f0_std_hz": round(f0_std, 2),
        "rms_mean": round(rms_mean, 5),
        "spectral_centroid_mean_hz": round(centroid_mean, 2),
        "words_per_sec": round(words_per_sec, 3),
        "mfcc_mean": mfcc_mean,
    }


def feature_vector(feat):
    scalar_part = np.array([
        feat["f0_mean_hz"], feat["f0_std_hz"],
        feat["rms_mean"] * 1000,
        feat["spectral_centroid_mean_hz"] / 10,
        feat["words_per_sec"] * 100,
    ])
    return np.concatenate([scalar_part, feat["mfcc_mean"]])


def normalize_columns(matrix):
    mean = matrix.mean(axis=0)
    std = matrix.std(axis=0)
    std[std == 0] = 1.0
    return (matrix - mean) / std


# =============================================================================
# CHARTS
# =============================================================================

def make_comparison_chart(sentence_type, group_records, distances, chart_path):
    labels = [r[0] for r in group_records]
    pitch = [r[2]["f0_mean_hz"] for r in group_records]
    energy = [r[2]["rms_mean"] * 1000 for r in group_records]
    rate = [r[2]["words_per_sec"] for r in group_records]
    distinct = list(distances)

    fig, axes = plt.subplots(1, 4, figsize=(16, 3.6))
    metrics = [
        ("Mean Pitch (Hz)", pitch, "#065A82"),
        ("Energy / Loudness (x1000)", energy, "#1C7293"),
        ("Speaking Rate (words/sec)", rate, "#3A7CA5"),
        ("Distinctiveness Score", distinct, "#21295C"),
    ]
    for ax, (title, values, color) in zip(axes, metrics):
        bars = ax.bar(labels, values, color=color)
        ax.set_title(title, fontsize=10)
        ax.tick_params(axis="x", rotation=30, labelsize=8)
        max_idx = int(np.argmax(values))
        bars[max_idx].set_color("#F4A300")

    fig.suptitle(f"Sentence type: {sentence_type}", fontsize=13, fontweight="bold")
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    chart_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(chart_path, dpi=130)
    plt.close(fig)


# =============================================================================
# MAIN PIPELINE
# =============================================================================

def main():
    model, prompt_tokenizer, description_tokenizer = load_model()

    all_rows = []
    worksheet_rows = []
    report_sections = []

    for sentence_type, transcript in SENTENCE_TYPES.items():
        print(f"\n=== Sentence type: {sentence_type} ===")
        print(f"Transcript: {transcript}")
        word_count = len(transcript.split())
        candidates = DESCRIPTION_CANDIDATES[sentence_type]
        group_records = []

        for label, description, is_expected_match in candidates:
            out_path = OUTPUT_DIR / "audio" / sentence_type / f"{label}.wav"
            print(f"  Generating: {label} -> {out_path}")
            audio_arr, sr = generate_audio(
                model, prompt_tokenizer, description_tokenizer, transcript, description, out_path
            )
            feat = extract_features(audio_arr, sr, word_count)
            group_records.append((label, description, feat, is_expected_match))

        vectors = normalize_columns(np.stack([feature_vector(r[2]) for r in group_records]))
        n = len(group_records)
        avg_distances = np.zeros(n)
        for i in range(n):
            dists = [np.linalg.norm(vectors[i] - vectors[j]) for j in range(n) if j != i]
            avg_distances[i] = np.mean(dists) if dists else 0.0

        most_distinct_idx = int(np.argmax(avg_distances))
        least_distinct_idx = int(np.argmin(avg_distances))
        expected_idx = next((i for i, r in enumerate(group_records) if r[3]), most_distinct_idx)

        chart_path = OUTPUT_DIR / "charts" / f"{sentence_type}_comparison.png"
        make_comparison_chart(sentence_type, group_records, avg_distances, chart_path)

        section_lines = [f"## {sentence_type.capitalize()}", "", f"**Transcript:** \"{transcript}\"", ""]
        section_lines.append("| Candidate | Description | Pitch (Hz) | Energy | Words/sec | Distinctiveness | Flag |")
        section_lines.append("|---|---|---|---|---|---|---|")

        for i, (label, description, feat, is_expected) in enumerate(group_records):
            flag = []
            if i == most_distinct_idx:
                flag.append("MOST DISTINCT")
            if i == least_distinct_idx:
                flag.append("least distinct")
            if i == expected_idx:
                flag.append("SUGGESTED BEST (algorithmic)")
            flag_str = ", ".join(flag) if flag else ""
            section_lines.append(
                f"| {label} | {description[:60]}... | {feat['f0_mean_hz']} | "
                f"{feat['rms_mean']*1000:.2f} | {feat['words_per_sec']} | "
                f"{avg_distances[i]:.3f} | {flag_str} |"
            )
            row = {
                "sentence_type": sentence_type,
                "transcript": transcript,
                "candidate_label": label,
                "description": description,
                "duration_sec": feat["duration_sec"],
                "f0_mean_hz": feat["f0_mean_hz"],
                "f0_std_hz": feat["f0_std_hz"],
                "rms_mean": feat["rms_mean"],
                "spectral_centroid_mean_hz": feat["spectral_centroid_mean_hz"],
                "words_per_sec": feat["words_per_sec"],
                "distinctiveness_score": round(float(avg_distances[i]), 4),
                "flag_most_distinct": (i == most_distinct_idx),
                "flag_least_distinct": (i == least_distinct_idx),
                "flag_suggested_best": (i == expected_idx),
                "audio_path": str(OUTPUT_DIR / "audio" / sentence_type / f"{label}.wav"),
            }
            all_rows.append(row)
            worksheet_rows.append({
                "sentence_type": sentence_type,
                "candidate_label": label,
                "audio_path": row["audio_path"],
                "distinctiveness_score": row["distinctiveness_score"],
                "algorithmic_suggestion": "BEST" if i == expected_idx else "",
                "your_rating_1to5": "",
                "best_for_this_type": "",
                "notes": "",
            })

        section_lines.append("")
        section_lines.append(f"![{sentence_type} comparison](charts/{sentence_type}_comparison.png)")
        section_lines.append("")
        section_lines.append(
            f"**Algorithmic suggestion for {sentence_type}:** `{group_records[expected_idx][0]}` "
            f"(distinctiveness={avg_distances[expected_idx]:.3f}). *Confirm by listening before presenting.*"
        )
        section_lines.append("")
        section_lines.append("**Your confirmed best (fill in after listening):** _____________________")
        section_lines.append("")
        report_sections.append("\n".join(section_lines))

        print(f"  Most distinct: {group_records[most_distinct_idx][0]} (score={avg_distances[most_distinct_idx]:.3f})")
        print(f"  Algorithmic suggestion: {group_records[expected_idx][0]}")

    # ---- Write CSVs ----
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    metrics_path = OUTPUT_DIR / "full_metrics.csv"
    with open(metrics_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(all_rows[0].keys()))
        writer.writeheader()
        writer.writerows(all_rows)

    worksheet_path = OUTPUT_DIR / "listening_worksheet.csv"
    with open(worksheet_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(worksheet_rows[0].keys()))
        writer.writeheader()
        writer.writerows(worksheet_rows)

    # ---- Write the presentation-ready report ----
    report_path = OUTPUT_DIR / "REPORT.md"
    header = (
        "# Indic Parler-TTS: Description Exploration Report\n\n"
        "**Task:** Explore possible style descriptions in Parler-TTS, analyze differences in synthesized "
        "audio per sentence type, and identify the best description for each sentence type.\n\n"
        "**Method:** For each sentence type, 3 candidate descriptions were used to generate audio. "
        "Acoustic features (pitch, loudness, speaking rate, tonal brightness) were extracted and compared. "
        "A distinctiveness score ranks how different each candidate sounds relative to its siblings. "
        "An algorithmic 'suggested best' is shown per sentence type, based on semantic match between the "
        "description's emotion tag and the sentence type — **this must be confirmed by ear before presenting.**\n\n"
        "---\n\n"
    )
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(header)
        f.write("\n\n---\n\n".join(report_sections))

    print(f"\nDone. Open this file to present: {report_path}")
    print(f"Full metrics: {metrics_path}")
    print(f"Listening worksheet: {worksheet_path}")


if __name__ == "__main__":
    main()