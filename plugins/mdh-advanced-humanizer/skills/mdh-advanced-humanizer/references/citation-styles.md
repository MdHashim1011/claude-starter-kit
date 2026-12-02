# Citation Styles

Use the style the user, institution or template requires; otherwise keep the input's style; for new academic text with no instruction, use APA 7. Follow the institution's own guide or template wherever it differs from the patterns below. Never invent any element (author, year, volume, pages, DOI); if one is unknown, omit it or mark **[Check: …]**.

## Reliable reference data
- For anything with a DOI, get the details from the DOI record rather than memory: `python -I "<skill folder>/scripts/mdh_refs.py" --doi <DOI> --style apa` (also `harvard`, `ieee`, `mla`, `chicago`, `iso690`; add `--ris <existing folder>/refs.ris` to save a file for RefWorks, EndNote, Zotero or Mendeley). The script needs internet access to doi.org; without it, format by hand from the source page. It keeps the DOI exactly as given and, for APA, converts titles to sentence case automatically while keeping acronyms (AI, SiC); it lists the words it lowercased so capitals can be restored for proper nouns (names, places, organisations).
- Check the script's output against the source's own page for author spellings with accents and for the journal's issue number (some journals, such as IEEE Access, have none – leave it out rather than invent one).
- DOI records often drop accents ("Lucia, Oscar" for Óscar Lucía). When the user's input, the article page or another authoritative record shows the accented form, use it **for both the surname and the initial** ("Lucía, Ó.", not "Lucía, O."), and keep accents identical everywhere in the list. If no source confirms the accent, keep the DOI record's spelling and mark **[Check: author spelling]**.

## In-text citations
| Style | One author | Two authors | Three or more | Numeric |
|---|---|---|---|---|
| APA 7 | (Smith, 2024) | (Smith & Lee, 2024) | (Smith et al., 2024) | – |
| Harvard | (Smith, 2024) | (Smith and Lee, 2024) | (Smith et al., 2024) | – |
| Chicago author-date | (Smith 2024, 15) | (Smith and Lee 2024) | (Smith et al. 2024) | – |
| MLA 9 | (Smith 15) | (Smith and Lee 15) | (Smith et al. 15) | – |
| IEEE | – | – | – | [1], [1]–[3] |
| ISO 690 numeric | – | – | – | [1] or (1) as the template shows |

Numeric styles number sources in order of first citation; the same source keeps its number.

## Reference list patterns
**Journal article**
- APA 7: Smith, J. A., & Lee, K. (2024). Title of the article in sentence case. *Journal Name*, *12*(3), 45–67. https://doi.org/10.xxxx/xxxxx
- Harvard: Smith, J.A. and Lee, K. (2024) 'Title of the article', *Journal Name*, 12(3), pp. 45–67. Available at: https://doi.org/10.xxxx/xxxxx (Accessed: 18 November 2026).
- IEEE: [1] J. A. Smith and K. Lee, "Title of the article," *Journal Name*, vol. 12, no. 3, pp. 45–67, 2024, doi: 10.xxxx/xxxxx.
- MLA 9: Smith, John A., and Kim Lee. "Title of the Article." *Journal Name*, vol. 12, no. 3, 2024, pp. 45–67, https://doi.org/10.xxxx/xxxxx.
- Chicago author-date: Smith, John A., and Kim Lee. 2024. "Title of the Article." *Journal Name* 12 (3): 45–67. https://doi.org/10.xxxx/xxxxx.
- ISO 690 (numeric, KTU-style template): SMITH, J. A. and LEE, K. Title of the article. *Journal Name*, 2024, vol. 12, no. 3, pp. 45–67. Access online: https://doi.org/10.xxxx/xxxxx

**Book**
- APA 7: Smith, J. A. (2024). *Title of the book* (2nd ed.). Publisher.
- Harvard: Smith, J.A. (2024) *Title of the book*. 2nd edn. City: Publisher.
- IEEE: [2] J. A. Smith, *Title of the Book*, 2nd ed. City, Country: Publisher, 2024.
- MLA 9: Smith, John A. *Title of the Book*. 2nd ed., Publisher, 2024.
- Chicago author-date: Smith, John A. 2024. *Title of the Book*. 2nd ed. City: Publisher.
- ISO 690: SMITH, J. A. *Title of the book*. 2nd ed. City: Publisher, 2024.

**Report or web page from an organisation**
- APA 7: International Energy Agency. (2025). *Energy and AI*. https://www.iea.org/reports/energy-and-ai
- Harvard: International Energy Agency (2025) *Energy and AI*. Available at: URL (Accessed: date).
- IEEE: [3] International Energy Agency, "Energy and AI," 2025. [Online]. Available: URL
- MLA 9: International Energy Agency. *Energy and AI*. 2025, URL.
- Chicago author-date: International Energy Agency. 2025. *Energy and AI*. Paris: IEA. URL.
- ISO 690: INTERNATIONAL ENERGY AGENCY. *Energy and AI*. Paris: IEA, 2025. Access online: URL

**Generative AI tool (when its output is used and the institution requires citing it)**
- APA 7: Anthropic. (2026). *Claude* (Opus 5.5 version) [Large language model]. https://claude.ai
- ISO 690: ANTHROPIC. *Claude*. Large language model. Opus 5.5 version. Available from: https://claude.ai [viewed 2026-11-18].
- Other styles: follow the institution's AI-citation guide; record tool, developer, version, date and how it was used.

## Checks before returning
1. Every in-text citation has exactly one entry and every entry is cited.
2. Order: alphabetical for author-date and MLA; citation order for numeric styles.
3. Author names, accents, year, volume, issue, pages and DOI match the source record.
   When the text is in a file, run `python -I "<skill folder>/scripts/mdh_text.py" refs --file "<file>"`: it lists in-text citations with no entry, entries never cited, author-year mismatches and the DOIs to resolve with `mdh_refs.py`. It does not check that a source supports the claim; the claim ledger does that.
4. One style throughout, including italics, capitalisation and punctuation.

## Numeric styles (ISO 690 numeric, IEEE)
Number sources in the order of first citation; each source keeps one number throughout; every number in the text resolves to one complete entry, and every entry is cited. Check this in the final audit.
