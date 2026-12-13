# Pycobuddy

> **Blind Spot Hackathon 2026 Submission**  
> **Target Zone:** Languages Software Forgot  
> **Kickoff phrase:** After the headlines.

## The Problem: Python Learning Has More Than One Language Barrier

Moving from visual, block-based programming to writing real Python is a major step for young learners. For children aged **8–12 who are learning English as an additional language**, that transition can involve several challenges at once:

- understanding programming logic and strict text syntax;
- interpreting English-language tutorials, terminology and error messages;
- recognizing input-related mistakes, such as full-width spaces or punctuation entered through Chinese or Japanese input methods.

## What the Research Shows

The evidence is strongest when viewed in two layers: UNESCO establishes the wider educational and digital-inclusion context; programming-education studies document barriers closer to PycoBuddy's specific use case.

## How it compares

PycoBuddy's focus is child-friendly explanations in three language options, finding supported characters together, and learner-confirmed correction. 
For IME, Python 3.12 already rejects many full-width characters before running a program and names the character, in English, one error at a time. But it does not explain or provide fixes.

"Not reviewed" means we did not check the feature. It does not mean the product lacks it.

| Tool | Main role | Beginner error help | Full-width input |
|---|---|---|---|
| Standard Python | General-purpose language | Technical English messages | Reports invalid characters before running |
| Thonny | Python IDE for beginners | Includes an Assistant; translated interface | Child-focused workflow not reviewed |
| Mu Editor (**no longer maintained**) | Editor for beginners | Not reviewed | Child-focused workflow not reviewed |
| friendly-traceback | Error-explanation library | Explains errors in several languages | Explained a full-width bracket in English (version 0.7.61, our test) |
| Bit Arrow | Browser-based learning environment with Python | Gives advice with errors and marks the location | Not reviewed |
| mBlock 5 | Block and Python coding for children | Not reviewed | Not reviewed |
| BlockPy | Web-based block and text Python | Guided feedback | Not reviewed |
| Monaca Education | School programming environment; Python runs on Brython | Not reviewed | Not reviewed |
| CS++ | Courses and browser-based IDEs | AI tutor and grading features | Not reviewed |
| CodeAI (formerly Code.org) | K–12 computer science and AI education | Not reviewed | Not reviewed |
| **PycoBuddy (Phase 1)** | **EFL/ESL children, ages 8–12** | **Kid-friendly cards in English, Traditional Chinese and Japanese** | **Finds supported characters together; fixes after confirmation** |
