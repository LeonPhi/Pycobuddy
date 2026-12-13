# PycoBuddy - Code Without Language Barriers

Making text-based Python more accessible for EFL / ESL children

> **Blind Spot Hackathon 2026 Submission**  
> **Target Zone:** Languages Software Forgot  
> **Kickoff phrase:** After the headlines.

**PycoBuddy** is a child-friendly Python environment designed for learners aged 8–12 who speak English as an additional language. Transitioning from block-based coding to text-based Python often stalls when students hit unfamiliar English error messages or silent bugs caused by CJK (Chinese/Japanese) input methods. PycoBuddy removes these language and keyboard barriers at the moment they occur without altering standard Python syntax.

### Video Demo Link: https://www.youtube.com/watch?v=k_RNkQA5TO8

## Requirements
- Windows 10/11, Python 3.10+ with tcl/tk (the normal python.org installer).
  
## Installation and Usage
Two ways:
### A. Download packaged PyInstaller application in GitHub Releases **(recommended)**

1. Go to "PycoBuddy executable app", download PycobuddyDemo.zip and unzip the file
2. Double-click PycoBuddyDemo.exe to start the app (*Windows may block the .exe file since there's no author, just click "more information" and continue*)

### B. Download repo ZIP file and unzip

1. **Create and activate a virtual environment (optional):**
   (use Terminal, not PowerShell)
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```

2. **Install required dependencies: (optional)**
   (Only installs pytest, execute unit test with python -m pytest)
   ```bash
   pip install -r requirements.txt
   ```
   
3. **Run the application with the following command:**
  (Open Terminal at the root directory)
  ```bash
  python -m app_tk
  ```


## The Problem: Python Learning Has More Than One Language Barrier

Moving from visual, block-based programming to writing real Python is a major step for young learners. For children aged **8–12 who are learning English as an additional language**, that transition can involve several challenges at once:

- understanding programming logic and strict text syntax;
- interpreting English-language tutorials, terminology and error messages;
- recognizing input-related mistakes, such as full-width spaces or punctuation entered through Chinese or Japanese input methods.

## Key Features of PycoBuddy Demo
- **Code Detective:** Translates standard Python tracebacks into simple, age-appropriate explanations that show what went wrong, where to look, and how to fix it—without relying on generative AI, as children under 12 are restricted from and unsuitable for using generative AI tools.
*(The initial error categories are: SyntaxError, IndentationError, NameError, TypeError, ValueError, IndexError, KeyError, ZeroDivisionError)*
- **IME Detective:** Detects accidental full-width spaces and punctuation from CJK keyboards, highlights their exact locations, and lets learners review suggested fixes rather than silently auto-correcting their code.
- **Multilingual Support:** Launches with Traditional Chinese, Japanese, and Kid-Friendly English explanations while keeping Python keywords untouched.

## What the Research Shows

The evidence is strongest when viewed in two layers: UNESCO establishes the wider educational and digital-inclusion context; programming-education studies document barriers closer to PycoBuddy's specific use case.

### UNESCO: multilingual education and digital inclusion

- **Language access is a global education issue:** UNESCO's *Languages matter: Global guidance on multilingual education* reports that more than a quarter of a billion learners lack access to education in a language they understand fluently. This supports the broader principle that language comprehension matters for educational access. It is a global education statistic—not a count of children learning Python. [UNESCO (2025), *Languages matter*](https://www.unesco.org/en/articles/languages-matter-global-guidance-multilingual-education)
- **Language affects learning opportunities:** UNESCO's Global Education Monitoring (GEM) Report summarizes evidence that millions of learners are taught in languages they do not understand. Its analysis of 2021 PIRLS data found that, in upper-middle- and high-income countries, Grade 4 students who spoke the language of instruction at home were 14% more likely to reach minimum reading proficiency than those who did not. This is evidence about school-language and reading outcomes, not programming outcomes. [UNESCO GEM Report, *Language of instruction in education*](https://www.unesco.org/gem-report/en/language)

### Programming-specific research (*research target not specifically covering ages 8-12)

- **Language barriers in programming education:** Guo's CHI 2018 survey gathered responses from **840 participants across 86 countries and 74 native languages**. Respondents described difficulties involving instructional materials, technical communication, and reading and writing code. [Guo (2018), CHI](https://pg.ucsd.edu/publications/non-native-english-speakers-learning-programming_CHI-2018.pdf)
- **Language and programming understanding are not the same skill:** Research on multilingual prompting reports that non-native English learners may be able to engage with programming tasks in their native languages while still facing difficulties with English terminology. [Prather et al. (2025), ACE](https://juholeinonen.com/assets/pdf/prather2025breaking.pdf)
- **Localized programming terms can create comprehension challenges:** A study of Chinese Scratch keywords examined how translated terms affect learners' understanding of a non-English programming environment. [Wang et al. (2025), CHI](https://hcirxiv.org/2025.chi.363/)
- **CJK punctuation can cause real Python errors:** Research on learning from programming errors identifies Chinese punctuation as a source of Python syntax/character errors. [Zhou, Wang & Qian (2021)](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2021.768962/full)
- **English-language programming materials can create additional barriers:** Becker's discussion/work-in-progress paper examines how English-language programming materials and error messages can add challenges for non-native English speakers. [Becker (2019), PPIG](https://ppig.org/papers/2019-ppig-30th-becker/)
- **Programming support needs can vary with learners' experience:** A study of Japanese university students learning Python identifies different support needs among beginner, intermediate, and advanced learners. It also reports continued reliance on bilingual resources and difficulties with debugging. The participants were university students, not children. [Martono & Ohwada (2025)](https://ieeexplore.ieee.org/document/11046268)
- **Understanding programming error messages is a skill that can be taught:** Research supports explicitly teaching learners how to interpret and use programming error messages, rather than assuming they will understand them automatically. [Bouvier et al. (2024)](https://dl.acm.org/doi/10.1145/3598579.3689377)

Together, these sources support the relevance of the problem PycoBuddy addresses: language can affect access to learning, digital tools should account for linguistic diversity, and programming learners can encounter language- and input-related obstacles. They do **not** prove that PycoBuddy has already improved children's learning outcomes; that requires evaluation with its intended users.

## How the tools compare

PycoBuddy's focus is child-friendly explanations in three language options, finding supported characters together, and learner-confirmed correction. 
For IME, Python 3.12 already rejects many full-width characters before running a program and names the character, in English, one error at a time. But it does not explain or provide fixes.

| Comparison area | Standard Python / IDLE | Thonny | Mu Editor | friendly-traceback | BlockPy | PycoBuddy (Phase 1 Demo) |
|---|---|---|---|---|---|---|
| **Main role / audience** | General-purpose Python and bundled editor | Beginner-oriented Python IDE | Simple Python editor for learners and educators; the PDF notes “no longer maintained” | Error-explanation library for learners and developers | Browser-based block/text Python learning environment | EFL/ESL children learning text-based Python, particularly ages 8–12 |
| **Python learning or editing** | Yes | Yes | Yes | Integrates with Python workflows; it is a library rather than a complete IDE | Yes | Phase 1 prototype provides a desktop Python workflow |
| **Multilingual beginner support** | Interpreter diagnostics are technical; editor/interface localization is separate | Multi-language UI interface; error messages are still in English | Multi-language UI interface; error messages are still in English | Limited error-message explanation languages; the PDF says no East-Asian languages | Depends on the course and implementation; the PDF notes that other language courses could not be viewed | Kid-Friendly English, Traditional Chinese, and Japanese explanation packs are part of the Phase 1 prototype record |
| **Python error guidance** | Reports syntax errors and exceptions, including source-location information in English. Only catches the first error | Includes an Assistant with limited explanation in English, but not kid-friendly. Only catches the first error | Check button only catches the first error, with multilingual error explanation, but not kid-friendly | Aims to provide more understandable explanations for Python exceptions and syntax errors, but only catches the first error and is not kid-friendly | Provides limited explanation in English, but not kid-friendly. Only catches the first error | Code Detective provides structured, beginner-focused explanations for selected errors and preserves access to Python’s technical wording |
| **CJK full-width input scan before execution** | No dedicated built-in IME-aware pre-run scan. Python itself rejects invalid full-width input and reports syntax errors, but provides no explanation or suggested fixes | No dedicated CJK full-width pre-run scan, and no explanation or suggested fixes for invalid full-width inputs | No dedicated CJK full-width pre-run scan, and no explanation or suggested fixes for invalid full-width inputs | Friendly explanation does not appear if a syntax error occurs, including invalid full-width inputs; access from Terminal returns limited explanation and no fixes | Catches invalid full-width input, but provides no explanation | IME Detective scans supported suspicious full-width characters before execution, reports their locations, and offers fixes after learner confirmation |

## Beyond the Hackathon: The PycoBuddy Vision
The hackathon prototype is just the starting point. Because children learn across different hardware—from desktops and laptops to other Python-capable devices, sometimes alongside an Edge AI Hub in classrooms—PycoBuddy will evolve into a free, standalone, cross-device Python learning and development environment. It is built so kids can practice Python independently, debug their own code, and build personal projects without requiring an account, an LMS, specific hardware, or an internet connection for core offline workflows.

### Planned Architecture
- **Shared functionality core:** Decouples core features—such as error explanations, localization, input detection, and debugging logic—from the UI and execution layer.
- **Device-tailored interfaces & runtimes:** Pairs form-factor-appropriate UIs with standard Python runtime and platform integrations across compatible OSes and hardware (including Edge AI Hub environments where supported).
- **Offline-first execution:** Runs locally whenever the host device and runtime permit.

### Longer-Term Roadmap
- Expanded multilingual error explanations and expression-level debugging
- Context-aware IME detection and correction
- Variable inspection and execution history
- Project and file management
- Extensible learning and coding modes
