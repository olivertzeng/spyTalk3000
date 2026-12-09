# SpyTalk 3000: Housho Margo's magic becomes true
* Have you ever seen those spy gagets that can instantly turn your voice into another? Want the funniness of sentence mixing? Want Housho Margo's magic to mimic even the sound of any person you've ever heard before? Then look no further, SpyTalk 3000 is just the thing you didn't ask but needed!

P.S. Name inspired by SpyTron 3000 from TF2, the ability to disguise might be here in the near future.

Inspired by MorshuTalk, SpyTalk 3000 takes any voice recording, cuts it into tiny sound pieces, and stitches them back together to say new things—or mimic your live voice in real time.

## Motivation
* Manual Sentence Mixing (aka 人力VOCALOID) takes forever because humans have to cut and paste every single sound by hand.
* AI Voices sound smooth, but they feel fake and lose the fun/meme vibe of real voice clips. Bad AI voices can sometimes cause high pitch screetches as well.
* MorshuTalk proved automatic sentence mixing works with these 3 limitations:
  1. Sampling is not automated
  2. It only has 1 clip per sound (so it sounds robotic/weird).
  3. The user can't use it with long speeches or live microphone input.

SpyTalk 3000 fixes all 3 and adds an additional function: Yap anything to the nug, and it'll use the target's voice with *your* exact tone and speed.

---

## System Architecture

```mermaid
flowchart LR
    subgraph Step1 [1. Sampling]
        A[Audio/Video Sample] --> B[Auto Cutter]
        B --> C[(Sound Database)]
    end

    subgraph Step2 [2. Spelling with phonemes]
        D[Audio or Text input] --> E[Analyzer]
    end

    subgraph Step3 [3. Building the New Voice]
        E --> F[Best Clip Picker]
        C --> F
        F --> G[Smooth Stitcher]
        G --> H[Final Audio Output]
    end
```

---

## How It Works

### Part 1: Sampling & Auto-Cutting (Input)
* Goal: Turn raw audio/video files into organized sound pieces automatically.
* Language Priority: English first.
  * Cuts by phonemes(the ~44 basic sounds in English, like `B`, `AH`, `T`) instead of the excessive amount of syllables.
  * Sub categories for pitches, going up to ~70 types of phonemes
* Forced Alignment: Give the program an audio file + its script/subtitles. An alignment tool listens to the audio, matches it to the text, and finds the exact millisecond where each sound starts and ends, then cuts it automatically.
* On-the-fly Sampling: If someone drops a new audio clip without a script, run a simple speech-to-text step first to guess the words, then cut it and add it to the database while running.

### Part 2: Storing Metadata (The Database)
> [!NOTE]
> Will be using [parselmouth](https://parselmouth.readthedocs.io/en/stable/)
Every cut sound piece is saved with simple tags so we can search it later:
* Sound label: Which phoneme it is (e.g., `AH`).
* Pitch: How high or low the voice is (in Hz).
* Loudness: How loud or quiet it is.
* Length: Time length of clip stored in milliseconds.
* *(Optional)* Video timestamp: If the source is a video, record the frame along with the corresponding clip.

### Part 3: Picking & Stitching (Output)
Two input modes are available:
* TTS: The user type a sentence. The program converts text into a list of phonemes.
* Speech to Speech: The user speak into the board's mic. The program listens to *what* phonemes you said, AND measures *your* pitch and loudness curve.

Clip selection when there are more than 2 candidates in a phoneme:
1. Target matching: Pick the clip whose pitch & length are closest to input.
2. Segment smoothing: Check if the end of Clip 1 connects smoothly to the start of Clip 2 (avoid jumping from a loud scream to a whisper).
3. Find the best combo: Use a simple shortest-path search to pick the whole sentence's clips with the lowest total mismatch score.

How to glue them together without weird popping noises:
* Zero-crossing cut: Make sure cuts happen when the sound wave hits `0` (silent point) to prevent popping sounds.
* Cross-fade: Overlap two clips by ~5 milliseconds.
* Pitching/Amplifying: Slightly shift its pitch or volume to match the target perfectly without overtuning.

---

## Project Checklist

### This Semester

**Phase 1: Make a Basic Version Work**
- [x] Set up Python environment for reading, cutting, and playing `.wav` files.
- [x] Write a simple script to convert English text into phoneme symbols.
- [x] Manually grab/test 10~20 short sound clips and stitch them together using cross-fade (verify no "pop" noises).
- [x] Write a basic pitch & loudness detector (measure Hz and volume of each clip).

**Phase 2: Auto-Cut & Big Speeches**
- [ ] Integrate an auto-alignment method (Audio + Text -> millisecond timestamps).
- [ ] Feed a long-form speech into it and verify all ~44 phonemes get collected into a folder/database.
- [ ] Build Best Clip Picker: given a target pitch & loudness, pick the closest clip from the database instead of a random one.

---

### Next Semester

**Phase 2.5: Enhancement**
- [ ] Add basic pitch/volume micro-adjustment after picking.

**Phase 3: Mic mode**
- [ ] Capture live audio from a microphone.
- [ ] Speech to text + track input's pitch/loudness curve.
- [ ] Feed that curve directly into the Best Clip Picker and return output.

**Phase 4: Move to the NT98525 Board**
- [ ] Port the Python scripts onto the NT98525 (Ubuntu).
- [ ] Hook up the board's built-in Audio ADC (mic) and DAC (speaker).
- [ ] Add the "On-the-fly" feature (upload/record a new voice sample directly and add it to the database).
- [ ] Test latency. *If too slow on the ARM CPU, rewrite only the search/stitching math in C++.*

---

## Potential Issues & Simple Fixes
1. Not enough clips (e.g., short source video):
   * *Problem:* Some rare English sounds might be missing.
   * *Fix:* Make a "backup list" (if `ZH` is missing, use `SH` or `Z` instead).
2. Too many clips (slow search on the board):
   * *Problem:* Searching 1,000 candidates per sound might lag on the NT98525 CPU.
   * *Fix:* Pre-sort clips by pitch, and only look at the top 5~10 closest candidates for each sound.
3. Stitched voice sounds choppy:
   * *Problem:* English sounds blend into each other when spoken fast.
   * *Fix:* Cut slightly wider around each phoneme and rely on Cross-fade to blend the borders.
