"""
Indic Parler-TTS — Description-to-Audio Matching Study
=========================================================

SCOPE OF THIS VERSION (deliberately narrow, per current goal)
----------------------------------------------------------------
No automatic sentence-type or emotion detection here. This script answers
ONE question: "Does the audio Parler-TTS generates actually match what the
description said, and does it do so CONSISTENTLY regardless of what the
sentence's actual content is?"

For each of 4 sentence types (declarative, interrogative, imperative,
exclamatory), it uses:
    - 5 different example sentences per type (including short/edge cases)
    - 6 candidate style descriptions per type (unchanged from before)
  => 5 x 6 = 30 generations per type, 120 total.

For every (sentence, description) pair it:
    1. Generates audio.
    2. Extracts acoustic features (pitch, loudness, speaking rate, brightness).
    3. Computes a distinctiveness score among the 6 candidates FOR THAT SENTENCE
       (same as before — how different do the 6 descriptions sound from each
       other on this specific sentence).
    4. NEW — computes a CONSISTENCY score per description ACROSS the 5
       sentences of its type (does "Command tone, urgent" sound like the same
       kind of urgent every time, or does it swing wildly depending on what
       the sentence says?). Low variability = the description reliably
       produces its intended effect. High variability = the description's
       effect is sentence-dependent / less trustworthy.

OUTPUT (new timestamped folder every run, nothing gets overwritten)
------------------------------------------------------------------------
tts_runs/run_YYYYMMDD_HHMMSS/
    audio/<sentence_type>/<sentence_id>/<candidate_label>.wav
    charts/<sentence_type>/<sentence_id>_comparison.png   (per-sentence, 6-candidate comparison)
    charts/<sentence_type>_consistency.png                (per-type, cross-sentence consistency)
    full_metrics.csv          <- every number, every sample
    consistency_summary.csv   <- one row per (type, candidate): how stable it is
    listening_worksheet.csv   <- your manual confirmation sheet
    REPORT.md                 <- open this to present

REQUIREMENTS
------------
pip install -r requirements.txt
pip install git+https://github.com/huggingface/parler-tts.git

USAGE
-----
python indic_parler_tts_exploration.py
"""

import csv
import datetime
import warnings
from pathlib import Path

import numpy as np
import torch
import soundfile as sf
import librosa
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from transformers import AutoTokenizer
from parler_tts import ParlerTTSForConditionalGeneration

warnings.filterwarnings("ignore")

# =============================================================================
# CONFIG
# =============================================================================

MODEL_NAME = "ai4bharat/indic-parler-tts"
DEVICE = "cuda:0" if torch.cuda.is_available() else "cpu"
SEED = 42

# Every run gets its own fresh, timestamped output folder — nothing overwrites
# a previous run, so you can compare runs later.
RUN_TIMESTAMP = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
OUTPUT_DIR = Path("./tts_runs") / f"run_{RUN_TIMESTAMP}"

# 5 sentences per type: deliberately varied in length/structure, including
# corner cases (very short, negation, embedded clauses, blended grammar).
SENTENCE_TYPES = {
    "declarative": [
        ("baseline", "The train arrives at platform four every morning."),
        ("negation", "She has not finished the report yet."),
        ("embedded_clause", "Ravi, who lives next door, works at the hospital."),
        ("very_short", "It is raining."),
        ("long_multiclause", "The committee will announce the results by the end of "
                              "next week, pending final review."),
    ],
    "interrogative": [
        ("baseline_yesno", "Did you already finish your homework?"),
        ("wh_question", "What time does the meeting start tomorrow?"),
        ("tag_question", "You're coming to the party, aren't you?"),
        ("very_short", "Why?"),
        ("polite_request", "Could you please pass me the salt?"),
    ],
    "imperative": [
        ("baseline_urgent", "Stop the car right now!"),
        ("polite_no_exclaim", "Please close the door quietly."),
        ("negative_imperative", "Don't touch that wire."),
        ("long_multistep", "Turn left at the next signal, then continue straight "
                            "for two kilometers."),
        ("very_short", "Sit."),
    ],
    "exclamatory": [
        ("baseline_wh", "What a beautiful sunrise this is!"),
        ("very_short", "Wow!"),
        ("declarative_structure", "I can't believe we actually won the match!"),
        ("wh_long", "How incredibly kind of you to remember my birthday!"),
        ("imperative_blend", "Get out of the way, there's a car coming!"),
    ],
}

# (short_label, full_description_text, is_expected_semantic_match_for_this_sentence_type)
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

