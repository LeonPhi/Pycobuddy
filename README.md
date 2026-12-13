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

## How it compares

PycoBuddy's focus is child-friendly explanations in three language options, finding supported characters together, and learner-confirmed correction. 
For IME, Python 3.12 already rejects many full-width characters before running a program and names the character, in English, one error at a time. But it does not explain or provide fixes.

"Not reviewed" means we did not check the feature. It does not mean the product lacks it.

| Comparison area | Standard Python / IDLE | Thonny | Mu Editor | friendly-traceback | BlockPy | PycoBuddy (Phase 1 Demo) |
|---|---|---|---|---|---|---|
| **Main role / audience** | General-purpose Python and bundled editor | Beginner-oriented Python IDE | Simple Python editor for learners and educators; the PDF notes “no longer maintained” | Error-explanation library for learners and developers | Browser-based block/text Python learning environment | EFL/ESL children learning text-based Python, particularly ages 8–12 |
| **Python learning or editing** | Yes | Yes | Yes | Integrates with Python workflows; it is a library rather than a complete IDE | Yes | Phase 1 prototype provides a desktop Python workflow |
| **Multilingual beginner support** | Interpreter diagnostics are technical; editor/interface localization is separate | Multi-language UI interface; error messages are still in English | Multi-language UI interface; error messages are still in English | Limited error-message explanation languages; the PDF says no East-Asian languages | Depends on the course and implementation; the PDF notes that other language courses could not be viewed | Kid-Friendly English, Traditional Chinese, and Japanese explanation packs are part of the Phase 1 prototype record |
| **Python error guidance** | Reports syntax errors and exceptions, including source-location information in English. Only catches the first error | Includes an Assistant with limited explanation in English, but not kid-friendly. Only catches the first error | Check button only catches the first error, with multilingual error explanation, but not kid-friendly | Aims to provide more understandable explanations for Python exceptions and syntax errors, but only catches the first error and is not kid-friendly | Provides limited explanation in English, but not kid-friendly. Only catches the first error | Code Detective provides structured, beginner-focused explanations for selected errors and preserves access to Python’s technical wording |
| **CJK full-width input scan before execution** | No dedicated built-in IME-aware pre-run scan. Python itself rejects invalid full-width input and reports syntax errors, but provides no explanation or suggested fixes | No dedicated CJK full-width pre-run scan, and no explanation or suggested fixes for invalid full-width inputs | No dedicated CJK full-width pre-run scan, and no explanation or suggested fixes for invalid full-width inputs | Friendly explanation does not appear if a syntax error occurs, including invalid full-width inputs; access from Terminal returns limited explanation and no fixes | Catches invalid full-width input, but provides no explanation | IME Detective scans supported suspicious full-width characters before execution, reports their locations, and offers fixes after learner confirmation |
