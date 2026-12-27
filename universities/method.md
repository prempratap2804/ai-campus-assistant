# University scoring method

The list is a purposive shortlist of privately managed universities and private deemed universities in India. It is not an exhaustive national ranking. The [NIRF 2025 university table](https://www.nirfindia.org/Rankings/2025/UniversityRanking.html) supplies the institution ID, location, rank and score. The [KPMG category analysis](https://assets.kpmg.com/content/dam/kpmgsites/in/pdf/2025/10/national-institutional-ranking-framework-nirf-2025-category-specific-analysis.pdf) describes the public and private split and identifies the leading private institutions. The programme links in the sheet are university sources.

The fit score is the NIRF score multiplied by 0.8, plus the AI evidence points. A named AI, ML or data science degree or specialization earns 20 points. A general computing curriculum listing AI or ML earns 10 points. No verified evidence earns zero. Ties use the lower NIRF rank, then the institution name.

NIRF is a broad institutional quality proxy. Programme evidence indicates an academic entry point for a pilot. Neither measures current computing capacity, budget, willingness to buy, or data governance. Some programme pages describe a specific campus while NIRF scores cover the ranked institution. Verify the target campus before outreach. The score favors explicit AI specializations and is sensitive to the 20-point weight.

## Top five

The top five all have named AI-related programmes and receive the full 20 evidence points. Amrita leads on the NIRF score of 67.05. SRM follows at 65.26, then VIT at 64.64. Siksha ‘O’ Anusandhan and KIIT follow at 63.14 and 62.87. Their programme links support an initial conversation about a syllabus assistant. MAHE and BITS have strong NIRF scores, but the cited evidence here establishes AI coursework, which earns 10 points under this rubric.

Run `python src/score_universities.py` to regenerate the CSV from `input.json`.