def make_comparison_chart(title, group_records, distances, chart_path):
    """Per-sentence: compare the 6 candidate descriptions against each other."""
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
    for ax, (subtitle, values, color) in zip(axes, metrics):
        bars = ax.bar(labels, values, color=color)
        ax.set_title(subtitle, fontsize=10)
        ax.tick_params(axis="x", rotation=30, labelsize=8)
        max_idx = int(np.argmax(values))
        bars[max_idx].set_color("#F4A300")

    fig.suptitle(title, fontsize=13, fontweight="bold")
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    chart_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(chart_path, dpi=130)
    plt.close(fig)


def make_consistency_chart(sentence_type, candidate_labels, cv_pitch, cv_energy, cv_rate, chart_path):
    """Per-type: for each candidate description, how much does its acoustic
    signature vary across the 5 different sentences? Lower = more consistent
    / more trustworthy that the description reliably produces its effect."""
    fig, axes = plt.subplots(1, 3, figsize=(13, 3.8))
    metrics = [
        ("Pitch variability (CV %)", cv_pitch, "#065A82"),
        ("Energy variability (CV %)", cv_energy, "#1C7293"),
        ("Speaking-rate variability (CV %)", cv_rate, "#3A7CA5"),
    ]
    for ax, (subtitle, values, color) in zip(axes, metrics):
        bars = ax.bar(candidate_labels, values, color=color)
        ax.set_title(subtitle, fontsize=10)
        ax.tick_params(axis="x", rotation=30, labelsize=8)
        min_idx = int(np.argmin(values))  # lowest variability = most consistent = highlight
        bars[min_idx].set_color("#2E9E5B")

    fig.suptitle(f"Cross-sentence consistency: {sentence_type}  (green = most consistent)",
                 fontsize=12.5, fontweight="bold")
    fig.tight_layout(rect=[0, 0, 1, 0.90])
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
    consistency_rows = []
    report_sections = [
        "# Indic Parler-TTS: Description-to-Audio Matching Study\n\n"
        f"**Run:** {RUN_TIMESTAMP}\n\n"
        "**Goal:** For each sentence type, check whether the audio Parler-TTS generates "
        "actually matches its style description, and whether that match holds up "
        "consistently across different sentence content (not just one example sentence).\n\n"
        "**Scope:** 4 sentence types x 5 sentences each x 6 candidate descriptions = "
        "120 generations. No automatic sentence-type or emotion detection in this run — "
        "sentence types and candidate descriptions are manually specified.\n\n---\n"
    ]

    for sentence_type, sentences in SENTENCE_TYPES.items():
        print(f"\n{'='*70}\nSENTENCE TYPE: {sentence_type}\n{'='*70}")
        candidates = DESCRIPTION_CANDIDATES[sentence_type]
        candidate_labels = [c[0] for c in candidates]

        # per-candidate accumulators across this type's 5 sentences (for consistency calc)
        per_candidate_pitch = {c[0]: [] for c in candidates}
        per_candidate_energy = {c[0]: [] for c in candidates}
        per_candidate_rate = {c[0]: [] for c in candidates}

        type_section = [f"## {sentence_type.capitalize()}\n"]

        for sent_id, transcript in sentences:
            print(f"\n--- Sentence [{sent_id}]: \"{transcript}\" ---")
            word_count = len(transcript.split())
            group_records = []

            for label, description, is_expected_match in candidates:
                out_path = OUTPUT_DIR / "audio" / sentence_type / label / f"{sent_id}.wav"
                print(f"  Generating: {label} -> {out_path}")
                audio_arr, sr = generate_audio(
                    model, prompt_tokenizer, description_tokenizer, transcript, description, out_path
                )
                feat = extract_features(audio_arr, sr, word_count)
                group_records.append((label, description, feat, is_expected_match))

                per_candidate_pitch[label].append(feat["f0_mean_hz"])
                per_candidate_energy[label].append(feat["rms_mean"] * 1000)
                per_candidate_rate[label].append(feat["words_per_sec"])

            # ---- distinctiveness among the 6 candidates, for THIS sentence ----
            vectors = normalize_columns(np.stack([feature_vector(r[2]) for r in group_records]))
            n = len(group_records)
            avg_distances = np.zeros(n)
            for i in range(n):
                dists = [np.linalg.norm(vectors[i] - vectors[j]) for j in range(n) if j != i]
                avg_distances[i] = np.mean(dists) if dists else 0.0

            most_distinct_idx = int(np.argmax(avg_distances))
            expected_idx = next((i for i, r in enumerate(group_records) if r[3]), most_distinct_idx)

            chart_path = OUTPUT_DIR / "charts" / sentence_type / f"{sent_id}_comparison.png"
            make_comparison_chart(f"{sentence_type} / {sent_id}: \"{transcript}\"",
                                   group_records, avg_distances, chart_path)

            type_section.append(f"### {sent_id}\n\n**Sentence:** \"{transcript}\"\n")
            type_section.append("| Candidate | Pitch (Hz) | Energy | Words/sec | Distinctiveness | Flag |")
            type_section.append("|---|---|---|---|---|---|")
            for i, (label, description, feat, is_expected) in enumerate(group_records):
                flag = "SUGGESTED BEST" if i == expected_idx else ("MOST DISTINCT" if i == most_distinct_idx else "")
                type_section.append(
                    f"| {label} | {feat['f0_mean_hz']} | {feat['rms_mean']*1000:.2f} | "
                    f"{feat['words_per_sec']} | {avg_distances[i]:.3f} | {flag} |"
                )
                row = {
                    "sentence_type": sentence_type, "sentence_id": sent_id, "transcript": transcript,
                    "candidate_label": label, "description": description,
                    "duration_sec": feat["duration_sec"], "f0_mean_hz": feat["f0_mean_hz"],
                    "f0_std_hz": feat["f0_std_hz"], "rms_mean": feat["rms_mean"],
                    "spectral_centroid_mean_hz": feat["spectral_centroid_mean_hz"],
                    "words_per_sec": feat["words_per_sec"],
                    "distinctiveness_score": round(float(avg_distances[i]), 4),
                    "flag_suggested_best": (i == expected_idx),
                    "audio_path": str(OUTPUT_DIR / "audio" / sentence_type / label / f"{sent_id}.wav"),
                }
                all_rows.append(row)
                worksheet_rows.append({
                    "sentence_type": sentence_type, "sentence_id": sent_id, "transcript": transcript,
                    "candidate_label": label, "audio_path": row["audio_path"],
                    "does_it_match_description_yn": "", "rating_1to5": "", "notes": "",
                })
            type_section.append(f"\n![{sent_id}](charts/{sentence_type}/{sent_id}_comparison.png)\n")

        # ---- consistency across the 5 sentences, per candidate ----
        def cv(values):  # coefficient of variation, as %, robust to zero mean
            values = np.array(values)
            m = np.mean(values)
            return float(np.std(values) / m * 100) if m != 0 else 0.0

        cv_pitch = [cv(per_candidate_pitch[c]) for c in candidate_labels]
        cv_energy = [cv(per_candidate_energy[c]) for c in candidate_labels]
        cv_rate = [cv(per_candidate_rate[c]) for c in candidate_labels]

        consistency_chart_path = OUTPUT_DIR / "charts" / f"{sentence_type}_consistency.png"
        make_consistency_chart(sentence_type, candidate_labels, cv_pitch, cv_energy, cv_rate,
                                consistency_chart_path)

        type_section.append(f"### Cross-sentence consistency for '{sentence_type}'\n")
        type_section.append("| Candidate | Pitch CV% | Energy CV% | Rate CV% |")
        type_section.append("|---|---|---|---|")
        for i, label in enumerate(candidate_labels):
            type_section.append(f"| {label} | {cv_pitch[i]:.1f} | {cv_energy[i]:.1f} | {cv_rate[i]:.1f} |")
            consistency_rows.append({
                "sentence_type": sentence_type, "candidate_label": label,
                "pitch_cv_pct": round(cv_pitch[i], 2),
                "energy_cv_pct": round(cv_energy[i], 2),
                "rate_cv_pct": round(cv_rate[i], 2),
            })
        type_section.append(f"\n![{sentence_type} consistency](charts/{sentence_type}_consistency.png)\n")
        type_section.append(
            "\n*Lower CV% = the description produces a more consistent acoustic result "
            "regardless of sentence content = more trustworthy. Higher CV% = the description's "
            "effect swings depending on what the sentence says.*\n\n---\n"
        )
        report_sections.append("\n".join(type_section))

    # ---- Write outputs ----
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    with open(OUTPUT_DIR / "full_metrics.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(all_rows[0].keys()))
        writer.writeheader()
        writer.writerows(all_rows)

    with open(OUTPUT_DIR / "consistency_summary.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(consistency_rows[0].keys()))
        writer.writeheader()
        writer.writerows(consistency_rows)

    with open(OUTPUT_DIR / "listening_worksheet.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(worksheet_rows[0].keys()))
        writer.writeheader()
        writer.writerows(worksheet_rows)

    with open(OUTPUT_DIR / "REPORT.md", "w", encoding="utf-8") as f:
        f.write("\n".join(report_sections))

    print(f"\n{'='*70}")
    print(f"DONE. Results saved to: {OUTPUT_DIR.resolve()}")
    print(f"Open {OUTPUT_DIR / 'REPORT.md'} to present.")
    print(f"{'='*70}")


if __name__ == "__main__":
    main()